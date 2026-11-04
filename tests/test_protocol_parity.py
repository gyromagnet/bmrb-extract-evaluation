"""Offline protocol parity tests: no Docker, network, or hosted submission."""
import hashlib
import json

import httpx
import pytest

from bmrb_extract_evaluation.protocol_parity import compare, httpx_hooks, normalize, read_har, read_trace

pytestmark = pytest.mark.small


def test_redaction_and_query():
    row = normalize("POST", "https://example.org/api/session?token=private&keep=yes",
                    "application/json", b'{"token":"private","target_depsys":"onedep"}')
    assert row == {"method": "POST", "path": "/api/session", "query": {"keep": "yes"},
                   "payload": {"target_depsys": "onedep"}}
    assert "private" not in json.dumps(row)


def test_multipart_sha_and_token_redaction():
    boundary = "test-boundary"
    payload = (
        b"--test-boundary\r\nContent-Disposition: form-data; name=\"token\"\r\n\r\nsecret\r\n"
        b"--test-boundary\r\nContent-Disposition: form-data; name=\"file_type\"\r\n\r\nnm-shi\r\n"
        b"--test-boundary\r\nContent-Disposition: form-data; name=\"file\"; filename=\"shifts.str\"\r\n"
        b"Content-Type: application/octet-stream\r\n\r\nABC\r\n--test-boundary--\r\n"
    )
    row = normalize("POST", "https://example.org/api/upload",
                    f"multipart/form-data; boundary={boundary}", payload)
    assert row["payload"] == {"file_type": "nm-shi", "uploads": [
        {"field": "file", "name": "shifts.str", "size": 3,
         "sha256": hashlib.sha256(b"ABC").hexdigest()}]}
    assert "secret" not in json.dumps(row)


def test_httpx_hooks_preserve_request(tmp_path):
    path = tmp_path / "trace.jsonl"
    def handler(request):
        assert request.content == b'{"target_depsys":"onedep","token":"secret"}'
        return httpx.Response(200, json={"ok": True})
    with httpx.Client(transport=httpx.MockTransport(handler), event_hooks=httpx_hooks(path)) as client:
        client.post("https://example.org/api/session",
                    json={"target_depsys": "onedep", "token": "secret"})
    rows = path.read_text().splitlines()
    assert len(rows) == 2
    assert "secret" not in path.read_text()
    assert read_trace(path)[0]["payload"] == {"target_depsys": "onedep"}


def test_har_compare_and_mismatch(tmp_path):
    har = tmp_path / "network.har"
    har.write_text(json.dumps({"log": {"entries": [{"request": {
        "method": "POST", "url": "https://example.org/api/session?token=browser",
        "postData": {"mimeType": "application/json",
                     "text": '{"target_depsys":"onedep","token":"browser"}'}}}]}}))
    browser = read_har(har)
    cli = [normalize("POST", "https://example.org/api/session?token=cli",
                     "application/json", b'{"target_depsys":"onedep","token":"cli"}')]
    assert compare(browser, cli)["equivalent"]
    cli[0]["payload"]["target_depsys"] = "bmrbdep"
    result = compare(browser, cli)
    assert not result["equivalent"]
    assert result["differences"][0]["index"] == 0


def test_polling_is_not_semantic():
    session = normalize("POST", "https://example.org/api/session", "application/json",
                        b'{"target_depsys":"onedep"}')
    poll = normalize("GET", "https://example.org/api/progress?token=secret")
    assert compare([session, poll, poll], [session])["equivalent"]
