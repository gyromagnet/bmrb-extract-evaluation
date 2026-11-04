"""Offline browser-smoke contract tests. No Playwright, Docker or hosted I/O."""

from __future__ import annotations

import hashlib
import sys
from typing import TYPE_CHECKING

import pytest

from bmrb_extract_evaluation.browser_smoke import assess, main

if TYPE_CHECKING:
    from pathlib import Path

pytestmark = pytest.mark.small

_UPLOAD_NAME = "reference.cif"
_DATA = b"converted-result"


@pytest.fixture
def upload_case(tmp_path: Path) -> tuple[dict, Path]:
    folder = tmp_path / "A01"
    folder.mkdir()
    (folder / "network.har").write_text('{"log":{"entries":[]}}', encoding="utf-8")
    (folder / "04_configured.png").write_bytes(b"snapshot")
    result = {
        "case": "A01",
        "target": "onedep",
        "consent_accepted": True,
        "session_before_upload": {"status": 200, "body": {"target_depsys": "onedep"}},
        "files": [{
            "path": f"files/{_UPLOAD_NAME}",
            "upload_code": "co-cif",
            "bytes": 42,
            "sha256": "a" * 64,
        }],
        "server_upload_inventory_after_config": {
            "status": 200,
            "body": {"files": [{
                "ordinal": 1, "original_name": _UPLOAD_NAME,
                "file_type": "co-cif", "file_size": 42,
            }]},
        },
        "process_enabled": True,
        "status": "configured_not_submitted",
        "process_response_count": 0,
    }
    return result, folder


def _terminal_case(result: dict, folder: Path, *, validation: str, execution: str) -> None:
    result.update({
        "status": "terminal_result_captured",
        "process_response_count": 1,
        "process_http_status": 202,
        "progress_terminal": True,
        "progress_done": True,
        "terminal_ui_settled": True,
        "progress_tasks": [{
            "task": "convert_nmr_data",
            "status": "completed" if execution == "completed" else "failed",
            "report_status": validation,
        }],
        "progress_task_summary": {
            "execution_status": execution,
            "validation_status": validation,
        },
        "visible_text": "Conversion finished. Review the results.",
    })
    (folder / "05_processing_progress.png").write_bytes(b"progress")
    (folder / "05_processing_progress.json").write_text('{"body_text":"Processing files"}', encoding="utf-8")
    (folder / "after_processing.png").write_bytes(b"result")


def test_upload_only_matches_real_inventory_field_names(upload_case: tuple[dict, Path]) -> None:
    result, folder = upload_case
    report = assess(result, folder, expect="upload")
    assert report["status"] == "passed"
    assert report["scientific_verdict"] == "not_assessed"


def test_incomplete_inventory_is_not_a_pass(upload_case: tuple[dict, Path]) -> None:
    result, folder = upload_case
    result["server_upload_inventory_after_config"]["body"]["files"][0]["file_size"] = 43
    assert assess(result, folder, expect="upload")["status"] == "inconclusive"


def test_duplicate_upload_ordinal_is_not_a_pass(upload_case: tuple[dict, Path]) -> None:
    result, folder = upload_case
    inventory = result["server_upload_inventory_after_config"]["body"]["files"]
    inventory.append(dict(inventory[0]))
    assert assess(result, folder, expect="upload")["status"] == "inconclusive"


def test_upload_only_rejects_unexpected_submission(upload_case: tuple[dict, Path]) -> None:
    result, folder = upload_case
    result["process_response_count"] = 1
    assert assess(result, folder, expect="upload")["status"] == "failed"


def test_no_har_means_no_upload_qualification(upload_case: tuple[dict, Path]) -> None:
    result, folder = upload_case
    (folder / "network.har").unlink()
    assert assess(result, folder, expect="upload")["status"] == "inconclusive"


def test_success_requires_download_and_visible_ui(upload_case: tuple[dict, Path]) -> None:
    result, folder = upload_case
    _terminal_case(result, folder, validation="ok", execution="completed")
    downloaded = folder / "downloads" / "result.zip"
    downloaded.parent.mkdir()
    downloaded.write_bytes(_DATA)
    result["downloads"] = [{
        "name": downloaded.name,
        "sha256": hashlib.sha256(_DATA).hexdigest(),
        "bytes": len(_DATA),
    }]
    report = assess(result, folder, expect="success", progress_phrase="Processing files", visible_phrase="Review the results")
    assert report["status"] == "passed"
    assert report["scientific_verdict"] == "not_assessed"


def test_success_without_download_stays_inconclusive(upload_case: tuple[dict, Path]) -> None:
    result, folder = upload_case
    _terminal_case(result, folder, validation="ok", execution="completed")
    assert assess(result, folder, expect="success", progress_phrase="Processing files", visible_phrase="Conversion finished")["status"] == "inconclusive"


def test_success_with_report_error_fails(upload_case: tuple[dict, Path]) -> None:
    result, folder = upload_case
    _terminal_case(result, folder, validation="error", execution="completed")
    report = assess(result, folder, expect="success", progress_phrase="Processing files", visible_phrase="Conversion finished")
    assert report["status"] == "failed"


def test_completed_with_validation_error_is_failing_journey(upload_case: tuple[dict, Path]) -> None:
    result, folder = upload_case
    _terminal_case(result, folder, validation="error", execution="completed")
    report = assess(result, folder, expect="failure", progress_phrase="Processing files", visible_phrase="Review the results")
    assert report["status"] == "passed"
    assert report["scientific_verdict"] == "not_assessed"


def test_failing_task_is_failing_journey(upload_case: tuple[dict, Path]) -> None:
    result, folder = upload_case
    _terminal_case(result, folder, validation="unknown", execution="failed")
    assert assess(result, folder, expect="failure", progress_phrase="Processing files", visible_phrase="Conversion finished")["status"] == "passed"


def test_missing_ui_phrase_never_passes(upload_case: tuple[dict, Path]) -> None:
    result, folder = upload_case
    _terminal_case(result, folder, validation="error", execution="completed")
    assert assess(result, folder, expect="failure")["status"] == "inconclusive"


def test_wrong_ui_phrase_fails(upload_case: tuple[dict, Path]) -> None:
    result, folder = upload_case
    _terminal_case(result, folder, validation="error", execution="completed")
    assert assess(result, folder, expect="failure", progress_phrase="Processing files", visible_phrase="not-present")["status"] == "failed"


def test_pending_tasks_are_not_terminal(upload_case: tuple[dict, Path]) -> None:
    result, folder = upload_case
    _terminal_case(result, folder, validation="error", execution="completed")
    result["progress_tasks"][0]["status"] = "pending"
    assert assess(result, folder, expect="failure", progress_phrase="Processing files", visible_phrase="Conversion finished")["status"] == "inconclusive"


def test_invalid_expectation_rejected(upload_case: tuple[dict, Path]) -> None:
    result, folder = upload_case
    with pytest.raises(ValueError, match="expect must be"):
        assess(result, folder, expect="scientifically_valid")


def test_progress_screenshot_without_text_does_not_qualify(upload_case: tuple[dict, Path]) -> None:
    result, folder = upload_case
    _terminal_case(result, folder, validation="error", execution="completed")
    (folder / "05_processing_progress.json").unlink()
    report = assess(result, folder, expect="failure",
                    progress_phrase="Processing files", visible_phrase="Conversion finished")
    assert report["status"] == "inconclusive"
    assert "progress_ui_text_unverified" in report["unverified"]


def test_mismatched_visible_progress_fails(upload_case: tuple[dict, Path]) -> None:
    result, folder = upload_case
    _terminal_case(result, folder, validation="error", execution="completed")
    report = assess(result, folder, expect="failure",
                    progress_phrase="Nonexistent task display", visible_phrase="Conversion finished")
    assert report["status"] == "failed"
    assert "expected_progress_text_not_visible" in report["contradictions"]


def test_cached_summary_cannot_override_failed_tasks(upload_case: tuple[dict, Path]) -> None:
    result, folder = upload_case
    _terminal_case(result, folder, validation="error", execution="failed")
    result["progress_task_summary"]["execution_status"] = "completed"
    report = assess(result, folder, expect="failure",
                    progress_phrase="Processing files", visible_phrase="Conversion finished")
    assert report["status"] == "inconclusive"
    assert "terminal_task_evidence_missing" in report["unverified"]


def test_cli_missing_case_folder_reports_actionable_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
) -> None:
    missing = tmp_path / "nonexistent" / "A01"
    monkeypatch.setattr(sys, "argv", ["bmrb-browser-smoke", str(missing), "--expect", "upload"])
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 2
    stderr = capsys.readouterr().err
    assert "Missing browser case evidence" in stderr
    assert str(missing / "result.json") in stderr
    assert "Traceback" not in stderr


def test_terminal_tasks_without_server_done_do_not_qualify(upload_case: tuple[dict, Path]) -> None:
    result, folder = upload_case
    _terminal_case(result, folder, validation="error", execution="completed")
    result["progress_done"] = False
    report = assess(result, folder, expect="failure",
                    progress_phrase="Processing files", visible_phrase="Conversion finished")
    assert report["status"] == "inconclusive"
    assert "server_done_not_confirmed" in report["unverified"]


def test_terminal_tasks_while_ui_is_still_working_do_not_qualify(upload_case: tuple[dict, Path]) -> None:
    result, folder = upload_case
    _terminal_case(result, folder, validation="error", execution="completed")
    result["terminal_ui_settled"] = False
    result["visible_text"] = "Processing… Working… Error: malformed peak list"
    report = assess(result, folder, expect="failure",
                    progress_phrase="Processing files", visible_phrase="Error: malformed peak list")
    assert report["status"] == "inconclusive"
    assert "terminal_ui_not_settled" in report["unverified"]
