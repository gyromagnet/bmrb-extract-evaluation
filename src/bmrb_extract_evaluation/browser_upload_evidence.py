"""Redacted browser upload evidence derived from observed multipart HTTP requests.

Selected source-file hashes alone do not prove what the browser transmitted.
Never persist request bodies, cookies, session tokens or multipart form fields.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Protocol
from urllib.parse import urlsplit

from bmrb_extract_evaluation.protocol_parity import _multipart_values

_HEX_SHA256 = re.compile(r"^[a-f0-9]{64}$")


def project_upload_request(method: str, url: str, content_type: str, body: bytes | None) -> dict | None:
    """Record only an upload's observed filename, length and SHA-256."""
    if method.upper() != "POST" or urlsplit(url).path != "/api/upload":
        return None
    if body is None or "multipart/form-data" not in content_type.lower():
        return {"status": "unavailable"}
    fields = _multipart_values(body, content_type)
    uploads = fields.get("uploads", [])
    if len(uploads) != 1:
        return {"status": "unavailable"}
    upload = uploads[0]
    return {
        "status": "captured",
        "name": upload["name"],
        "size": upload["size"],
        "sha256": upload["sha256"],
    }


class _Request(Protocol):
    method: str
    url: str
    headers: dict[str, str]

    @property
    def post_data_buffer(self) -> bytes | None: ...


def project_playwright_request(request: _Request) -> dict | None:
    """Extract network-boundary evidence; never retain the raw request body."""
    if request.method != "POST" or urlsplit(request.url).path != "/api/upload":
        return None
    try:
        return project_upload_request(
            request.method,
            request.url,
            request.headers.get("content-type", ""),
            request.post_data_buffer,
        )
    except (AttributeError, OSError, RuntimeError, ValueError):
        return {"status": "unavailable"}


def _reconcile_item(
    item: dict, requests: list[dict], selected: dict[str, dict],
) -> tuple[dict | None, str | None]:
    ordinal, name, code = item.get("ordinal"), item.get("original_name"), item.get("file_type")
    if (
        not isinstance(ordinal, int)
        or isinstance(ordinal, bool)
        or not isinstance(code, str)
        or not isinstance(name, str)
    ):
        return None, "unverifiable_upload_mapping"
    matches = [row for row in requests if row.get("status") == "captured" and row.get("name") == name]
    source = selected.get(name)
    if len(matches) != 1 or source is None:
        return None, "unverifiable_upload_mapping"
    observed = matches[0]
    if (
        observed.get("sha256") != source.get("sha256")
        or observed.get("size") != source.get("bytes")
        or source.get("upload_code") != code
    ):
        return None, "selected_vs_transmitted_mismatch"
    return {
        "ordinal": ordinal,
        "file_type": code,
        "name": name,
        "size": observed["size"],
        "sha256": observed["sha256"],
    }, None


def _coverage_issues(result: dict, inventory: list, selected: list, requests: list) -> None:
    uploads = result["uploads"]
    if len(uploads) != len(inventory) or len(inventory) != len(selected):
        result["issues"].append("incomplete_upload_coverage")
    if len({item["ordinal"] for item in uploads}) != len(uploads):
        result["issues"].append("duplicate_ordinal")
    if len({item["name"] for item in uploads}) != len(uploads):
        result["issues"].append("duplicate_filename")
    if any(row.get("status") == "unavailable" for row in requests):
        result["issues"].append("unobserved_upload_request")


def compile_upload_evidence(
    requests: list[dict],
    inventory_response: dict,
    selected_files: list[dict],
) -> dict:
    """Correlate network bytes to final server ordinals and selected source bytes."""
    result: dict = {"schema_version": 1, "status": "inconclusive", "uploads": [], "issues": []}
    body = inventory_response.get("body") if inventory_response.get("status") == 200 else None
    inventory = body.get("files") if isinstance(body, dict) else None
    if not isinstance(inventory, list) or not inventory:
        result["issues"].append("missing_final_inventory")
        return result

    selected = {Path(item["path"]).name: item for item in selected_files}
    for item in inventory:
        if not isinstance(item, dict):
            result["issues"].append("invalid_inventory_item")
            continue
        upload, issue = _reconcile_item(item, requests, selected)
        if issue is not None:
            result["issues"].append(issue)
        elif upload is not None:
            result["uploads"].append(upload)
    _coverage_issues(result, inventory, selected_files, requests)
    if not result["issues"]:
        result["status"] = "complete"
    return result


def apply_upload_evidence(rows: list[dict], evidence_path: Path, har_path: Path) -> None:
    """Enrich HAR's last pre-process inventory using independently captured bytes."""
    data = json.loads(evidence_path.read_text(encoding="utf-8"))
    actual_har_sha = hashlib.sha256(har_path.read_bytes()).hexdigest()
    if data.get("har_sha256") != actual_har_sha:
        rows.append({"path": "/evidence/invalid", "evidence_issue": "browser_upload_evidence"})
        return
    if data.get("status") != "complete" or data.get("issues"):
        rows.append({"path": "/evidence/invalid", "evidence_issue": "browser_upload_evidence"})
        return
    uploads = data.get("uploads")
    if not isinstance(uploads, list) or not uploads:
        rows.append({"path": "/evidence/invalid", "evidence_issue": "browser_upload_evidence"})
        return
    process_index = next(
        (i for i, row in enumerate(rows)
         if row.get("method") == "POST" and row.get("path") == "/api/process"),
        len(rows),
    )
    snapshots = [
        row for row in rows[:process_index] if row.get("method") == "GET"
        and row.get("path") == "/api/upload_files"
        and isinstance(row.get("inventory"), list)
    ]
    if not snapshots:
        rows.append({"path": "/evidence/invalid", "evidence_issue": "browser_upload_evidence"})
        return
    final = snapshots[-1]["inventory"]
    types = {item.get("ordinal"): (item.get("file_type"), item.get("original_name")) for item in final}
    captured = {item.get("ordinal"): item for item in uploads if isinstance(item, dict)}
    if len(types) != len(final) or len(captured) != len(uploads) or set(types) != set(captured):
        rows.append({"path": "/evidence/invalid", "evidence_issue": "browser_upload_evidence"})
        return
    for ordinal, item in captured.items():
        if (
            types[ordinal] != (item.get("file_type"), item.get("name"))
            or not isinstance(item.get("size"), int)
            or item["size"] < 0
            or not isinstance(item.get("sha256"), str)
            or _HEX_SHA256.fullmatch(item["sha256"]) is None
        ):
            rows.append({"path": "/evidence/invalid", "evidence_issue": "browser_upload_evidence"})
            return
    # Apply to the same inventory used by effective comparison. Never replace
    # the actual network capture with a selected-file-only claim.
    for item in final:
        evidence = captured[item["ordinal"]]
        item["sha256"] = evidence["sha256"]
        item["size"] = evidence["size"]
