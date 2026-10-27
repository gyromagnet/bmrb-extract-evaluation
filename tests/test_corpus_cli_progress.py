"""Hermetic contracts for the staged corpus submission CLI."""

from __future__ import annotations

import io
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import cast

import httpx
import pytest

from bmrb_extract_evaluation import corpus_evidence, corpus_evidence_shared, corpus_explicit, corpus_hosted
from bmrb_extract_evaluation.corpus_progress import StageCallback, StageReporter
from bmrb_extract_evaluation.corpus_submission import parse_files


@pytest.mark.medium
def test_stage_reporter_is_immediately_persisted(tmp_path: Path) -> None:
    stream = io.StringIO()
    path = tmp_path / "status.jsonl"
    reporter = StageReporter(path, stream=stream)
    report = reporter.for_instance("pdbj_hosted")
    report("upload.1", "started", "shifts.str (nm-shi)")
    report("upload.1", "failed", "HTTP 422")
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    assert [row["state"] for row in rows] == ["started", "failed"]
    assert rows[1]["stage"] == "upload.1"
    assert "HTTP 422" in stream.getvalue()
    assert reporter.events_for("bmrb_hosted") == []


@pytest.mark.medium
def test_machine_events_are_json_lines(tmp_path: Path) -> None:
    stream = io.StringIO()
    reporter = StageReporter(tmp_path / "status.jsonl", json_events=True, stream=stream)
    reporter.emit("pdbj_local", "conversion", "completed")
    assert json.loads(stream.getvalue())["stage"] == "conversion"


@pytest.mark.medium
def test_local_conversion_uses_only_declared_inputs(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    source = tmp_path / "shifts.str"
    source.write_text("data_test", encoding="utf-8")
    submission = parse_files([f"chemical_shifts={source}"], "bmrbdep")
    monkeypatch.setattr(corpus_explicit.corpus_profiles, "resolve_images", lambda _: ("maxit:test", "nmr:test"))
    monkeypatch.setattr(corpus_explicit, "require_docker_runtime", lambda _: None)
    called = []

    def fake_convert(inputs: object, **kwargs: object) -> SimpleNamespace:
        called.append((inputs, kwargs))
        return SimpleNamespace(
            success=True,
            error=None,
            analysis=SimpleNamespace(status="OK", error_total=0, warning_total=0, error=None),
        )

    monkeypatch.setattr(corpus_explicit, "convert_nmr_data", fake_convert)
    reporter = StageReporter(tmp_path / "status.jsonl", stream=io.StringIO())
    row = corpus_explicit.local_run(
        submission,
        "pdbj",
        tmp_path / "attempt/local-profiles/pdbj_local",
        on_stage=reporter.for_instance("pdbj_local"),
    )
    assert row["collection_status"] == "observed"
    assert row["execution_status"] == "completed"
    assert row["validation_status"] == "ok"
    assert len(called) == 1
    assert len(called[0][0]) == 1
    assert called[0][1]["model_cif"] is None
    assert any(event["stage"] == "intake.prepare" for event in reporter.events)


@pytest.mark.medium
def test_hosted_progress_reports_upload_and_validation(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    source = tmp_path / "shifts.str"
    source.write_text("data_test", encoding="utf-8")
    submission = parse_files([f"chemical_shifts={source}"], "bmrbdep")
    called = []

    def fake_api(_client: object, method: str, endpoint: str, **kwargs: object) -> dict:
        called.append((method, endpoint, kwargs))
        if endpoint == "session":
            return {"consented": True, "expired": False, "conversion_id": None}
        if endpoint == "process":
            return {"conversion_id": 123}
        if endpoint == "progress":
            return {
                "done": True,
                "tasks": [
                    {
                        "task": "convert_nmr_data",
                        "status": "completed",
                        "report_status": "Error",
                        "report_summary": "Found total 2 errors in NMR data",
                    },
                ],
            }
        return {}

    monkeypatch.setattr(corpus_hosted, "api", fake_api)
    messages = []
    result = corpus_hosted.run_case(
        cast("httpx.Client", object()),
        "private-token",
        None,
        30,
        submission=submission,
        on_stage=lambda *args: messages.append(args),
    )
    assert result["execution_status"] == "completed"
    assert result["validation_status"] == "error"
    assert result["validation_errors"] == 2
    assert [endpoint for method, endpoint, _ in called if method == "POST"] == [
        "upload",
        "process",
    ]
    assert ("upload.1", "completed", "shifts.str") in messages
    assert any(stage == "task.convert_nmr_data" and state == "warning" for stage, state, _ in messages)
    assert any(stage == "validation" and state == "failed" for stage, state, _ in messages)


@pytest.mark.medium
def test_upload_http_failure_identifies_stage(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    source = tmp_path / "input.str"
    source.write_text("data", encoding="utf-8")
    submission = parse_files([f"chemical_shifts={source}"], "bmrbdep")

    def fake_api(_client: object, _method: str, endpoint: str, **_kwargs: object) -> dict:
        if endpoint == "session":
            return {"consented": True, "conversion_id": None}
        if endpoint == "upload":
            request = httpx.Request("POST", "https://test.example/api/upload")
            msg = "denied"
            raise httpx.HTTPStatusError(
                msg,
                request=request,
                response=httpx.Response(422, request=request),
            )
        return {}

    monkeypatch.setattr(corpus_hosted, "api", fake_api)
    events = []
    with pytest.raises(httpx.HTTPStatusError):
        corpus_hosted.run_case(
            cast("httpx.Client", object()),
            "private-token",
            None,
            30,
            submission=submission,
            on_stage=lambda *args: events.append(args),
        )
    assert ("upload.1", "failed", "HTTP 422") in events
    assert "private-token" not in str(events)


@pytest.mark.medium
def test_collect_records_stage_events_and_skips_unused_targets(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    source = tmp_path / "shifts.str"
    source.write_text("data_test", encoding="utf-8")
    submission = parse_files([f"chemical_shifts={source}"], "bmrbdep")
    monkeypatch.setattr(
        corpus_evidence_shared,
        "version_snapshot",
        lambda _targets=None: {name: {"status": "test"} for name in corpus_evidence.INSTANCES},
    )

    def fake_local(_submission: object, _profile: str, _folder: Path, *, on_stage: StageCallback) -> dict:
        on_stage("conversion", "completed", "fake")
        return {
            "collection_status": "observed",
            "input_bundle": submission.record(),
            "execution_status": "completed",
            "validation_status": "ok",
        }

    monkeypatch.setattr(corpus_explicit, "local_run", fake_local)
    output = tmp_path / "evidence"
    result = corpus_explicit.collect(
        submission,
        out=output,
        remote=False,
        skip_local=False,
        timeout=30,
        instances=("pdbj_local",),
    )
    assert result["status"] == "completed"
    assert result["instances"]["pdbj_hosted"]["collection_status"] == "not_run"
    run = json.loads((output / "runs.jsonl").read_text().splitlines()[0])
    assert run["observations"]["pdbj_local"]["stage_events"][-1]["stage"] == "conversion"
    progress = Path(result["progress_log"]).read_text(encoding="utf-8")
    assert '"stage": "conversion"' in progress
    assert len((output / "cases.jsonl").read_text().splitlines()) == 1


@pytest.mark.medium
def test_empty_execution_selection_is_invalid(tmp_path: Path) -> None:
    source = tmp_path / "shifts.str"
    source.write_text("data", encoding="utf-8")
    submission = parse_files([f"chemical_shifts={source}"], "bmrbdep")
    with pytest.raises(ValueError, match="No environments selected"):
        corpus_explicit.collect(submission, out=tmp_path / "out", remote=False, skip_local=True, timeout=30)


@pytest.mark.medium
def test_dry_run_does_not_execute(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    source = tmp_path / "sample.nef"
    source.write_text("data_test", encoding="utf-8")
    monkeypatch.setattr("sys.argv", ["corpus_evidence", "--file", f"nef={source}", "--target", "bmrbdep", "--dry-run"])

    def refuse(*_args: object, **_kwargs: object) -> None:
        pytest.fail("dry-run must not submit")

    monkeypatch.setattr(corpus_explicit, "collect", refuse)
    corpus_evidence.main()
    result = json.loads(capsys.readouterr().out)
    assert result["status"] == "validated"
    assert result["submission"]["files"][0]["file_type"] == "nm-uni-nef"


@pytest.mark.medium
def test_live_local_log_reports_internal_task_and_first_error(tmp_path: Path) -> None:
    from bmrb_extract_evaluation.corpus_progress import follow_local_log

    log = tmp_path / "driver.stdout.log"
    events = []

    def operation() -> int:
        log.write_text(
            "+NmrDpUtility.op() starting op nmr-cs-mr-merge - task __validateInputSource\n"
            "+NmrDpValidation.validateInputSource() ++ Error - invalid NEF dictionary\n",
            encoding="utf-8",
        )
        return 5

    value = follow_local_log(operation, log, lambda *args: events.append(args), interval=0.001)
    assert value == 5
    assert ("driver.__validateInputSource", "running", "NmrDpUtility task entered") in events
    assert any(stage == "driver.diagnostic" and state == "warning" for stage, state, _ in events)


@pytest.mark.small
def test_unknown_execution_is_not_reported_as_completed() -> None:
    observations = {
        "pdbj_hosted": {
            "collection_status": "observed",
            "execution_status": "unknown",
            "validation_status": "unknown",
            "status": "inconclusive",
        }
    }
    assert corpus_explicit._outcome(observations, {"pdbj_hosted"}) == "inconclusive"


@pytest.mark.small
def test_validation_error_fails_even_if_conversion_completed() -> None:
    observations = {
        "pdbj_local": {
            "collection_status": "observed",
            "execution_status": "completed",
            "validation_status": "error",
        }
    }
    assert corpus_explicit._outcome(observations, {"pdbj_local"}) == "failed"


@pytest.mark.small
def test_empty_version_selection_never_probes_remote_or_docker(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def unexpected(*_args: object) -> None:
        pytest.fail("Unselected environment must not be probed")

    monkeypatch.setattr(corpus_evidence_shared.corpus_versions, "remote_versions", unexpected)
    monkeypatch.setattr(corpus_evidence_shared.corpus_versions, "local_image", unexpected)
    snapshots = corpus_evidence_shared.version_snapshot(set())
    assert all(value["status"] == "not_inspected" for value in snapshots.values())


@pytest.mark.large
@pytest.mark.smoke
def test_module_entrypoint_dry_run_avoids_circular_import(tmp_path: Path) -> None:
    """Exercise real python -m imports without Docker or remote side effects."""
    sample = tmp_path / "shifts.str"
    sample.write_text("data_test\n", encoding="utf-8")
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "bmrb_extract_evaluation.corpus_evidence",
            "--file",
            f"chemical_shifts={sample}",
            "--target",
            "bmrbdep",
            "--dry-run",
        ],
        cwd=Path(__file__).resolve().parents[1],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert payload["status"] == "validated"
    assert [item["name"] for item in payload["submission"]["files"]] == [sample.name]
    assert "Traceback" not in result.stderr


@pytest.mark.large
@pytest.mark.smoke
@pytest.mark.parametrize(
    "modules",
    [
        ("bmrb_extract_evaluation.corpus_evidence", "bmrb_extract_evaluation.corpus_explicit"),
        ("bmrb_extract_evaluation.corpus_explicit", "bmrb_extract_evaluation.corpus_evidence"),
    ],
)
def test_corpus_entry_modules_import_in_both_orders(modules: tuple[str, str]) -> None:
    """Prevent a dependency cycle between shared helpers and the CLI facade."""
    statement = "; ".join(f"import {module}" for module in modules)
    result = subprocess.run(
        [sys.executable, "-c", statement],
        cwd=Path(__file__).resolve().parents[1],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert result.returncode == 0, result.stderr
