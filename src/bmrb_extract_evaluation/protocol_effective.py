"""Compare final hosted submission state, not incidental HTTP request ordering.

All reports are projections of known-safe fields; tokens and raw HAR bodies
never appear in output.
"""

from __future__ import annotations

_SUCCESS_MIN = 200
_SUCCESS_MAX = 300

_UPLOAD_FIELDS = ("name", "size", "sha256")


def _uploads(rows: list[dict], *, browser: bool) -> list[dict]:
    items: list[dict] = []
    for row in rows:
        if row.get("path") != "/api/upload" or row.get("method") != "POST":
            continue
        if row.get("status") is not None and not _SUCCESS_MIN <= row["status"] < _SUCCESS_MAX:
            continue
        upload = (row.get("payload") or {}).get("uploads") or []
        info = upload[0] if upload else {}
        items.append({
            "ordinal": len(items) + 1,
            "file_type": (row.get("payload") or {}).get("file_type"),
            **{k: info[k] for k in _UPLOAD_FIELDS if k in info},
        })
    if browser:
        _apply_browser_inventory(rows, items)
    return items


def _apply_browser_inventory(rows: list[dict], items: list[dict]) -> None:
    """Use last pre-process inventory snapshot, then any later type patches."""
    process_idx = next(
        (i for i, row in enumerate(rows) if row.get("method") == "POST" and row.get("path") == "/api/process"),
        len(rows),
    )
    inventories: list[list[dict]] = [
        inventory
        for row in rows[:process_idx]
        if row.get("method") == "GET" and row.get("path") == "/api/upload_files"
        if isinstance(inventory := row.get("inventory"), list)
    ]
    if inventories:
        by_ordinal = {item["ordinal"]: item for item in items}
        for entry in inventories[-1]:
            ordinal = entry.get("ordinal")
            if isinstance(ordinal, int) and not isinstance(ordinal, bool) and ordinal in by_ordinal:
                for key in ("file_type", *_UPLOAD_FIELDS):
                    if entry.get(key) is not None:
                        by_ordinal[ordinal][key] = entry[key]
    # PATCHes are authoritative for the assignment even when inventory was
    # captured before the last PATCH.
    for row in rows[:process_idx]:
        if row.get("method") != "PATCH" or row.get("path") != "/api/upload":
            continue
        payload = row.get("payload") or {}
        ordinal = payload.get("ordinal")
        if (
            isinstance(ordinal, int)
            and not isinstance(ordinal, bool)
            and 1 <= ordinal <= len(items)
            and payload.get("file_type") is not None
        ):
            items[ordinal - 1]["file_type"] = payload["file_type"]


def _target(rows: list[dict]) -> str | None:
    for row in reversed(rows):
        if row.get("method") in {"PATCH", "POST"} and row.get("path") == "/api/session":
            value = (row.get("payload") or {}).get("target_depsys")
            if isinstance(value, str):
                return value
        value = row.get("session_target")
        if isinstance(value, str):
            return value
    return None


def _process(rows: list[dict]) -> dict:
    attempts = [row for row in rows if row.get("method") == "POST" and row.get("path") == "/api/process"]
    status = attempts[-1].get("status") if attempts else None
    return {"submitted": bool(attempts), "count": len(attempts), "http_status": status}


def _compare_uploads(a: list[dict], b: list[dict], differences: list[dict], unknown: list[str]) -> None:
    for i in range(max(len(a), len(b))):
        left = a[i] if i < len(a) else None
        right = b[i] if i < len(b) else None
        if left is None or right is None:
            differences.append({
                "ordinal": i + 1,
                "field": "upload_presence",
                "browser": left is not None,
                "cli": right is not None,
            })
            continue
        for field in ("file_type", "sha256", "size"):
            x, y = left.get(field), right.get(field)
            if x is None or y is None:
                unknown.append(f"upload_{i + 1}.{field}")
            elif x != y:
                differences.append({"ordinal": i + 1, "field": field, "browser": x, "cli": y})
    if not a and not b:
        unknown.append("uploads_not_observed")


def _compare_target(at: str | None, bt: str | None, differences: list[dict], unknown: list[str]) -> None:
    if at is None or bt is None:
        unknown.append("target_depsys")
    elif at != bt:
        differences.append({"field": "target_depsys", "browser": at, "cli": bt})


def _compare_process(ap: dict, bp: dict, differences: list[dict], unknown: list[str]) -> None:
    if ap["submitted"] != bp["submitted"]:
        differences.append({"field": "process.submitted", "browser": ap["submitted"], "cli": bp["submitted"]})
    if ap["count"] != bp["count"]:
        differences.append({"field": "process.count", "browser": ap["count"], "cli": bp["count"]})
    for side, value in (("browser", ap), ("cli", bp)):
        if value["submitted"] and value["http_status"] is None:
            unknown.append(f"{side}.process_http_status")
        elif value["submitted"] and not _SUCCESS_MIN <= value["http_status"] < _SUCCESS_MAX:
            differences.append({"field": f"{side}.process_http_status", "status": value["http_status"]})
    if not ap["submitted"] and not bp["submitted"]:
        unknown.append("process_not_observed")


def compare_effective(browser: list[dict], cli: list[dict]) -> dict:
    """Return a three-state determination; never infer missing upload bytes."""
    a = _uploads(browser, browser=True)
    b = _uploads(cli, browser=False)
    differences: list[dict] = []
    unknown: list[str] = []
    _compare_uploads(a, b, differences, unknown)
    at, bt = _target(browser), _target(cli)
    _compare_target(at, bt, differences, unknown)
    ap, bp = _process(browser), _process(cli)
    _compare_process(ap, bp, differences, unknown)
    if any(row.get("evidence_issue") for row in browser):
        unknown.append("browser_upload_evidence")
    state = "mismatch" if differences else "inconclusive" if unknown else "equivalent"
    return {
        "status": state,
        "equivalent": state == "equivalent",
        "browser_requests": len(browser),
        "cli_requests": len(cli),
        "uploads": {"browser": a, "cli": b},
        "process": {"browser": ap, "cli": bp},
        "target_depsys": {"browser": at, "cli": bt},
        "differences": differences,
        "unverified": sorted(set(unknown)),
    }
