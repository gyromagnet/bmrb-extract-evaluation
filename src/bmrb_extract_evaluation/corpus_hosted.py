"""Opt-in remote BMRB Extract corpus runner; one fresh session per case.

Supply instance-specific tokens through the environment. Never put tokens in CLI args.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import re
import time
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

import httpx

from bmrb_extract_evaluation.corpus_conversion import BASE_SHIFTS, Case, cases, fixture_path
from bmrb_extract_evaluation.corpus_download import retain_archive

if TYPE_CHECKING:
    from bmrb_extract_evaluation.corpus_progress import StageCallback
    from bmrb_extract_evaluation.corpus_submission import Submission

SITES = {
    "pdbj": "https://bmrb-extract.pdbj.org",
    "bmrb": "https://dev.extract.bmrb.io",  # Historical development alias.
    "bmrb_development": "https://dev.extract.bmrb.io",
    "bmrb_production": "https://extract.bmrb.io",
}
SITE = SITES["pdbj"]  # Compatibility with corpus_compare_run.


def api(client: httpx.Client, method: str, endpoint: str, **kwargs: object) -> dict:
    """Call the application's documented API."""
    response = client.request(method, "/api/" + endpoint, **cast("dict[str, Any]", kwargs))
    response.raise_for_status()
    data = response.json()
    if not isinstance(data, dict):
        msg = "Unexpected server response"
        raise ValueError(msg)
    return data


def inputs(case: Case) -> tuple[str, list[tuple[Path, str]]]:
    """Use only upload combinations permitted by the frontend."""
    source = fixture_path(case.path)
    if case.pathway == "bmrbdep":
        return "bmrbdep", [(source, case.file_type)]
    coords = (fixture_path("coordinates/mmcif/multimodel_altloc.cif"), "co-cif")
    if case.pathway == "onedep_combined":
        return "onedep", [coords, (source, case.file_type)]
    if case.category == "restraints":
        return "onedep", [coords, (BASE_SHIFTS, "nm-shi"), (source, case.file_type)]
    return "unsupported", []


def input_bundle(case: Case) -> dict:
    """Describe exactly the uploaded files, including supporting inputs."""
    target, files = inputs(case)
    return {
        "target_depsys": target,
        "files": [
            {
                "name": path.name,
                "file_type": code,
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "size": path.stat().st_size,
                "role": "primary" if path == fixture_path(case.path) else "support",
            }
            for path, code in files
        ],
    }


def download_artifacts(client: httpx.Client, token: str, folder: Path, *, approve_reviewed: bool = False) -> dict:  # ruff: ignore[too-many-return-statements]
    """Download approved results, optionally acknowledging explicitly reviewed issues.

    Official download locks the remote session against further uploads.
    """
    if folder.exists():
        return {"status": "unavailable", "reason": "EvidenceAlreadyExists"}
    try:
        session = api(client, "GET", "session", params={"token": token})
        if session.get("expired") or not session.get("consented"):
            return {"status": "unavailable", "reason": "ExpiredOrUnconsented"}
        if session.get("status") != "completed":
            return {"status": "unavailable", "reason": "ConversionNotCompleted"}
        if not session.get("approved"):
            if not approve_reviewed:
                return {"status": "unavailable", "reason": "ApprovalRequired"}
            approved = api(client, "POST", "approve", json={"token": token, "approved": True})
            if approved.get("approved") is not True:
                return {"status": "unavailable", "reason": "ApprovalRejected"}
            session = api(client, "GET", "session", params={"token": token})
            if session.get("expired") or session.get("status") != "completed" or session.get("approved") is not True:
                return {"status": "unavailable", "reason": "ApprovalNotConfirmed"}
        response = client.get("/api/download", params={"token": token}, timeout=120)
        response.raise_for_status()
        return retain_archive(response.content, folder)
    except httpx.HTTPStatusError as exc:
        return {"status": "unavailable", "reason": download_error(exc.response)}
    except (httpx.HTTPError, zipfile.BadZipFile, OSError, RuntimeError, ValueError) as exc:
        return {"status": "unavailable", "reason": type(exc).__name__}


def download_error(response: httpx.Response) -> str:
    """Classify known rejections without retaining untrusted credential-bearing text."""
    reasons = {
        "results not approved for download": "ApprovalRequired",
        "conversion did not complete successfully; results are not available for download": "ConversionNotCompleted",
    }
    if response.status_code == 409:
        try:
            body = response.json()
            if isinstance(body, dict) and isinstance(body.get("error"), str):
                return reasons.get(body["error"], "HTTP 409")
        except ValueError:
            pass
    return f"HTTP {response.status_code}"


def summarize_progress(tasks: list[dict]) -> dict:
    """Separate conversion execution from scientific report validity."""
    states = [str(task.get("status") or "").lower() for task in tasks]
    execution = (
        "failed"
        if any(state in {"failed", "error", "aborted", "cancelled"} for state in states)
        else "completed"
        if states and all(state in {"completed", "success"} for state in states)
        else "unknown"
    )
    conversion = next((task for task in tasks if task.get("task") == "convert_nmr_data"), None)
    conversion_status = str(conversion.get("status") or "unknown").lower() if conversion else "unknown"
    report_status = str(conversion.get("report_status") or "").lower() if conversion else ""
    validation = (
        "error"
        if report_status == "error"
        else "warning"
        if report_status in {"warning", "warn"}
        else "ok"
        if report_status == "ok"
        else "unknown"
    )
    summary = html.unescape(re.sub(r"<[^>]*>", " ", str(conversion.get("report_summary") or ""))) if conversion else ""
    counts = {}
    for kind in ("error", "warning"):
        match = re.search(r"Found total\s+(\d+)\s+" + kind + r"s?\b", summary, re.IGNORECASE)
        counts[kind] = int(match.group(1)) if match else None
    return {
        "execution_status": execution,
        "conversion_status": conversion_status,
        "validation_status": validation,
        "validation_errors": counts["error"],
        "validation_warnings": counts["warning"],
    }


def tasks_terminal(tasks: list[dict]) -> bool:
    """Detect a terminal task set even when the server omits done=true."""
    statuses = [str(task.get("status") or "").lower() for task in tasks]
    terminal = {"completed", "success", "failed", "error", "aborted", "cancelled"}
    return bool(statuses) and all(state in terminal for state in statuses)


def _error_label(exc: httpx.HTTPError) -> str:
    """Return a useful HTTP diagnostic without leaking token-bearing URLs."""
    if isinstance(exc, httpx.HTTPStatusError):
        return f"HTTP {exc.response.status_code}"
    return type(exc).__name__


def terminal_result(
    client: httpx.Client,
    token: str,
    tasks: list[dict],
    conversion_id: object,
    *,
    done: bool,
    artifact_dir: Path | None = None,
    timing: dict | None = None,
    on_stage: StageCallback | None = None,
) -> dict:
    """Preserve task evidence, metadata and per-stage retrieval outcomes."""

    def report(stage: str, state: str, detail: str = "") -> None:
        if on_stage is not None:
            on_stage(stage, state, detail)

    outcome = summarize_progress(tasks)
    failed = outcome["execution_status"] == "failed"
    extra: dict = {}
    stage_timings: dict = {}
    for endpoint in ("output_statistics", "nmr_preview", "output_files"):
        stage = f"results.{endpoint}"
        report(stage, "started")
        started = time.monotonic()
        try:
            extra[endpoint] = api(client, "GET", endpoint, params={"token": token})
        except (httpx.HTTPError, ValueError) as exc:
            extra[endpoint] = None
            label = _error_label(exc) if isinstance(exc, httpx.HTTPError) else type(exc).__name__
            report(stage, "warning", label)
        else:
            report(stage, "completed")
        finally:
            stage_timings[endpoint] = round(time.monotonic() - started, 3)
    started = time.monotonic()
    artifacts = None
    if artifact_dir is not None:
        report("results.download", "started")
        artifacts = download_artifacts(client, token, artifact_dir)
        if artifacts["status"] == "downloaded":
            report("results.download", "completed", f"{len(artifacts['files'])} files retained")
        else:
            report("results.download", "warning", str(artifacts.get("reason") or "unavailable"))
    stage_timings["artifact_download"] = round(time.monotonic() - started, 3) if artifact_dir is not None else None
    return {
        "status": "rejected"
        if failed
        else "accepted"
        if outcome["execution_status"] == "completed"
        else "inconclusive",
        "artifacts": artifacts,
        "timing": {**(timing or {}), "retrieval_seconds": stage_timings},
        **outcome,
        **extra,
        "diagnostics": tasks,
        "conversion_id": conversion_id,
        "server_done": done,
    }


def _timing_record() -> dict:
    return {"setup_seconds": {}, "polling_seconds": 0.0, "poll_count": 0, "task_transitions": []}


@dataclass
class _HostedSubmission:
    """Own one consented remote session's protocol and stage transitions."""

    client: httpx.Client
    token: str
    target: str
    files: list[tuple[Path, str]]
    timeout: int
    artifact_dir: Path | None
    on_stage: StageCallback | None
    timing: dict = field(default_factory=_timing_record)
    last_tasks: list[dict] = field(default_factory=list)

    def report(self, stage: str, state: str, detail: str = "") -> None:
        if self.on_stage is not None:
            self.on_stage(stage, state, detail)

    def request(self, stage: str, method: str, endpoint: str, *, detail: str = "", **kwargs: object) -> dict:
        self.report(stage, "started", detail)
        try:
            response = api(self.client, method, endpoint, **kwargs)
        except (httpx.HTTPError, ValueError, KeyError) as exc:
            label = _error_label(exc) if isinstance(exc, httpx.HTTPError) else type(exc).__name__
            self.report(stage, "failed", label)
            raise
        self.report(stage, "completed")
        return response

    def prepare_session(self) -> dict | None:
        started = time.monotonic()
        session = self.request("session.check", "GET", "session", params={"token": self.token})
        self.timing["setup_seconds"]["session_check"] = round(time.monotonic() - started, 3)
        if session.get("expired") or not session.get("consented"):
            self.report("session.validate", "failed", "Expired or unconsented session")
            return {"status": "error", "error": "Expired or unconsented session"}
        if session.get("conversion_id") is not None:
            self.report("session.validate", "failed", "Session already processed")
            return {"status": "error", "error": "Use a fresh unprocessed session per fixture"}
        self.report("session.validate", "completed", "Fresh consented session")
        started = time.monotonic()
        self.request(
            "session.configure",
            "PATCH",
            "session",
            detail=self.target,
            json={"token": self.token, "target_depsys": self.target, "related_bmrb_id": None},
        )
        self.timing["setup_seconds"]["configuration"] = round(time.monotonic() - started, 3)
        return None

    def upload_files(self) -> None:
        for index, (path, code) in enumerate(self.files, 1):
            stage = f"upload.{index}"
            self.report(stage, "started", f"{path.name} ({code})")
            started = time.monotonic()
            try:
                with path.open("rb") as data:
                    api(
                        self.client,
                        "POST",
                        "upload",
                        data={"token": self.token, "file_type": code},
                        files={"file": (path.name, data, "text/plain")},
                    )
            except (httpx.HTTPError, OSError, ValueError) as exc:
                label = _error_label(exc) if isinstance(exc, httpx.HTTPError) else type(exc).__name__
                self.report(stage, "failed", label)
                raise
            self.report(stage, "completed", path.name)
            self.timing["setup_seconds"].setdefault("uploads", []).append({
                "name": path.name,
                "seconds": round(time.monotonic() - started, 3),
            })

    def start_conversion(self) -> object:
        started = time.monotonic()
        created = self.request("submission.process", "POST", "process", json={"token": self.token})
        self.timing["setup_seconds"]["process_submit"] = round(time.monotonic() - started, 3)
        conversion_id = created.get("conversion_id")
        self.report("conversion", "started", f"conversion_id={conversion_id}")
        self.report("conversion.poll", "started", "Following server tasks")
        return conversion_id

    def report_tasks(self, tasks: list[dict], elapsed: int) -> None:
        self.timing["task_transitions"].append({
            "elapsed_seconds": elapsed,
            "states": [
                {"task": item.get("task"), "status": item.get("status"), "report_status": item.get("report_status")}
                for item in tasks
            ],
        })
        for item in tasks:
            name = str(item.get("task") or "unknown")
            state = str(item.get("status") or "unknown").lower()
            validation = str(item.get("report_status") or "").lower()
            detail = f"server={state}" + (f", validation={validation}" if validation else "")
            summary = re.sub(r"<[^>]+>", " ", str(item.get("report_summary") or ""))
            summary = " ".join(html.unescape(summary).split()).replace(self.token, "***")
            if summary:
                detail += f"; {summary[:160]}"
            if state in {"failed", "error", "aborted", "cancelled"}:
                stage_state = "failed"
            elif state in {"completed", "success"}:
                stage_state = "warning" if validation in {"warning", "error"} else "completed"
            else:
                stage_state = "running"
            self.report(f"task.{name}", stage_state, detail)

    def poll_failure(self, conversion_id: object, reason: str, started: float) -> dict:
        self.timing["conversion_observed_seconds"] = round(time.monotonic() - started, 3)
        self.report("conversion.poll", "failed", reason)
        return {
            "status": "error",
            "error": reason,
            "conversion_id": conversion_id,
            "diagnostics": self.last_tasks,
            "timing": self.timing,
            **summarize_progress(self.last_tasks),
        }

    def finish(self, tasks: list[dict], conversion_id: object, *, done: bool, started: float) -> dict:
        outcome = summarize_progress(tasks)
        self.timing["conversion_observed_seconds"] = round(time.monotonic() - started, 3)
        self.report("conversion.poll", "completed", f"{self.timing['poll_count']} checks")
        execution = outcome["execution_status"]
        self.report(
            "conversion",
            "failed" if execution == "failed" else "completed" if execution == "completed" else "warning",
            execution,
        )
        validation = outcome["validation_status"]
        detail = f"{validation}; errors={outcome['validation_errors']}, warnings={outcome['validation_warnings']}"
        self.report(
            "validation",
            "failed" if validation == "error" else "completed" if validation == "ok" else "warning",
            detail,
        )
        return terminal_result(
            self.client,
            self.token,
            tasks,
            conversion_id,
            done=done,
            artifact_dir=self.artifact_dir,
            timing=self.timing,
            on_stage=self.on_stage,
        )

    def poll(self, conversion_id: object) -> dict:
        started = time.monotonic()
        deadline = started + self.timeout
        previous: list[tuple] | None = None
        heartbeat = started
        while time.monotonic() < deadline:
            poll_start = time.monotonic()
            try:
                progress = api(self.client, "GET", "progress", params={"token": self.token})
            except (httpx.HTTPError, ValueError, KeyError) as exc:
                reason = _error_label(exc) if isinstance(exc, httpx.HTTPError) else type(exc).__name__
                return self.poll_failure(conversion_id, reason, started)
            self.timing["polling_seconds"] += round(time.monotonic() - poll_start, 3)
            self.timing["poll_count"] += 1
            tasks = progress.get("tasks", [])
            if not isinstance(tasks, list) or any(not isinstance(t, dict) for t in tasks):
                return self.poll_failure(conversion_id, "Malformed server task list", started)
            self.last_tasks = tasks
            snapshot = [(item.get("task"), item.get("status"), item.get("report_status")) for item in tasks]
            if snapshot != previous:
                self.report_tasks(tasks, int(time.monotonic() - started))
                previous = snapshot
                heartbeat = time.monotonic()
            elif time.monotonic() - heartbeat >= 30:
                self.report(
                    "conversion.poll",
                    "running",
                    f"{int(time.monotonic() - started)}s elapsed; {self.timing['poll_count']} checks",
                )
                heartbeat = time.monotonic()
            if progress.get("done") or tasks_terminal(tasks):
                return self.finish(tasks, conversion_id, done=bool(progress.get("done")), started=started)
            time.sleep(5)
        return self.poll_failure(conversion_id, "Polling timed out", started)

    def execute(self) -> dict:
        if self.target == "unsupported":
            self.report("intake", "failed", "Unsupported hosted upload combination")
            return {"status": "unsupported", "diagnostics": ["No valid isolated hosted upload pathway"]}
        rejected = self.prepare_session()
        if rejected is not None:
            return rejected
        self.upload_files()
        conversion_id = self.start_conversion()
        return self.poll(conversion_id)


def run_case(
    client: httpx.Client,
    token: str,
    case: Case | None,
    timeout: int,
    *,
    artifact_dir: Path | None = None,
    submission: Submission | None = None,
    on_stage: StageCallback | None = None,
) -> dict:
    """Submit an explicit bundle or legacy corpus case with stage-level diagnostics."""
    if submission is None:
        if case is None:
            msg = "Case or submission required"
            raise ValueError(msg)
        target, files = inputs(case)
    else:
        target = submission.target
        files = [(item.path, item.file_type) for item in submission.files]
    return _HostedSubmission(client, token, target, files, timeout, artifact_dir, on_stage).execute()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--probe", action="store_true")
    parser.add_argument("--instance", choices=tuple(SITES), default="pdbj")
    parser.add_argument("--path")
    parser.add_argument("--output", type=Path, default=Path("analysis/three-way-corpus/hosted.json"))
    parser.add_argument("--timeout", type=int, default=900)
    args = parser.parse_args()
    token_var = f"BMRB_EXTRACT_{args.instance.upper()}_TOKEN"
    token = os.getenv(token_var) or os.getenv("BMRB_EXTRACT_TOKEN")
    if not token:
        parser.error(f"Set {token_var} privately (or legacy BMRB_EXTRACT_TOKEN)")
    if args.timeout <= 0:
        parser.error("--timeout must be positive")
    with httpx.Client(base_url=SITES[args.instance], timeout=45, follow_redirects=False) as client:
        if args.probe:
            try:
                session = api(client, "GET", "session", params={"token": token})
            except httpx.HTTPError as exc:
                parser.error(f"{args.instance}: {_error_label(exc)} at {SITES[args.instance]}")
            print(
                json.dumps(
                    {
                        "valid": not bool(session.get("expired")),
                        "consented": bool(session.get("consented")),
                        "used": session.get("conversion_id") is not None,
                    },
                    indent=2,
                )
            )
            return
        matching = [case for case in cases() if case.path == args.path]
        if len(matching) != 1:
            parser.error("Provide an exact --path from just corpus-list")
        case = matching[0]
        try:
            result = run_case(client, token, case, args.timeout)
        except (httpx.HTTPError, ValueError, KeyError) as exc:
            result = {
                "status": "error",
                "error": _error_label(exc) if isinstance(exc, httpx.HTTPError) else type(exc).__name__,
            }
        record = {
            "path": case.path,
            "instance": args.instance,
            "sha256": hashlib.sha256(fixture_path(case.path).read_bytes()).hexdigest(),
            **result,
        }
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps({"cases": [record]}, indent=2) + "\n", encoding="utf-8")
        print(f"[hosted] result: {result['status']} | saved {args.output}", flush=True)


if __name__ == "__main__":
    main()
