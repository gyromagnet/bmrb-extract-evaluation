"""Browser request-body evidence is never inferred from source-file paths."""

import hashlib
import json

import pytest

from bmrb_extract_evaluation.browser_upload_evidence import (
    apply_upload_evidence,
    compile_upload_evidence,
    project_playwright_request,
    project_upload_request,
)
from bmrb_extract_evaluation.protocol_parity import compare, normalize

pytestmark = pytest.mark.small

_BOUNDARY = "evidence-test"


def _request_bytes(name="model.cif", body=b"TEST", code="co-cif"):
    return (
        b'--evidence-test\r\nContent-Disposition: form-data; name="token"\r\n\r\nprivate-token\r\n'
        b'--evidence-test\r\nContent-Disposition: form-data; name="file_type"\r\n\r\n'
        + code.encode()
        + b'\r\n--evidence-test\r\nContent-Disposition: form-data; name="file"; filename="'
        + name.encode()
        + b'"\r\nContent-Type: application/octet-stream\r\n\r\n'
        + body
        + b"\r\n--evidence-test--\r\n"
    )


def _observed(body=b"TEST"):
    return project_upload_request(
        "POST",
        "https://example.org/api/upload",
        f"multipart/form-data; boundary={_BOUNDARY}",
        _request_bytes(body=body),
    )


def _inventory():
    return {"status": 200, "body": {"files": [{"ordinal": 1, "original_name": "model.cif", "file_type": "co-cif"}]}}


def _selected(body=b"TEST"):
    return [
        {
            "path": "files/model.cif",
            "upload_code": "co-cif",
            "sha256": hashlib.sha256(body).hexdigest(),
            "bytes": len(body),
        }
    ]


def test_network_body_digest_excludes_token_and_raw_bytes():
    row = _observed()
    assert row == {"status": "captured", "name": "model.cif", "sha256": hashlib.sha256(b"TEST").hexdigest(), "size": 4}
    assert "private-token" not in json.dumps(row)
    assert "TEST" not in json.dumps(row)


def test_nonupload_and_missing_body():
    assert project_upload_request("GET", "https://example.org/api/session", "", None) is None
    assert project_upload_request("POST", "https://example.org/api/upload", "multipart/form-data", None) == {
        "status": "unavailable"
    }


def test_browser_upload_evidence_complete():
    report = compile_upload_evidence([_observed()], _inventory(), _selected())
    assert report["status"] == "complete"
    assert report["issues"] == []
    assert report["uploads"][0]["ordinal"] == 1


def test_source_digest_does_not_substitute_for_network_bytes():
    report = compile_upload_evidence([{"status": "unavailable"}], _inventory(), _selected())
    assert report["status"] == "inconclusive"
    assert report["uploads"] == []


def test_transmitted_bytes_mismatch_is_not_accepted():
    report = compile_upload_evidence([_observed(body=b"OTHER")], _inventory(), _selected())
    assert report["status"] == "inconclusive"
    assert "selected_vs_transmitted_mismatch" in report["issues"]


def test_duplicate_filename_is_not_assumed_unique():
    report = compile_upload_evidence([_observed(), _observed()], _inventory(), _selected())
    assert report["status"] == "inconclusive"


def test_attached_digest_evidence_enriches_inventory(tmp_path):
    report = compile_upload_evidence([_observed()], _inventory(), _selected())
    har = tmp_path / "network.har"
    har.write_text('{"log":{"entries":[]}}')
    report["har_sha256"] = hashlib.sha256(har.read_bytes()).hexdigest()
    path = tmp_path / "browser-upload.json"
    path.write_text(json.dumps(report))
    browser = [
        {
            "method": "GET",
            "path": "/api/upload_files",
            "inventory": [
                {"ordinal": 1, "file_type": "co-cif", "original_name": "model.cif"},
            ],
        },
        {"method": "POST", "path": "/api/upload", "payload": {}, "status": 201},
        normalize("PATCH", "https://example.org/api/session", "application/json", b'{"target_depsys":"onedep"}'),
        {"method": "POST", "path": "/api/process", "status": 202},
    ]
    cli = [
        normalize("PATCH", "https://example.org/api/session", "application/json", b'{"target_depsys":"onedep"}'),
        {
            "method": "POST",
            "path": "/api/upload",
            "status": 201,
            "payload": {
                "file_type": "co-cif",
                "uploads": [
                    {
                        "sha256": hashlib.sha256(b"TEST").hexdigest(),
                        "size": 4,
                    }
                ],
            },
        },
        {"method": "POST", "path": "/api/process", "status": 202},
    ]
    apply_upload_evidence(browser, path, har)
    assert compare(browser, cli)["status"] == "equivalent"


def test_inconsistent_inventory_blocks_byte_qualification(tmp_path):
    report = compile_upload_evidence([_observed()], _inventory(), _selected())
    har = tmp_path / "network.har"
    har.write_text('{"log":{"entries":[]}}')
    report["har_sha256"] = hashlib.sha256(har.read_bytes()).hexdigest()
    path = tmp_path / "browser-upload.json"
    path.write_text(json.dumps(report))
    rows = [
        {
            "method": "GET",
            "path": "/api/upload_files",
            "inventory": [
                {"ordinal": 1, "file_type": "nm-shi", "original_name": "model.cif"},
            ],
        }
    ]
    apply_upload_evidence(rows, path, har)
    assert any(row.get("evidence_issue") for row in rows)


def test_missing_inventory_never_qualifies():
    report = compile_upload_evidence([_observed()], {}, _selected())
    assert report["status"] == "inconclusive"


def test_evidence_from_another_har_is_rejected(tmp_path):
    report = compile_upload_evidence([_observed()], _inventory(), _selected())
    har = tmp_path / "network.har"
    har.write_text('{"log":{"entries":[]}}')
    report["har_sha256"] = "0" * 64
    path = tmp_path / "browser-upload.json"
    path.write_text(json.dumps(report))
    rows = [
        {
            "method": "GET",
            "path": "/api/upload_files",
            "inventory": [
                {"ordinal": 1, "file_type": "co-cif", "original_name": "model.cif"},
            ],
        }
    ]
    apply_upload_evidence(rows, path, har)
    assert any(row.get("evidence_issue") for row in rows)


def test_nonupload_playwright_event_is_ignored():
    class Request:
        method = "GET"
        url = "https://example.org/api/session"

        def __init__(self) -> None:
            self.headers: dict[str, str] = {}

        @property
        def post_data_buffer(self):
            msg = "Must not inspect non-upload request bodies"
            raise AssertionError(msg)

    assert project_playwright_request(Request()) is None
