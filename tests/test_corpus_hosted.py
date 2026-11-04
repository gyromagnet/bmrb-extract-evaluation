"""Hosted task-status and validation report regression tests."""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

import pytest

from bmrb_extract_evaluation.corpus_conversion import Case
from bmrb_extract_evaluation.corpus_hosted import download_artifacts, summarize_progress, tasks_terminal

if TYPE_CHECKING:
    from pathlib import Path

    import httpx


@pytest.mark.small
def test_completed_conversion_with_validation_errors() -> None:
    tasks = [
        {"task": "convert_model", "status": "completed"},
        {
            "task": "convert_nmr_data",
            "status": "completed",
            "report_status": "Error",
            "report_summary": "Found total 7 errors in NMR data<br />Found total 3 warnings in NMR data",
        },
    ]
    result = summarize_progress(tasks)
    assert result == {
        "execution_status": "completed",
        "conversion_status": "completed",
        "validation_status": "error",
        "validation_errors": 7,
        "validation_warnings": 3,
    }


@pytest.mark.small
def test_missing_report_is_unknown_not_valid() -> None:
    result = summarize_progress([{"task": "convert_nmr_data", "status": "completed"}])
    assert result["validation_status"] == "unknown"
    assert result["validation_errors"] is None


@pytest.mark.small
def test_failed_task_is_execution_failure() -> None:
    result = summarize_progress([{"task": "convert_nmr_data", "status": "failed"}])
    assert result["execution_status"] == "failed"
    assert result["conversion_status"] == "failed"


@pytest.mark.small
def test_explicit_ok_report() -> None:
    result = summarize_progress([{"task": "convert_nmr_data", "status": "completed", "report_status": "OK"}])
    assert result["validation_status"] == "ok"


@pytest.mark.small
def test_aborted_dependent_task_is_terminal_failure() -> None:
    """A failed coordinate step can abort NMR processing without server done."""
    tasks = [
        {"task": "convert_model", "status": "failed"},
        {"task": "convert_nmr_data", "status": "aborted"},
    ]
    assert tasks_terminal(tasks)
    result = summarize_progress(tasks)
    assert result["execution_status"] == "failed"
    assert result["conversion_status"] == "aborted"
    assert result["validation_status"] == "unknown"


@pytest.mark.small
def test_pending_task_prevents_terminal_result() -> None:
    """Do not assume every failed task ends the overall workflow."""
    assert not tasks_terminal([
        {"task": "convert_model", "status": "failed"},
        {"task": "convert_nmr_data", "status": "pending"},
    ])
    assert tasks_terminal([
        {"task": "convert_model", "status": "completed"},
        {"task": "convert_nmr_data", "status": "completed"},
    ])


@pytest.mark.medium
def test_download_artifacts_extracts_zip_and_hashes(tmp_path: Path) -> None:
    """Downloaded scientific artifacts are saved with their exact hashes."""
    import hashlib
    import io
    import zipfile
    from types import SimpleNamespace

    contents = io.BytesIO()
    with zipfile.ZipFile(contents, "w") as archive:
        archive.writestr("reports/conversion.json", '{"errors": 1}')
        archive.writestr("../unwanted.txt", "escape")

    class Client:
        def get(self, *_: object, **__: object) -> object:
            return SimpleNamespace(content=contents.getvalue(), raise_for_status=lambda: None)

    result = download_artifacts(cast("httpx.Client", Client()), "dummy", tmp_path)
    assert result["status"] == "downloaded"
    assert not (tmp_path.parent / "unwanted.txt").exists()
    expected = hashlib.sha256(b'{"errors": 1}').hexdigest()
    assert result["files"] == [{"path": "reports/conversion.json", "sha256": expected, "size": len(b'{"errors": 1}')}]


@pytest.mark.small
def test_terminal_result_preserves_phase_timing(monkeypatch: pytest.MonkeyPatch) -> None:
    """Conversion and metadata timings remain separate without a ZIP download."""
    from bmrb_extract_evaluation import corpus_hosted

    monkeypatch.setattr(corpus_hosted, "api", lambda *_args, **_kwargs: {"files": []})
    result = corpus_hosted.terminal_result(
        cast("httpx.Client", object()),
        "private-token",
        [{"task": "convert_nmr_data", "status": "completed", "report_status": "OK"}],
        42,
        done=True,
        timing={"conversion_observed_seconds": 2.5, "poll_count": 2},
    )
    assert result["timing"]["conversion_observed_seconds"] == pytest.approx(2.5)
    assert result["timing"]["poll_count"] == 2
    assert result["timing"]["retrieval_seconds"]["artifact_download"] is None
    assert set(result["timing"]["retrieval_seconds"]) == {
        "nmr_validation",
        "output_statistics",
        "nmr_preview",
        "output_files",
        "artifact_download",
    }


@pytest.mark.small
def test_terminal_result_reads_validation_rows_on_failed_session(monkeypatch: pytest.MonkeyPatch) -> None:
    """Retain the read-only NMR diagnostics when the ZIP is forbidden."""
    from bmrb_extract_evaluation import corpus_hosted

    called: list[tuple[str, str]] = []

    def fake_api(_client: object, method: str, endpoint: str, **_kwargs: object) -> dict:
        called.append((method, endpoint))
        if endpoint == "nmr_validation":
            return {
                "available": True,
                "status": "Error",
                "errors": [
                    {"type": "format_issue", "count": 1, "rows": [
                        {"description": "Malformed peak list at line 3", "active": True}
                    ]},
                ],
                "warnings": [],
            }
        return {"available": False}

    monkeypatch.setattr(corpus_hosted, "api", fake_api)
    result = corpus_hosted.terminal_result(
        cast("httpx.Client", object()),
        "private-token",
        [{"task": "convert_nmr_data", "status": "completed", "report_status": "Error"}],
        42,
        done=True,
    )
    assert result["validation_status"] == "error"
    assert result["nmr_validation"]["errors"][0]["rows"][0]["description"] == "Malformed peak list at line 3"
    assert ("GET", "nmr_validation") in called
    assert all(method == "GET" for method, _ in called)
    assert ("GET", "download") not in called
    assert result["artifacts"] is None


@pytest.mark.small
def test_progress_timeout_retains_conversion_id_and_timings(monkeypatch: pytest.MonkeyPatch) -> None:
    """A BMRB HTTP timeout must not discard an accepted conversion."""
    import httpx

    from bmrb_extract_evaluation import corpus_hosted

    case = Case(
        path="example.str",
        pathway="bmrbdep",
        category="chemical_shifts",
        format="NMR-STAR",
        provenance="test",
        file_type="nm-shi",
        reader_code="nmr-star",
    )

    # Replace network and filesystem-facing operations to keep this hermetic.
    monkeypatch.setattr(corpus_hosted, "inputs", lambda _case: ("bmrbdep", []))

    def fake_api(_client: object, method: str, endpoint: str, **_kwargs: object) -> dict:
        if endpoint == "session":
            return {"consented": True, "conversion_id": None}
        if endpoint == "process":
            return {"conversion_id": 99}
        if endpoint == "progress":
            msg = "simulated"
            raise httpx.ReadTimeout(msg)
        return {}

    monkeypatch.setattr(corpus_hosted, "api", fake_api)
    result = corpus_hosted.run_case(cast("httpx.Client", object()), "private", case, 60)
    assert result["status"] == "error"
    assert result["error"] == "ReadTimeout"
    assert result["conversion_id"] == 99
    assert result["timing"]["polling_seconds"] >= 0
    assert result["timing"]["conversion_observed_seconds"] >= 0
