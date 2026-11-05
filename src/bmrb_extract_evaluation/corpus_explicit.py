"""Execute typed CLI submissions against selected hosted and local environments.

The web API adapter and extracted local converters own conversion. This
orchestrator owns intake, progress, evidence and failure isolation only.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
import uuid
from contextlib import redirect_stdout
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import TYPE_CHECKING

import httpx
from bmrb_extract import (
    ModelConversionResult,
    NmrConfig,
    NmrConversionResult,
    NmrInput,
    Workspace,
    convert_model_to_mmcif,
    convert_nmr_data,
    require_docker_runtime,
)

from bmrb_extract_evaluation import corpus_evidence_shared as evidence
from bmrb_extract_evaluation import corpus_profiles
from bmrb_extract_evaluation.corpus_compare_run import HOSTS, retain_private_session
from bmrb_extract_evaluation.corpus_hosted import api, run_case
from bmrb_extract_evaluation.corpus_progress import StageCallback, StageReporter, follow_local_log
from bmrb_extract_evaluation.protocol_parity import httpx_hooks

if TYPE_CHECKING:
    from pathlib import Path

    from bmrb_extract_evaluation.corpus_submission import InputFile, Submission


@dataclass
class _LocalExecution:
    """Track the active local stage while delegating conversion to the core."""

    submission: Submission
    profile: str
    folder: Path
    report: StageCallback
    stage: str = "environment.images"
    workspace: Workspace | None = field(default=None, init=False)

    def event(self, stage: str, state: str, detail: str = "") -> None:
        self.stage = stage
        self.report(stage, state, detail)

    def prepare(self) -> tuple[str, str, list[NmrInput], InputFile | None]:
        self.event("environment.images", "started", self.profile)
        maxit, nmr = corpus_profiles.resolve_images(self.profile)
        has_nmr = any(item.purpose != "coordinates" for item in self.submission.files)
        needs_maxit = not has_nmr or any(item.file_type == "co-pdb" for item in self.submission.files)
        images = ((maxit,) if needs_maxit else ()) + ((nmr,) if has_nmr else ())
        require_docker_runtime(images)
        self.event("environment.images", "completed", f"MAXIT={maxit}, utils-nmr={nmr}")
        self.event("intake.prepare", "started", f"{len(self.submission.files)} explicit files")
        self.workspace = Workspace.create(self.folder)
        model = next((item for item in self.submission.files if item.purpose == "coordinates"), None)
        inputs = [
            NmrInput.from_path(item.path, item.file_type)
            for item in self.submission.files
            if item.purpose != "coordinates"
        ]
        self.event(
            "intake.prepare",
            "completed",
            f"{len(inputs)} NMR files; model={'yes' if model else 'no'}",
        )
        return maxit, nmr, inputs, model

    def convert_model(self, model: InputFile, image: str) -> ModelConversionResult:
        self.event("conversion.model", "started", model.path.name)
        if self.workspace is None:
            msg = "Local workspace has not been initialized"
            raise RuntimeError(msg)
        with redirect_stdout(sys.stderr):
            result = convert_model_to_mmcif(
                model.path,
                model.file_type,
                workspace=self.workspace,
                entry_id="C_8000001",
                maxit_image=image,
            )
        self.event(
            "conversion.model",
            "completed" if result.success else "failed",
            "mmCIF written" if result.success else str(result.error or "MAXIT failed")[:240],
        )
        return result

    def convert_nmr(self, inputs: list[NmrInput], image: str, model_path: Path | None) -> dict:
        if self.workspace is None:
            msg = "Local workspace has not been initialized"
            raise RuntimeError(msg)
        self.event("conversion.nmr", "started", f"target={self.submission.target}")
        workspace = self.workspace

        def convert() -> NmrConversionResult:
            with redirect_stdout(sys.stderr):
                return convert_nmr_data(
                    inputs,
                    target=self.submission.target,
                    workspace=workspace,
                    entry_id="C_8000001",
                    config=NmrConfig(
                        secret_key="corpus-test-" + "x" * 32,
                        utils_nmr_image=image,
                    ),
                    model_cif=model_path,
                )

        converted = follow_local_log(
            convert,
            workspace.log_dir / "C_8000001_nmr-data.stdout.log",
            self.report,
        )
        self.event(
            "conversion.nmr",
            "completed" if converted.success else "failed",
            "Output generated" if converted.success else str(converted.error or "Conversion unsuccessful")[:240],
        )
        analysis = converted.analysis
        validation = str(analysis.status).lower() if analysis else "unknown"
        self.event(
            "validation",
            "failed" if validation == "error" else "completed" if validation == "ok" else "warning",
            f"{validation}; errors={analysis.error_total if analysis else '?'}, "
            f"warnings={analysis.warning_total if analysis else '?'}",
        )
        return {
            "collection_status": "observed",
            "execution_status": "completed" if converted.success else "failed",
            "validation_status": validation,
            "validation_errors": analysis.error_total if analysis else None,
            "validation_warnings": analysis.warning_total if analysis else None,
            "diagnostics": {
                "error": converted.error,
                "analysis_error": analysis.error if analysis else None,
            },
        }

    def artifacts(self) -> dict:
        self.event("results.local", "started")
        files = evidence.artifact_index(self.folder, self.folder.parent.parent)
        self.event("results.local", "completed", f"{len(files)} files retained")
        return {"status": "retained", "files": files}

    def execute(self) -> dict:
        maxit, nmr, inputs, model = self.prepare()
        if not inputs and model is None:
            self.event("conversion", "failed", "No usable inputs")
            return {"collection_status": "unsupported", "reason": "No usable inputs"}
        if not inputs or (model is not None and model.file_type == "co-pdb"):
            if model is None:
                msg = "Missing coordinate model"
                raise RuntimeError(msg)
            converted = self.convert_model(model, maxit)
            if not converted.success:
                return {
                    "collection_status": "observed",
                    "execution_status": "failed",
                    "validation_status": "unknown",
                    "diagnostics": {"error": converted.error},
                    "artifacts": self.artifacts(),
                }
            model_path = converted.output_path
        else:
            model_path = model.path if model else None
        if inputs:
            result = self.convert_nmr(inputs, nmr, model_path)
        else:
            result = {
                "collection_status": "observed",
                "execution_status": "completed",
                "validation_status": "unknown",
                "diagnostics": {"error": None},
            }
        result["artifacts"] = self.artifacts()
        return result


def local_run(submission: Submission, profile: str, folder: Path, *, on_stage: StageCallback | None = None) -> dict:
    """Run the selected local profile; failures retain the last known stage."""
    report = on_stage or (lambda _stage, _state, _detail="": None)
    runner = _LocalExecution(submission, profile, folder, report)
    try:
        observation = runner.execute()
    except (OSError, ValueError, RuntimeError, httpx.HTTPError) as exc:
        detail = f"{type(exc).__name__}: {exc}"
        runner.event(runner.stage, "failed", detail[:240])
        observation = {
            "collection_status": "error",
            "execution_status": "unknown",
            "validation_status": "unknown",
            "reason": detail,
            "failed_stage": runner.stage,
        }
    return {"input_bundle": submission.record(), **observation}


@dataclass
class _HostedExecution:
    """Own token checkpointing and error context for one hosted target."""

    submission: Submission
    runner: str
    folder: Path
    timeout: int
    report: StageCallback
    capture_http: bool = False
    stage: str = "session.create"
    failed_stage: str | None = None

    def event(self, stage: str, state: str, detail: str = "") -> None:
        self.stage = stage
        if state == "failed":
            self.failed_stage = stage
        self.report(stage, state, detail)

    def create_session(self, client: httpx.Client) -> str:
        self.event("session.create", "started", self.runner)
        created = api(client, "POST", "new_consent", json={})
        token = created.get("token")
        if not isinstance(token, str) or not token:
            msg = "Missing session token"
            raise ValueError(msg)
        self.event("session.checkpoint", "started", "Saving private recovery token")
        retain_private_session(self.folder, self.runner, "explicit", token)
        self.event("session.checkpoint", "completed", "Recovery token secured")
        self.event("session.create", "completed", "Consented session created")
        return token

    def execute(self) -> dict:
        hooks = httpx_hooks(self.folder / "protocol" / f"{self.runner}.jsonl") if self.capture_http else None
        with httpx.Client(
            base_url=HOSTS[self.runner], timeout=45.0, follow_redirects=False, event_hooks=hooks
        ) as client:
            token = self.create_session(client)
            self.stage = "submission.workflow"
            with redirect_stdout(sys.stderr):
                result = run_case(
                    client,
                    token,
                    None,
                    self.timeout,
                    artifact_dir=self.folder / "artifacts" / self.runner,
                    submission=self.submission,
                    on_stage=self.event,
                )
            return {
                "collection_status": "observed",
                "input_bundle": self.submission.record(),
                **({"failed_stage": self.failed_stage} if self.failed_stage else {}),
                **result,
            }


def hosted_run(
    submission: Submission,
    runner: str,
    folder: Path,
    timeout: int,
    *,
    on_stage: StageCallback | None = None,
    capture_http: bool = False,
) -> dict:
    """Create a private hosted session and retain stage-specific failure context."""
    report = on_stage or (lambda _stage, _state, _detail="": None)
    executor = _HostedExecution(submission, runner, folder, timeout, report, capture_http)
    try:
        outcome = executor.execute()
    except (httpx.HTTPError, OSError, ValueError, KeyError) as exc:
        detail = f"HTTP {exc.response.status_code}" if isinstance(exc, httpx.HTTPStatusError) else type(exc).__name__
        executor.event(executor.failed_stage or executor.stage, "failed", detail)
        return {
            "collection_status": "error",
            "status": "error",
            "reason": detail,
            "failed_stage": executor.failed_stage or executor.stage,
            "input_bundle": submission.record(),
        }
    else:
        return outcome


def _outcome(observations: dict[str, dict], selected: set[str]) -> str:
    inconclusive = False
    for name in selected:
        row = observations[name]
        if (
            row.get("collection_status") in {"error", "unsupported"}
            or row.get("status") in {"error", "rejected", "unsupported"}
            or row.get("execution_status") == "failed"
            or str(row.get("validation_status") or "").lower() == "error"
        ):
            return "failed"
        if row.get("collection_status") != "observed" or (
            row.get("execution_status") != "completed" and row.get("status") != "accepted"
        ):
            inconclusive = True
    return "inconclusive" if inconclusive else "completed"


def _selected_instances(
    *,
    remote: bool,
    skip_local: bool,
    instances: tuple[str, ...] | None,
) -> set[str]:
    if remote and os.environ.get("BMRB_EXTRACT_ALLOW_REMOTE") != "1":
        msg = "Set BMRB_EXTRACT_ALLOW_REMOTE=1 to authorize hosted submissions"
        raise ValueError(msg)
    selected = set(instances) if instances is not None else {"pdbj_hosted", "bmrb_hosted", "pdbj_local", "bmrb_local"}
    if not selected:
        msg = "Select at least one execution instance"
        raise ValueError(msg)
    if selected - set(evidence.INSTANCES):
        msg = "Unknown execution instance"
        raise ValueError(msg)
    if not remote and selected & set(evidence.HOST_RUNNERS) and instances is not None:
        msg = "Hosted --instances require --remote"
        raise ValueError(msg)
    if skip_local and selected & set(evidence.LOCAL_PROFILES) and instances is not None:
        msg = "--skip-local conflicts with selected local instances"
        raise ValueError(msg)
    if not remote and skip_local:
        msg = "No environments selected: --skip-local requires --remote"
        raise ValueError(msg)
    return selected


def _input_manifest(submission: Submission, reporter: StageReporter) -> tuple[dict, str]:
    reporter.emit("submission", "intake", "started", f"{len(submission.files)} explicit files")
    bundle = submission.record()
    digest = hashlib.sha256(json.dumps(bundle, sort_keys=True).encode()).hexdigest()
    for index, item in enumerate(bundle["files"], 1):
        reporter.emit(
            "submission",
            f"intake.file.{index}",
            "completed",
            f"{item['purpose']} {item['name']} ({item['file_type']}, {item['size']} bytes)",
        )
    reporter.emit(
        "submission", "intake", "completed", f"{submission.target}; {len(bundle['files'])} files; SHA-256={digest[:16]}"
    )
    return bundle, digest


def _inspect_targets(selected: set[str], *, remote: bool, skip_local: bool, reporter: StageReporter) -> dict:
    active = {
        name
        for name in selected
        if not ((name in evidence.HOST_RUNNERS and not remote) or (name in evidence.LOCAL_PROFILES and skip_local))
    }
    reporter.emit("submission", "environment.inspect", "started")
    snapshots = evidence.version_snapshot(active)
    reporter.emit("submission", "environment.inspect", "completed", "Target version and image inventories recorded")
    return snapshots


def _one_observation(
    instance: str,
    submission: Submission,
    folder: Path,
    timeout: int,
    *,
    remote: bool,
    skip_local: bool,
    selected: set[str],
    reporter: StageReporter,
    capture_http: bool,
) -> dict:
    report = reporter.for_instance(instance)
    if instance not in selected:
        report("submission", "skipped", "Not selected")
        return {"collection_status": "not_run", "reason": "Not selected"}
    if instance in evidence.LOCAL_PROFILES:
        if skip_local:
            report("submission", "skipped", "Local execution disabled")
            return {"collection_status": "not_run", "reason": "Local runs disabled"}
        return local_run(
            submission,
            evidence.LOCAL_PROFILES[instance],
            folder / "local-profiles" / instance,
            on_stage=report,
        )
    if not remote:
        report("submission", "skipped", "Remote execution not authorized")
        return {"collection_status": "not_run", "reason": "Requires --remote"}
    return hosted_run(
        submission,
        evidence.HOST_RUNNERS[instance],
        folder,
        timeout,
        on_stage=report,
        capture_http=capture_http,
    )


def _observations(
    submission: Submission,
    folder: Path,
    timeout: int,
    selected: set[str],
    snapshots: dict,
    reporter: StageReporter,
    *,
    remote: bool,
    skip_local: bool,
    capture_http: bool,
) -> dict[str, dict]:
    rows = {}
    for instance in evidence.INSTANCES:
        row = _one_observation(
            instance,
            submission,
            folder,
            timeout,
            remote=remote,
            skip_local=skip_local,
            selected=selected,
            reporter=reporter,
            capture_http=capture_http,
        )
        row["environment"] = snapshots[instance]
        row["stage_events"] = reporter.events_for(instance)
        rows[instance] = row
    return rows


def _save_evidence(
    out: Path,
    folder: Path,
    attempt_id: str,
    digest: str,
    bundle: dict,
    observations: dict[str, dict],
    status: str,
    reporter: StageReporter,
) -> None:
    reporter.emit("submission", "evidence", "started", "Appending evidence ledgers")
    common = {
        "schema_version": 2,
        "attempt_id": attempt_id,
        "recorded_at": datetime.now(UTC).isoformat(),
        "path": "explicit/" + digest[:16],
        "sha256": digest,
    }
    evidence.append_ledgers(
        out,
        {
            "cases": {**common, "submission": bundle},
            "runs": {
                **common,
                "observations": observations,
                "artifacts_root": str(folder),
                "progress_log": str(reporter.path),
                "overall_status": status,
            },
            "comparisons": {
                **common,
                "pairwise": evidence.compare_observations(observations),
            },
        },
    )
    reporter.emit("submission", "evidence", "completed", str(out))


def _collection_summary(
    attempt_id: str, status: str, bundle: dict, observations: dict[str, dict], out: Path, progress_log: Path
) -> dict:
    instances = {
        name: {
            "collection_status": row["collection_status"],
            "execution_status": row.get("execution_status"),
            "validation_status": row.get("validation_status"),
            "status": row.get("status"),
            "reason": row.get("reason") or row.get("error"),
        }
        for name, row in observations.items()
    }
    return {
        "attempt_id": attempt_id,
        "status": status,
        "submission": bundle,
        "progress_log": str(progress_log),
        "instances": instances,
        "ledgers": {name: str(out / f"{name}.jsonl") for name in ("cases", "runs", "comparisons")},
    }


def collect(
    submission: Submission,
    *,
    out: Path,
    remote: bool,
    skip_local: bool,
    timeout: int,
    instances: tuple[str, ...] | None = None,
    json_events: bool = False,
    capture_http: bool = False,
) -> dict:
    """Run a declared bundle and retain live progress and append-only evidence."""
    selected = _selected_instances(
        remote=remote,
        skip_local=skip_local,
        instances=instances,
    )
    attempt_id = str(uuid.uuid4())
    folder = out / "attempts" / attempt_id
    folder.mkdir(parents=True, exist_ok=False)
    reporter = StageReporter(folder / "status.jsonl", json_events=json_events)
    bundle, digest = _input_manifest(submission, reporter)
    snapshots = _inspect_targets(
        selected,
        remote=remote,
        skip_local=skip_local,
        reporter=reporter,
    )
    observations = _observations(
        submission,
        folder,
        timeout,
        selected,
        snapshots,
        reporter,
        remote=remote,
        skip_local=skip_local,
        capture_http=capture_http,
    )
    actual = {name for name in selected if observations[name].get("collection_status") != "not_run"}
    status = _outcome(observations, actual) if actual else "not_run"
    _save_evidence(out, folder, attempt_id, digest, bundle, observations, status, reporter)
    return _collection_summary(attempt_id, status, bundle, observations, out, reporter.path)
