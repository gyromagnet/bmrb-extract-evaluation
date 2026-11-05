"""Offline protocol parity tests: no Docker, network, or hosted submission."""

import hashlib
import json

import httpx
import pytest

from bmrb_extract_evaluation.protocol_parity import compare, httpx_hooks, normalize, read_har, read_trace

pytestmark = pytest.mark.small


def test_redaction_and_query():
    row = normalize(
        "POST",
        "https://example.org/api/session?token=private&keep=yes",
        "application/json",
        b'{"token":"private","target_depsys":"onedep"}',
    )
    assert row == {
        "method": "POST",
        "path": "/api/session",
        "query": {"keep": "yes"},
        "payload": {"target_depsys": "onedep"},
    }
    assert "private" not in json.dumps(row)


def test_multipart_sha_and_token_redaction():
    boundary = "test-boundary"
    payload = (
        b'--test-boundary\r\nContent-Disposition: form-data; name="token"\r\n\r\nsecret\r\n'
        b'--test-boundary\r\nContent-Disposition: form-data; name="file_type"\r\n\r\nnm-shi\r\n'
        b'--test-boundary\r\nContent-Disposition: form-data; name="file"; filename="shifts.str"\r\n'
        b"Content-Type: application/octet-stream\r\n\r\nABC\r\n--test-boundary--\r\n"
    )
    row = normalize("POST", "https://example.org/api/upload", f"multipart/form-data; boundary={boundary}", payload)
    assert row["payload"] == {
        "file_type": "nm-shi",
        "uploads": [{"field": "file", "name": "shifts.str", "size": 3, "sha256": hashlib.sha256(b"ABC").hexdigest()}],
    }
    assert "secret" not in json.dumps(row)


def test_httpx_hooks_preserve_request(tmp_path):
    path = tmp_path / "trace.jsonl"

    def handler(request):
        assert request.content == b'{"target_depsys":"onedep","token":"secret"}'
        return httpx.Response(200, json={"ok": True})

    with httpx.Client(transport=httpx.MockTransport(handler), event_hooks=httpx_hooks(path)) as client:
        client.post("https://example.org/api/session", json={"target_depsys": "onedep", "token": "secret"})
    rows = path.read_text().splitlines()
    assert len(rows) == 2
    assert "secret" not in path.read_text()
    assert read_trace(path)[0]["payload"] == {"target_depsys": "onedep"}


def test_har_attachment_and_effective_upload_state(tmp_path):
    """Browser post-upload PATCH and inventory are semantically equivalent."""
    har = tmp_path / "network.har"
    (tmp_path / "patch.json").write_text('{"ordinal":2,"file_type":"nm-shi","token":"secret"}')
    (tmp_path / "inventory.json").write_text(
        json.dumps({
            "files": [
                {"ordinal": 1, "file_type": "co-cif", "token": "secret"},
                {"ordinal": 2, "file_type": "nm-shi"},
                {"ordinal": 3, "file_type": "nm-res-cya"},
            ]
        })
    )

    def entry(method, endpoint, post=None, response=None, status=200):
        return {
            "request": {
                "method": method,
                "url": "https://example.org/api/" + endpoint,
                **({"postData": post} if post is not None else {}),
            },
            "response": {"status": status, **({"content": response} if response is not None else {})},
        }

    entries = [
        entry("POST", "new_consent", status=200),
        *[entry("POST", "upload", status=201) for _ in range(3)],
        entry("PATCH", "upload", {"_file": "patch.json", "mimeType": "application/json"}),
        entry("GET", "upload_files", response={"_file": "inventory.json"}),
        entry("POST", "process", status=202),
        *[entry("GET", "session") for _ in range(20)],
    ]
    har.write_text(json.dumps({"log": {"entries": entries}}))
    browser = read_har(har)
    cli = [
        {"method": "PATCH", "path": "/api/session", "payload": {"target_depsys": "onedep"}},
        *[
            {
                "method": "POST",
                "path": "/api/upload",
                "payload": {"file_type": code, "uploads": [{"name": name, "size": 10, "sha256": "a" * 64}]},
                "status": 201,
            }
            for code, name in [
                ("co-cif", "model.cif"),
                ("nm-shi", "shifts.str"),
                ("nm-res-cya", "upper.upl"),
            ]
        ],
        {"method": "POST", "path": "/api/process", "status": 202},
    ]
    report = compare(browser, cli)
    assert report["status"] == "inconclusive"
    assert report["differences"] == []
    assert [v["file_type"] for v in report["uploads"]["browser"]] == ["co-cif", "nm-shi", "nm-res-cya"]
    assert "upload_1.sha256" in report["unverified"]
    assert "target_depsys" in report["unverified"]
    assert "secret" not in json.dumps(report)
    assert report["browser_requests"] > report["cli_requests"]

    cli[2] = {
        **cli[2],
        "payload": {
            "file_type": "nm-res-cns",
            "uploads": [{"name": "shifts.str", "size": 10, "sha256": "a" * 64}],
        },
    }
    mismatch = compare(browser, cli)
    assert mismatch["status"] == "mismatch"
    assert any(v["field"] == "file_type" for v in mismatch["differences"])


def test_known_bytes_and_target_are_equivalent():
    browser = [
        {"method": "PATCH", "path": "/api/session", "payload": {"target_depsys": "onedep"}},
        {
            "method": "POST",
            "path": "/api/upload",
            "status": 201,
            "payload": {"file_type": "nm-shi", "uploads": [{"sha256": "a" * 64, "size": 10}]},
        },
        {"method": "POST", "path": "/api/process", "status": 202},
    ]
    cli = [dict(item) for item in browser]
    assert compare(browser, cli)["status"] == "equivalent"


def test_missing_har_attachment_not_empty_body(tmp_path):
    path = tmp_path / "network.har"
    path.write_text(
        json.dumps({
            "log": {
                "entries": [
                    {
                        "request": {
                            "method": "PATCH",
                            "url": "https://example.org/api/upload",
                            "postData": {"_file": "absent.json", "mimeType": "application/json", "text": ""},
                        },
                        "response": {"status": 200},
                    },
                ]
            }
        })
    )
    record = read_har(path)[0]
    assert record["body_unavailable"] is True
    assert record["payload"] == {}


def test_har_attachment_rejects_path_traversal(tmp_path):
    path = tmp_path / "network.har"
    path.write_text(
        json.dumps({
            "log": {
                "entries": [
                    {
                        "request": {
                            "method": "PATCH",
                            "url": "https://example.org/api/upload",
                            "postData": {"_file": "../outside.json"},
                        },
                        "response": {"status": 200},
                    },
                ]
            }
        })
    )
    record = read_har(path)[0]
    assert record["body_unavailable"] is True


def test_trace_joins_status_without_kind_metadata(tmp_path):
    path = tmp_path / "trace.jsonl"
    path.write_text(
        "\n".join(
            json.dumps(row)
            for row in [
                {"kind": "request", "method": "POST", "path": "/api/process", "payload": {}, "query": {}},
                {"kind": "response", "method": "POST", "path": "/api/process", "status": 202},
            ]
        )
        + "\n"
    )
    assert read_trace(path) == [{"method": "POST", "path": "/api/process", "query": {}, "payload": {}, "status": 202}]


def test_no_submissions_is_inconclusive():
    session = normalize("POST", "https://example.org/api/new_consent")
    assert compare([session], [session])["status"] == "inconclusive"


def test_har_params_fallback_redacts_and_marks_partial_evidence(tmp_path):
    path = tmp_path / "network.har"
    path.write_text(
        json.dumps({
            "log": {
                "entries": [
                    {
                        "request": {
                            "method": "POST",
                            "url": "https://example.org/api/upload?token=private",
                            "postData": {
                                "mimeType": "multipart/form-data",
                                "params": [
                                    {"name": "token", "value": "secret"},
                                    {"name": "file_type", "value": "nm-shi"},
                                    {"name": "file", "fileName": "/private/shifts.str"},
                                ],
                            },
                        },
                        "response": {"status": 201},
                    }
                ]
            }
        })
    )
    row = read_har(path)[0]
    assert row["payload"] == {
        "file_type": "nm-shi",
        "uploads": [{"field": "file", "name": "shifts.str"}],
    }
    assert row["body_unavailable"] is True
    assert row["status"] == 201
    assert "secret" not in json.dumps(row)
    assert "private" not in json.dumps(row)
