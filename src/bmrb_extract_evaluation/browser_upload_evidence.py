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

from bmrb_extract_evaluation.protocol_multipart import _multipart_values

_HTTP_OK = 200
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
    item: dict,
    requests: list[dict],
    selected: dict[str, dict],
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
    body = inventory_response.get("body") if inventory_response.get("status") == _HTTP_OK else None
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


def _preprocess_inventory(rows: list[dict]) -> list[dict] | None:
    process_index = next(
        (i for i, row in enumerate(rows) if row.get("method") == "POST" and row.get("path") == "/api/process"),
        len(rows),
    )
    snapshots = [
        row["inventory"]
        for row in rows[:process_index]
        if row.get("method") == "GET"
        and row.get("path") == "/api/upload_files"
        and isinstance(row.get("inventory"), list)
    ]
    return snapshots[-1] if snapshots else None


def _checked_captures(inventory: list[dict], uploads: list) -> dict | None:
    if not inventory or not uploads or any(not isinstance(item, dict) for item in uploads):
        return None
    expected = {item.get("ordinal"): (item.get("file_type"), item.get("original_name")) for item in inventory}
    captured = {item.get("ordinal"): item for item in uploads}
    if len(expected) != len(inventory) or len(captured) != len(uploads) or set(expected) != set(captured):
        return None
    for ordinal, item in captured.items():
        identity_matches = expected[ordinal] == (item.get("file_type"), item.get("name"))
        size = item.get("size")
        size_valid = isinstance(size, int) and not isinstance(size, bool) and size >= 0
        sha256 = item.get("sha256")
        digest_valid = isinstance(sha256, str) and _HEX_SHA256.fullmatch(sha256) is not None
        if not (identity_matches and size_valid and digest_valid):
            return None
    return captured


def apply_upload_evidence(rows: list[dict], evidence_path: Path, har_path: Path) -> None:
    """Enrich the pre-processing inventory using HAR-bound request digests."""
    data = json.loads(evidence_path.read_text(encoding="utf-8"))
    har_sha256 = hashlib.sha256(har_path.read_bytes()).hexdigest()
    inventory = _preprocess_inventory(rows)
    uploads = data.get("uploads")
    if not isinstance(inventory, list) or not isinstance(uploads, list):
        rows.append({"path": "/evidence/invalid", "evidence_issue": "browser_upload_evidence"})
        return
    captured = _checked_captures(inventory, uploads)
    if (
        data.get("status") != "complete"
        or data.get("issues")
        or data.get("har_sha256") != har_sha256
        or captured is None
    ):
        rows.append({"path": "/evidence/invalid", "evidence_issue": "browser_upload_evidence"})
        return
    for item in inventory:
        evidence = captured[item["ordinal"]]
        item["sha256"] = evidence["sha256"]
        item["size"] = evidence["size"]
