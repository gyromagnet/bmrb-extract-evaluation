"""Offline evidence gate for bounded browser journeys; no remote requests.

A browser journey is not scientifically qualified merely because processing
was accepted. Explicit UI expectations and retained artifacts are required.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from bmrb_extract_evaluation.corpus_hosted import summarize_progress

_ACCEPTED_PROCESS = 202
_HTTP_OK = 200
_POSITIVE_VALIDATION = frozenset({"ok", "warning"})
_TERMINAL_STATUSES = frozenset({"completed", "success", "failed", "error", "aborted", "cancelled"})


def _selected_uploads(files: object) -> dict[str, tuple] | None:
    if not isinstance(files, list) or not files:
        return None
    selected = {}
    for item in files:
        if not isinstance(item, dict) or not isinstance(item.get("path"), str):
            return None
        name = Path(item["path"]).name
        if name in selected:
            return None
        selected[name] = (item.get("upload_code"), item.get("bytes"))
    return selected


def _server_uploads(items: object) -> dict[str, tuple] | None:
    if not isinstance(items, list) or not items:
        return None
    observed = {}
    ordinals = set()
    for item in items:
        if not isinstance(item, dict):
            return None
        ordinal = item.get("ordinal")
        name = item.get("original_name")
        if (
            not isinstance(ordinal, int) or isinstance(ordinal, bool)
            or not isinstance(name, str) or name in observed or ordinal in ordinals
        ):
            return None
        ordinals.add(ordinal)
        observed[name] = (item.get("file_type"), item.get("file_size"))
    return observed if ordinals == set(range(1, len(items) + 1)) else None


def _inventory_verified(result: dict) -> bool:
    response = result.get("server_upload_inventory_after_config")
    body = response.get("body") if isinstance(response, dict) and response.get("status") == _HTTP_OK else None
    inventory = body.get("files") if isinstance(body, dict) else None
    selected = _selected_uploads(result.get("files"))
    observed = _server_uploads(inventory)
    return selected is not None and observed is not None and selected == observed


def _progress_summary(result: dict) -> tuple[str, str] | None:
    tasks = result.get("progress_tasks")
    summary = result.get("progress_task_summary")
    if not isinstance(tasks, list) or not tasks or not isinstance(summary, dict):
        return None
    if any(not isinstance(item, dict) or str(item.get("status", "")).lower() not in _TERMINAL_STATUSES for item in tasks):
        return None
    if result.get("progress_terminal") is not True:
        return None
    derived = summarize_progress(tasks)
    execution = summary.get("execution_status")
    validation = summary.get("validation_status")
    if execution != derived["execution_status"] or validation != derived["validation_status"]:
        return None
    if execution not in {"completed", "failed"} or validation not in {"ok", "warning", "error", "unknown"}:
        return None
    return execution, validation


def _download_verified(item: dict, folder: Path) -> bool:
    name = item.get("name")
    if not isinstance(name, str) or Path(name).name != name:
        return False
    path = folder / "downloads" / name
    if not path.is_file() or not isinstance(item.get("sha256"), str):
        return False
    return (
        path.stat().st_size == item.get("bytes")
        and hashlib.sha256(path.read_bytes()).hexdigest() == item["sha256"]
    )


def _downloads_verified(result: dict, folder: Path) -> bool:
    downloads = result.get("downloads")
    if not isinstance(downloads, list) or not downloads:
        return False
    names: set[str] = set()
    for item in downloads:
        if not isinstance(item, dict) or not _download_verified(item, folder):
            return False
        if item["name"] in names:
            return False
        names.add(item["name"])
    return True


def _base_missing(result: dict, folder: Path) -> list[str]:
    missing = []
    if result.get("consent_accepted") is not True:
        missing.append("consent_not_confirmed")
    session = result.get("session_before_upload")
    body = session.get("body") if isinstance(session, dict) else None
    if not isinstance(body, dict) or body.get("target_depsys") != result.get("target") or not result.get("target"):
        missing.append("session_target_unverified")
    if not _inventory_verified(result):
        missing.append("upload_inventory_unverified")
    if result.get("process_enabled") is not True:
        missing.append("process_control_not_enabled")
    if not (folder / "network.har").is_file() or not (folder / "04_configured.png").is_file():
        missing.append("upload_ui_capture_missing")
    return missing


def _progress_text_matches(folder: Path, phrase: str | None) -> bool | None:
    """Return None for uninspectable evidence, False for absent UI text."""
    if not phrase:
        return None
    try:
        snapshot = json.loads((folder / "05_processing_progress.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    text = snapshot.get("body_text") if isinstance(snapshot, dict) else None
    return phrase.casefold() in text.casefold() if isinstance(text, str) else None


def _outcome_issues(result: dict, expect: str) -> tuple[list[str], list[str]]:
    missing = []
    contradictions = []
    outcome = _progress_summary(result)
    if outcome is None:
        missing.append("terminal_task_evidence_missing")
    elif expect == "success":
        if outcome[0] != "completed" or outcome[1] not in _POSITIVE_VALIDATION:
            contradictions.append("expected_success_not_observed")
    elif outcome[0] != "failed" and outcome[1] != "error":
        contradictions.append("expected_failure_not_observed")
    return missing, contradictions


def _ui_issues(
    result: dict, folder: Path, visible_phrase: str | None, progress_phrase: str | None,
) -> tuple[list[str], list[str]]:
    missing = []
    contradictions = []
    if not (folder / "after_processing.png").is_file() or not (folder / "05_processing_progress.png").is_file():
        missing.append("processing_ui_capture_missing")
    progress_visible = _progress_text_matches(folder, progress_phrase)
    if progress_visible is None:
        missing.append("progress_ui_text_unverified")
    elif not progress_visible:
        contradictions.append("expected_progress_text_not_visible")
    if not visible_phrase:
        missing.append("visible_phrase_not_specified")
    elif not isinstance(result.get("visible_text"), str):
        missing.append("visible_text_missing")
    elif visible_phrase.casefold() not in result["visible_text"].casefold():
        contradictions.append("expected_ui_text_not_visible")
    return missing, contradictions


def _submitted_issues(
    result: dict, folder: Path, expect: str, visible_phrase: str | None, progress_phrase: str | None,
) -> tuple[list[str], list[str]]:
    missing = []
    if result.get("status") != "terminal_result_captured":
        missing.append("terminal_ui_capture_missing")
    if result.get("progress_done") is not True:
        missing.append("server_done_not_confirmed")
    if result.get("terminal_ui_settled") is not True:
        missing.append("terminal_ui_not_settled")
    if result.get("process_response_count") != 1 or result.get("process_http_status") != _ACCEPTED_PROCESS:
        missing.append("process_acceptance_unverified")
    if expect == "success" and not _downloads_verified(result, folder):
        missing.append("ui_download_not_verified")
    outcome_missing, outcome_contradictions = _outcome_issues(result, expect)
    ui_missing, ui_contradictions = _ui_issues(result, folder, visible_phrase, progress_phrase)
    missing.extend(outcome_missing)
    missing.extend(ui_missing)
    return missing, [*outcome_contradictions, *ui_contradictions]


def assess(
    result: dict, folder: Path, *, expect: str,
    visible_phrase: str | None = None, progress_phrase: str | None = None,
) -> dict:
    """Return passed/failed/inconclusive, preserving unmet evidence reasons."""
    if expect not in {"upload", "success", "failure"}:
        msg = "expect must be upload, success or failure"
        raise ValueError(msg)
    missing = _base_missing(result, folder)
    contradictions = []
    if expect == "upload":
        if result.get("status") != "configured_not_submitted":
            contradictions.append("upload_only_status_mismatch")
        if result.get("process_response_count"):
            contradictions.append("unexpected_processing")
    else:
        submitted_missing, submitted_contradictions = _submitted_issues(
            result, folder, expect, visible_phrase, progress_phrase,
        )
        missing.extend(submitted_missing)
        contradictions.extend(submitted_contradictions)
    status = "failed" if contradictions else "inconclusive" if missing else "passed"
    return {
        "schema_version": 1,
        "case": result.get("case"),
        "expect": expect,
        "status": status,
        "unverified": missing,
        "contradictions": contradictions,
        "scope": "browser_upload_configuration" if expect == "upload" else "browser_journey",
        "scientific_verdict": "not_assessed",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case_folder", type=Path)
    parser.add_argument("--expect", choices=("upload", "success", "failure"), required=True)
    parser.add_argument("--visible-phrase", help="Expected case-insensitive final UI text for submitted journeys")
    parser.add_argument("--progress-phrase", help="Expected case-insensitive progress UI text for submitted journeys")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    input_path = args.case_folder / "result.json"
    if not input_path.is_file():
        parser.error(
            f"Missing browser case evidence: {input_path}. "
            "Supply an actual capture case directory containing result.json."
        )
    try:
        raw_result = json.loads(input_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        parser.error(f"Unreadable browser case evidence ({type(exc).__name__}): {input_path}")
    if not isinstance(raw_result, dict):
        parser.error(f"Browser case evidence must be a JSON object: {input_path}")
    report = assess(
        raw_result,
        args.case_folder,
        expect=args.expect,
        visible_phrase=args.visible_phrase,
        progress_phrase=args.progress_phrase,
    )
    rendered = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return {"passed": 0, "failed": 1, "inconclusive": 2}[report["status"]]


if __name__ == "__main__":
    raise SystemExit(main())
