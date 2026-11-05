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

    import httpx

    contents = io.BytesIO()
    with zipfile.ZipFile(contents, "w") as archive:
        archive.writestr("reports/conversion.json", '{"errors": 1}')

    def handle(request: httpx.Request) -> httpx.Response:
        assert request.method == "GET"
        assert dict(request.url.params) == {"token": "dummy"}
        if request.url.path == "/api/session":
            return httpx.Response(200, json={"consented": True, "status": "completed", "approved": True})
        assert request.url.path == "/api/download"
        return httpx.Response(200, content=contents.getvalue())

    client = httpx.Client(base_url="https://example.test", transport=httpx.MockTransport(handle))

    result = download_artifacts(client, "dummy", tmp_path / "artifacts")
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
        "output_statistics",
        "nmr_preview",
        "output_files",
        "artifact_download",
    }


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


@pytest.mark.medium
@pytest.mark.parametrize("approve", [False, True])
def test_approval_contract(tmp_path: Path, *, approve: bool) -> None:
    import io
    import json
    import zipfile

    import httpx

    calls = []
    approved = False
    content = io.BytesIO()
    with zipfile.ZipFile(content, "w") as archive:
        archive.writestr("output.str", "data_test\n")

    def handle(request: httpx.Request) -> httpx.Response:
        nonlocal approved
        calls.append((request.method, request.url.path))
        if request.url.path == "/api/session":
            assert dict(request.url.params) == {"token": "private"}
            return httpx.Response(200, json={"consented": True, "status": "completed", "approved": approved})
        if request.url.path == "/api/approve":
            assert request.method == "POST"
            assert json.loads(request.content) == {"token": "private", "approved": True}
            approved = True
            return httpx.Response(200, json={"approved": True})
        assert approved
        assert request.url.path == "/api/download"
        return httpx.Response(200, content=content.getvalue())

    with httpx.Client(base_url="https://example.test", transport=httpx.MockTransport(handle)) as client:
        result = download_artifacts(client, "private", tmp_path / "artifacts", approve_reviewed=approve)
    if approve:
        assert result["status"] == "downloaded"
        assert calls == [
            ("GET", "/api/session"),
            ("POST", "/api/approve"),
            ("GET", "/api/session"),
            ("GET", "/api/download"),
        ]
    else:
        assert result["reason"] == "ApprovalRequired"
        assert calls == [("GET", "/api/session")]


@pytest.mark.medium
@pytest.mark.parametrize(
    ("state", "reason"),
    [
        ({"consented": True, "status": "failed"}, "ConversionNotCompleted"),
        ({"consented": True, "expired": True}, "ExpiredOrUnconsented"),
        ({"consented": False}, "ExpiredOrUnconsented"),
    ],
)
def test_download_state_rejections(tmp_path: Path, state: dict, reason: str) -> None:
    import httpx

    def handle(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/api/session"
        return httpx.Response(200, json=state)

    with httpx.Client(base_url="https://example.test", transport=httpx.MockTransport(handle)) as client:
        assert download_artifacts(client, "private", tmp_path / "artifacts", approve_reviewed=True)["reason"] == reason


@pytest.mark.medium
@pytest.mark.parametrize("status", [401, 404, 409, 500])
def test_download_errors_redacted(tmp_path: Path, status: int) -> None:
    import httpx

    with httpx.Client(
        base_url="https://example.test",
        transport=httpx.MockTransport(lambda _request: httpx.Response(status, json={"error": "private"})),
    ) as client:
        result = download_artifacts(client, "private", tmp_path / "artifacts")
    assert result == {"status": "unavailable", "reason": f"HTTP {status}"}


@pytest.mark.medium
@pytest.mark.parametrize("name", ["../escape", "/absolute", "a/../../escape", "a\\escape", "download.zip"])
def test_archive_rejects_unsafe_paths(tmp_path: Path, name: str) -> None:
    import io
    import zipfile

    from bmrb_extract_evaluation.corpus_download import retain_archive

    contents = io.BytesIO()
    with zipfile.ZipFile(contents, "w") as archive:
        archive.writestr("valid.str", "valid")
        archive.writestr(name, "bad")
    folder = tmp_path / "artifacts"
    assert retain_archive(contents.getvalue(), folder)["reason"] == "UnsafeArchivePath"
    assert not folder.exists()


@pytest.mark.medium
def test_archive_limits_and_existing_evidence(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import io
    import zipfile

    from bmrb_extract_evaluation import corpus_download

    content = io.BytesIO()
    with zipfile.ZipFile(content, "w") as archive:
        archive.writestr("a", "123")
        archive.writestr("b", "456")
    folder = tmp_path / "artifacts"
    monkeypatch.setattr(corpus_download, "MAX_TOTAL_BYTES", 5)
    assert corpus_download.retain_archive(content.getvalue(), folder)["reason"] == "ArchiveSizeLimit"
    assert not folder.exists()
    monkeypatch.setattr(corpus_download, "MAX_TOTAL_BYTES", 20)
    monkeypatch.setattr(corpus_download, "MAX_FILE_BYTES", 2)
    assert corpus_download.retain_archive(content.getvalue(), folder)["reason"] == "ArchiveSizeLimit"
    folder.mkdir()
    (folder / "original").write_bytes(b"evidence")
    assert corpus_download.retain_archive(content.getvalue(), folder)["reason"] == "EvidenceAlreadyExists"
    assert (folder / "original").read_bytes() == b"evidence"


@pytest.mark.medium
@pytest.mark.parametrize("kind", ["malformed", "symlink", "duplicate", "entry_limit"])
def test_archive_invalid_content(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kind: str) -> None:
    import io
    import stat
    import zipfile

    from bmrb_extract_evaluation import corpus_download

    content = io.BytesIO()
    with zipfile.ZipFile(content, "w") as archive:
        archive.writestr("valid", "data")
        if kind == "symlink":
            item = zipfile.ZipInfo("link")
            item.external_attr = (stat.S_IFLNK | 0o777) << 16
            archive.writestr(item, "../escape")
        elif kind == "duplicate":
            with pytest.warns(UserWarning, match="Duplicate name"):
                archive.writestr("valid", "other")
    if kind == "entry_limit":
        monkeypatch.setattr(corpus_download, "MAX_ENTRIES", 0)
    folder = tmp_path / "artifacts"
    if kind == "malformed":
        with pytest.raises(zipfile.BadZipFile):
            corpus_download.retain_archive(b"not zip", folder)
    else:
        assert corpus_download.retain_archive(content.getvalue(), folder)["status"] == "unavailable"
    assert not folder.exists()


@pytest.mark.medium
@pytest.mark.parametrize("response", [{"approved": False}, {"approved": True}])
def test_approval_must_be_confirmed(tmp_path: Path, response: dict) -> None:
    import httpx

    sessions = 0

    def handle(request: httpx.Request) -> httpx.Response:
        nonlocal sessions
        if request.url.path == "/api/session":
            sessions += 1
            return httpx.Response(200, json={"consented": True, "status": "completed", "approved": False})
        assert request.url.path == "/api/approve"
        return httpx.Response(200, json=response)

    with httpx.Client(base_url="https://example.test", transport=httpx.MockTransport(handle)) as client:
        result = download_artifacts(client, "private", tmp_path / "artifacts", approve_reviewed=True)
    assert result["reason"] == ("ApprovalNotConfirmed" if response["approved"] else "ApprovalRejected")
    assert sessions == (2 if response["approved"] else 1)


@pytest.mark.small
def test_explicit_deployment_identities() -> None:
    from bmrb_extract_evaluation.corpus_compare_run import HOSTS
    from bmrb_extract_evaluation.corpus_evidence_shared import HOST_RUNNERS

    assert HOSTS[HOST_RUNNERS["bmrb_hosted"]] == "https://dev.extract.bmrb.io"
    assert HOSTS[HOST_RUNNERS["bmrb_development"]] == "https://dev.extract.bmrb.io"
    assert HOSTS[HOST_RUNNERS["bmrb_production"]] == "https://extract.bmrb.io"
