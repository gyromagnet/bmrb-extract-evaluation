"""CLI for BMRB Extract submissions, stage progress, and reproducible evidence.

Use repeated --file purpose[:upload-code]=path for explicitly typed uploads.
Remote conversion is opt-in; scientific equivalence is never inferred from OK.
The positional corpus-fixture interface remains available for prior workflows.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import subprocess
import uuid
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path

from bmrb_extract_evaluation import corpus_profiles
from bmrb_extract_evaluation.corpus_compare_run import run_hosted
from bmrb_extract_evaluation.corpus_conversion import CORPUS, Case, cases, fixture_path
from bmrb_extract_evaluation.corpus_evidence_shared import (
    HOST_RUNNERS,
    INSTANCES,
    LOCAL_PROFILES,
    append_ledgers,
    artifact_index,
    compare_observations,
    version_snapshot,
)
from bmrb_extract_evaluation.corpus_explicit import collect as collect_explicit
from bmrb_extract_evaluation.corpus_submission import parse_files

ROOT = Path.cwd()
DEFAULT_OUT = ROOT / "analysis" / "corpus-evidence"


def resolve_case(requested: str) -> Case:
    """Resolve old backend paths and the evaluation repository's new layout."""
    value = Path(requested).expanduser()
    parts = value.parts
    if "test_files" in parts:
        parts = parts[parts.index("test_files") + 1 :]
    elif "nmr_formats" in parts:
        parts = parts[parts.index("nmr_formats") + 1 :]
    if parts[:1] == ("scraped",):
        parts = ("real", *parts[1:])
    elif parts[:2] == ("synthetic", "positive"):
        parts = parts[2:]
    elif parts[:2] == ("synthetic", "negative"):
        parts = ("negative", parts[-1])
    path = Path(*parts).as_posix()
    match = [case for case in cases() if case.path == path]
    if len(match) != 1:
        msg = f"Fixture not found in backend corpus: {requested}"
        raise ValueError(msg)
    case = match[0]
    source = fixture_path(case.path)
    if (
        value.is_absolute()
        and value.is_file()
        and hashlib.sha256(value.read_bytes()).digest() != hashlib.sha256(source.read_bytes()).digest()
    ):
        msg = "Requested file differs from backend fixture; refusing mismatched input"
        raise ValueError(msg)
    return case


def fixture_metadata(case: Case) -> dict:
    """Read provenance and expectations from the relevant evaluation manifest."""
    if case.path.startswith("real/"):
        manifest = CORPUS / "scraped/manifest.tsv"
        relative = case.path.removeprefix("real/")
    elif case.path.startswith("negative/"):
        manifest = CORPUS / "synthetic/negative/manifest.tsv"
        relative = fixture_path(case.path).relative_to(manifest.parent).as_posix()
    else:
        manifest = CORPUS / "synthetic/positive/manifest.tsv"
        relative = case.path
    with manifest.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            if row["path"] == relative:
                return {"manifest": str(manifest), **row}
    message = f"Case {case.path} missing from evaluation manifest {manifest}"
    raise ValueError(message)


def local_observation(case: Case, profile: str, attempt: Path) -> dict:
    """Fresh local execution under a run-scoped directory, never reused cache."""
    support_model = fixture_path("coordinates/mmcif/multimodel_altloc.cif")
    try:
        result_path = corpus_profiles.run(profile, case.path, attempt / "local-profiles", support_model=support_model)
        payload = json.loads(result_path.read_text(encoding="utf-8"))
        observed = next(row for row in payload["cases"] if row["path"] == case.path)
        image_file = result_path.parent / "image-identities.json"
        images = json.loads(image_file.read_text(encoding="utf-8"))
    except (OSError, ValueError, RuntimeError, KeyError, StopIteration, subprocess.SubprocessError) as exc:
        return {
            "collection_status": "error",
            "reason": type(exc).__name__,
            "execution_status": "unknown",
            "validation_status": None,
            "artifacts": {"status": "unavailable"},
        }
    else:
        return {
            "collection_status": "observed",
            "executed_image_identities": images,
            "execution_status": "completed"
            if observed.get("success") is True
            else "failed"
            if observed.get("success") is False
            else "unknown",
            "validation_status": observed.get("status"),
            "validation_errors": observed.get("errors"),
            "validation_warnings": observed.get("warnings"),
            "source_parsed": observed.get("parsed"),
            "detected_format": observed.get("detected_file_type"),
            "content_subtype": observed.get("content_subtype"),
            "input_bundle": observed.get("input_bundle"),
            "diagnostics": {"analysis_error": observed.get("analysis_error"), "error": observed.get("error")},
            "timing": observed.get("timing"),
            "raw_observation": observed,
            "artifacts": {"status": "retained", "files": artifact_index(result_path.parent, attempt)},
        }


def hosted_observation(case: Case, runner: str, attempt: Path, timeout: int) -> dict:
    """Fresh hosted conversion; the existing adapter retains private tokens."""
    try:
        run_hosted(attempt, limit=None, delay=0, timeout=timeout, runner=runner, refresh_path=case.path)
        payload = json.loads((attempt / f"{runner}.json").read_text(encoding="utf-8"))
        observed = next(row for row in payload["cases"] if row["path"] == case.path)
    except (OSError, ValueError, RuntimeError, KeyError, StopIteration, subprocess.SubprocessError) as exc:
        return {
            "collection_status": "error",
            "reason": type(exc).__name__,
            "execution_status": "unknown",
            "validation_status": None,
            "artifacts": {"status": "unavailable"},
        }
    else:
        return {"collection_status": "observed", **observed}


def collect(
    path: str, *, out: Path = DEFAULT_OUT, remote: bool = False, skip_local: bool = False, timeout: int = 900
) -> dict:
    """One fixture, one new attempt, three append-only ledger entries."""
    if remote and os.environ.get("BMRB_EXTRACT_ALLOW_REMOTE") != "1":
        msg = "Set BMRB_EXTRACT_ALLOW_REMOTE=1 to authorize hosted submissions"
        raise ValueError(msg)
    case = resolve_case(path)
    source = fixture_path(case.path)
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    started = datetime.now(UTC).isoformat()
    attempt_id = str(uuid.uuid4())
    attempt = out / "attempts" / attempt_id
    attempt.mkdir(parents=True, exist_ok=False)

    snapshots = version_snapshot()
    observations: dict[str, dict] = {}
    for instance in ("pdbj_hosted", "bmrb_hosted", "pdbj_local", "bmrb_local"):
        if instance in LOCAL_PROFILES:
            observations[instance] = (
                {"collection_status": "not_run", "reason": "Local runs disabled"}
                if skip_local
                else local_observation(case, LOCAL_PROFILES[instance], attempt)
            )
        else:
            observations[instance] = (
                hosted_observation(case, HOST_RUNNERS[instance], attempt, timeout)
                if remote
                else {
                    "collection_status": "not_run",
                    "reason": "Hosted submissions require --remote and explicit authorization",
                }
            )
        observations[instance]["environment"] = snapshots[instance]

    common = {
        "schema_version": 1,
        "attempt_id": attempt_id,
        "recorded_at": started,
        "path": case.path,
        "sha256": digest,
    }
    records = {
        "cases": {
            **common,
            "requested_path": path,
            "fixture": asdict(case),
            "size": source.stat().st_size,
            "manifest": fixture_metadata(case),
        },
        "runs": {
            **common,
            "observations": observations,
            "artifacts_root": str(attempt),
            "completed_at": datetime.now(UTC).isoformat(),
        },
        "comparisons": {**common, "pairwise": compare_observations(observations)},
    }
    append_ledgers(out, records)
    return {
        "attempt_id": attempt_id,
        "path": case.path,
        "ledgers": {name: str(out / f"{name}.jsonl") for name in records},
    }


def _parse_cli() -> tuple[argparse.ArgumentParser, argparse.Namespace]:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python -m bmrb_extract_evaluation.corpus_evidence --file nef=example.nef --target bmrbdep\n"
            "  python -m bmrb_extract_evaluation.corpus_evidence --file chemical_shifts=shifts.str "
            "--file coordinates=model.cif --file peaks=peaks.tab --target onedep\n"
            "  BMRB_EXTRACT_ALLOW_REMOTE=1 python -m bmrb_extract_evaluation.corpus_evidence "
            "--file nef=example.nef --target bmrbdep --remote "
            "--instances pdbj_hosted\n"
        ),
    )
    parser.add_argument("path", nargs="?", help="Legacy inventoried corpus fixture")
    parser.add_argument(
        "--file",
        action="append",
        default=[],
        metavar="PURPOSE[:CODE]=PATH",
        help="Repeat for each explicitly typed input; never inserts support files",
    )
    parser.add_argument(
        "--target", choices=("bmrbdep", "onedep", "repl_cs"), help="Destination workflow for explicit submissions"
    )
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="Evidence and attempt output directory")
    parser.add_argument(
        "--remote", action="store_true", help="Submit to hosted PDBj and BMRB services; requires opt-in env var"
    )
    parser.add_argument("--skip-local", action="store_true", help="Do not execute either Docker profile")
    parser.add_argument(
        "--instances", nargs="+", choices=INSTANCES, help="Select individual sites/profiles instead of default four"
    )
    parser.add_argument(
        "--progress-json", action="store_true", help="Stream machine-readable JSONL stage events to stderr"
    )
    parser.add_argument(
        "--dry-run", action="store_true", help="Validate and display the exact input manifest without running"
    )
    parser.add_argument(
        "--capture-http", action="store_true", help="Record redacted hosted HTTP request/response trace"
    )
    parser.add_argument("--timeout", type=int, default=900, help="Maximum hosted polling seconds per site")
    return parser, parser.parse_args()


def _check_cli(args: argparse.Namespace, parser: argparse.ArgumentParser) -> None:
    if args.timeout < 1:
        parser.error("--timeout must be positive")
    if args.file and (args.path or not args.target):
        parser.error("--file requires --target and cannot be combined with a positional path")
    if not args.file and (not args.path or args.target):
        parser.error("Provide a legacy fixture path or --file with --target")
    if not args.file and (args.instances or args.progress_json or args.dry_run):
        parser.error("--instances, --progress-json and --dry-run require --file")
    if args.capture_http and (not args.file or not args.remote or args.dry_run):
        parser.error("--capture-http requires explicit --file inputs and --remote")
    if args.dry_run and args.remote:
        parser.error("--dry-run does not submit; omit --remote")


def _dispatch_cli(args: argparse.Namespace) -> dict:
    if not args.file:
        return collect(
            args.path, out=args.out.resolve(), remote=args.remote, skip_local=args.skip_local, timeout=args.timeout
        )

    submission = parse_files(args.file, args.target)
    if args.dry_run:
        return {"status": "validated", "submission": submission.record()}
    return collect_explicit(
        submission,
        out=args.out.resolve(),
        remote=args.remote,
        skip_local=args.skip_local,
        timeout=args.timeout,
        instances=tuple(args.instances) if args.instances is not None else None,
        json_events=args.progress_json,
        capture_http=args.capture_http,
    )


def main() -> None:
    parser, args = _parse_cli()
    _check_cli(args, parser)
    try:
        result = _dispatch_cli(args)
    except (ValueError, FileNotFoundError) as exc:
        msg = f"Invalid submission: {exc}"
        raise SystemExit(msg) from exc
    print(json.dumps(result, indent=2))
    if result.get("status") in {"failed", "inconclusive", "not_run"}:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
