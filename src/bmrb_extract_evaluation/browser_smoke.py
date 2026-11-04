"""Offline evidence gate for bounded browser journeys; no remote requests.

A browser journey is not scientifically qualified merely because processing
was accepted. Explicit UI expectations and retained artifacts are required.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

_ACCEPTED_PROCESS = 202
_POSITIVE_VALIDATION = frozenset({"ok", "warning"})
_TERMINAL_STATUSES = frozenset({"completed", "success", "failed", "error", "aborted", "cancelled"})


def _inventory_verified(result: dict) -> bool:
    response = result.get("server_upload_inventory_after_config")
    if not isinstance(response, dict) or response.get("status") != 200:
        return False
    body = response.get("body")
    inventory = body.get("files") if isinstance(body, dict) else None
    selected = result.get("files")
    if not isinstance(inventory, list) or not isinstance(selected, list) or not selected:
        return False
    if len(selected) != len(inventory):
        return False
    expected = {}
    for file in selected:
        if not isinstance(file, dict) or not isinstance(file.get("path"), str):
            return False
        name = Path(file["path"]).name
        if name in expected:
            return False
        expected[name] = (file.get("upload_code"), file.get("bytes"))
    observed = {}
    for entry in inventory:
        if not isinstance(entry, dict):
            return False
        ordinal = entry.get("ordinal")
        name = entry.get("original_name")
        if not isinstance(ordinal, int) or isinstance(ordinal, bool) or ordinal in observed:
            return False
        observed[ordinal] = (name, entry.get("file_type"), entry.get("file_size"))
    if set(observed) != set(range(1, len(selected) + 1)):
        return False
    for name, code, size in observed.values():
        if name not in expected or code != expected[name][0] or size != expected[name][1]:
            return False
    return True


def _progress_summary(result: dict) -> tuple[str, str] | None:
    tasks = result.get("progress_tasks")
    summary = result.get("progress_task_summary")
    if not isinstance(tasks, list) or not tasks or not isinstance(summary, dict):
        return None
    if any(not isinstance(item, dict) or str(item.get("status", "")).lower() not in _TERMINAL_STATUSES for item in tasks):
        return None
    if result.get("progress_terminal") is not True:
        return None
    execution = summary.get("execution_status")
    validation = summary.get("validation_status")
    if execution not in {"completed", "failed"} or validation not in {"ok", "warning", "error", "unknown"}:
        return None
    return execution, validation


def _downloads_verified(result: dict, folder: Path) -> bool:
    downloads = result.get("downloads")
    if not isinstance(downloads, list) or not downloads:
        return False
    names: set[str] = set()
    for item in downloads:
        if not isinstance(item, dict) or not isinstance(item.get("name"), str):
            return False
        name = item["name"]
        if Path(name).name != name or name in names:
            return False
        names.add(name)
        path = folder / "downloads" / name
        if not path.is_file() or not isinstance(item.get("sha256"), str):
            return False
        if path.stat().st_size != item.get("bytes"):
            return False
        if hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
            return False
    return True


def assess(result: dict, folder: Path, *, expect: str, visible_phrase: str | None = None) -> dict:
    """Return passed/failed/inconclusive, preserving unmet evidence reasons."""
    if expect not in {"upload", "success", "failure"}:
        msg = "expect must be upload, success or failure"
        raise ValueError(msg)
    missing: list[str] = []
    contradictory: list[str] = []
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

    if expect == "upload":
        if result.get("status") != "configured_not_submitted":
            contradictory.append("upload_only_status_mismatch")
        if result.get("process_response_count", 0):
            contradictory.append("unexpected_processing")
    else:
        if result.get("status") != "terminal_result_captured":
            missing.append("terminal_ui_capture_missing")
        if result.get("process_response_count") != 1 or result.get("process_http_status") != _ACCEPTED_PROCESS:
            missing.append("process_acceptance_unverified")
        outcome = _progress_summary(result)
        if outcome is None:
            missing.append("terminal_task_evidence_missing")
        elif expect == "success":
            if outcome[0] != "completed" or outcome[1] not in _POSITIVE_VALIDATION:
                contradictory.append("expected_success_not_observed")
        elif outcome[0] != "failed" and outcome[1] != "error":
            contradictory.append("expected_failure_not_observed")
        if not (folder / "after_processing.png").is_file() or not (folder / "05_processing_progress.png").is_file():
            missing.append("processing_ui_capture_missing")
        if expect == "success" and not _downloads_verified(result, folder):
            missing.append("ui_download_not_verified")
        if not visible_phrase:
            missing.append("visible_phrase_not_specified")
        elif not isinstance(result.get("visible_text"), str):
            missing.append("visible_text_missing")
        elif visible_phrase.casefold() not in result["visible_text"].casefold():
            contradictory.append("expected_ui_text_not_visible")

    status = "failed" if contradictory else "inconclusive" if missing else "passed"
    return {
        "schema_version": 1,
        "case": result.get("case"),
        "expect": expect,
        "status": status,
        "unverified": missing,
        "contradictions": contradictory,
        "scope": "browser_upload_configuration" if expect == "upload" else "browser_journey",
        "scientific_verdict": "not_assessed",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case_folder", type=Path)
    parser.add_argument("--expect", choices=("upload", "success", "failure"), required=True)
    parser.add_argument("--visible-phrase", help="Exact expected case-insensitive UI text for submitted journeys")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = assess(
        json.loads((args.case_folder / "result.json").read_text(encoding="utf-8")),
        args.case_folder,
        expect=args.expect,
        visible_phrase=args.visible_phrase,
    )
    rendered = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return {"passed": 0, "failed": 1, "inconclusive": 2}[report["status"]]


if __name__ == "__main__":
    raise SystemExit(main())
