"""Diagnostics must be read-only, bounded, and redact credentials."""

from __future__ import annotations

import httpx
import pytest

from bmrb_extract_evaluation.corpus_diagnostics import diagnostic, redact, strip_html


@pytest.mark.small
def test_report_summary_plain_text() -> None:
    assert strip_html("Found <b>one</b> &amp; two") == "Found one & two"


@pytest.mark.small
def test_recursive_token_redaction() -> None:
    value = {"token": "private", "list": [{"session_token": "private", "error": "bad"}]}
    assert redact(value) == {"list": [{"error": "bad"}]}


@pytest.mark.small
def test_diagnostic_uses_only_get_and_checks_identity() -> None:
    calls = []

    def responder(request: httpx.Request) -> httpx.Response:
        calls.append(request.method)
        if request.url.path.endswith("/session"):
            return httpx.Response(200, json={"conversion_id": 8000200, "token": "secret"})
        if request.url.path.endswith("/progress"):
            return httpx.Response(
                200,
                json={
                    "done": True,
                    "tasks": [
                        {
                            "task": "convert_nmr_data",
                            "status": "completed",
                            "report_status": "Error",
                            "report_summary": "<p>error description</p>",
                        }
                    ],
                },
            )
        if request.url.path.endswith("/output_files"):
            return httpx.Response(200, json={"files": []})
        return httpx.Response(200, json={"data": [{"token": "private", "category": "test"}]})

    with httpx.Client(transport=httpx.MockTransport(responder), base_url="https://example.org") as client:
        result = diagnostic(client, "private", 8000200)
    assert calls == ["GET"] * 5
    assert result["requests"]["progress"]["tasks"][0]["report_summary"] == "error description"
    assert result["requests"]["nmr_preview"] == {"data": [{"category": "test"}]}


@pytest.mark.small
def test_diagnostic_rejects_stale_session() -> None:
    def responder(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"conversion_id": 7})

    with httpx.Client(transport=httpx.MockTransport(responder), base_url="https://example.org") as client:
        result = diagnostic(client, "private", 8000200)
    assert result["error"] == "ConversionIdMismatch"
    assert list(result["requests"]) == ["session"]
