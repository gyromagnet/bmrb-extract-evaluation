"""Run adapters and compare the local Docker and hosted BMRB Extract backends.

An external runner is a command accepting --input PATH --format FORMAT
--category CATEGORY --output-dir DIR and writing result.json in that directory.
The result must contain status (accepted/rejected/unsupported/error), optional
detected_format, diagnostics, and output files relative to the output directory.
Hosted sessions are handled separately by bmrb_extract_evaluation.corpus_hosted.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shlex
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from bmrb_extract_evaluation.corpus_conversion import cases, fixture_path

OUTCOMES = frozenset({"accepted", "rejected", "unsupported", "error", "pending"})


def inventory():
    """Return a stable manifest with SHA-256 for every vendored input."""
    result = []
    for case in cases():
        path = fixture_path(case.path)
        if not path.is_file():
            raise FileNotFoundError(path)
        result.append({
            **vars(case),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "size": path.stat().st_size,
        })
    return result


def save(path: Path, value: object) -> None:
    """Write human-inspectable JSON atomically."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    tmp.replace(path)


def output_hashes(folder: Path, names: object) -> dict[str, str]:
    """Hash declared outputs while preventing path traversal."""
    result = {}
    for name in names if isinstance(names, list) else []:
        if not isinstance(name, str):
            msg = "Output filenames must be strings"
            raise ValueError(msg)
        target = (folder / name).resolve()
        if not target.is_relative_to(folder.resolve()) or not target.is_file():
            msg = f"Invalid output path: {name}"
            raise ValueError(msg)
        result[name] = hashlib.sha256(target.read_bytes()).hexdigest()
    return result


def validate_record(record: dict, folder: Path, case: dict) -> dict:
    """Normalize a runner result and attach input identity."""
    status = record.get("status")
    if status not in OUTCOMES:
        msg = f"Unexpected runner status: {status!r}"
        raise ValueError(msg)
    return {
        "path": case["path"],
        "sha256": case["sha256"],
        "status": status,
        "detected_format": record.get("detected_format"),
        "diagnostics": record.get("diagnostics", []),
        "semantic": record.get("semantic"),
        "outputs": output_hashes(folder, record.get("outputs", [])),
        "error": record.get("error"),
    }


def execute(case: dict, command: str, folder: Path, timeout: int) -> dict:
    """Run an explicitly configured adapter with isolated output."""
    folder.mkdir(parents=True, exist_ok=True)
    argv = [
        *shlex.split(command),
        "--input",
        str(fixture_path(case["path"]).resolve()),
        "--format",
        case["format"],
        "--category",
        case["category"],
        "--output-dir",
        str(folder.resolve()),
    ]
    try:
        process = subprocess.run(argv, capture_output=True, text=True, timeout=timeout, check=False)
        (folder / "stdout.txt").write_text(process.stdout, encoding="utf-8")
        (folder / "stderr.txt").write_text(process.stderr, encoding="utf-8")
        result_file = folder / "result.json"
        if not result_file.is_file():
            msg = f"Adapter exit {process.returncode} without result.json"
            raise RuntimeError(msg)
        record = json.loads(result_file.read_text(encoding="utf-8"))
        if not isinstance(record, dict):
            msg = "Adapter result must be a JSON object"
            raise ValueError(msg)
        result = validate_record(record, folder, case)
        result["exit_code"] = process.returncode
        if process.returncode and result["status"] not in {"error", "rejected"}:
            result["status"] = "error"
            result["error"] = f"Adapter exited {process.returncode}"
        return result
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as exc:
        return {
            "path": case["path"],
            "sha256": case["sha256"],
            "status": "error",
            "error": f"{type(exc).__name__}: {exc}",
        }


def normalize_local(record: dict) -> dict:
    """Preserve local source parsing and distinguish schema from science errors."""
    produced = record.get("success")
    schema_valid = record.get("report_valid")
    return {
        "status": record.get("status"),
        "execution_status": "completed" if produced is True else "failed" if produced is False else "unknown",
        "conversion_status": "completed" if produced is True else "failed" if produced is False else "unknown",
        "output_produced": produced,
        "source_parsed": record.get("parsed"),
        "detected_reader": record.get("detected_file_type"),
        "content_subtype": record.get("content_subtype"),
        "report_schema_valid": schema_valid,
        "report_schema_error": record.get("analysis_error"),
        "validation_status": "unknown"
        if schema_valid is not True
        else ("error" if (record.get("errors") or 0) > 0 else "warning" if (record.get("warnings") or 0) > 0 else "ok"),
        "validation_errors": record.get("errors") if schema_valid is True else None,
        "validation_warnings": record.get("warnings") if schema_valid is True else None,
        "error": record.get("error"),
    }


def normalize_hosted(record: dict) -> dict:
    """Use explicit report evidence; legacy 'accepted' is execution only."""
    from bmrb_extract_evaluation.corpus_hosted import summarize_progress

    tasks = record.get("diagnostics")
    tasks = tasks if isinstance(tasks, list) else []
    inferred = summarize_progress(tasks) if tasks else {}
    execution = record.get("execution_status", inferred.get("execution_status", "unknown"))
    conversion = record.get("conversion_status", inferred.get("conversion_status", "unknown"))
    validation = record.get("validation_status", inferred.get("validation_status", "unknown"))
    return {
        "status": record.get("status"),
        "execution_status": execution,
        "conversion_status": conversion,
        "output_produced": record.get("output_produced"),
        "source_parsed": record.get("source_parsed"),
        "detected_reader": record.get("detected_reader"),
        "content_subtype": record.get("content_subtype"),
        "report_schema_valid": record.get("report_schema_valid"),
        "report_schema_error": record.get("report_schema_error"),
        "validation_status": validation,
        "validation_errors": record.get("validation_errors", inferred.get("validation_errors")),
        "validation_warnings": record.get("validation_warnings", inferred.get("validation_warnings")),
        "error": record.get("error"),
    }


def compare(directory: Path, inv: list[dict]) -> dict:
    """Compare local, production and development, excluding missing evidence."""
    runners = ("local", "hosted", "dev")
    results = {}
    for runner in runners:
        file = directory / f"{runner}.json"
        if not file.is_file():
            continue
        payload = json.loads(file.read_text(encoding="utf-8"))
        records = payload.get("cases", [])
        if not isinstance(records, list):
            msg = f"{runner}: cases must be a list"
            raise ValueError(msg)
        paths = [record["path"] for record in records]
        if len(paths) != len(set(paths)):
            msg = f"{runner}: duplicate case paths"
            raise ValueError(msg)
        results[runner] = {record["path"]: record for record in records}

    fields = (
        "execution_status",
        "conversion_status",
        "output_produced",
        "source_parsed",
        "detected_reader",
        "content_subtype",
        "validation_status",
        "validation_errors",
        "validation_warnings",
    )
    comparisons: list[dict[str, Any]] = []
    for case in inv:
        path = case["path"]
        observations = {}
        bundles = {}
        artifacts = {}
        for runner, records in results.items():
            record = records.get(path)
            if record is None:
                continue
            if record.get("sha256") != case["sha256"]:
                msg = f"{runner}: missing or mismatched input SHA-256 for {path}"
                raise ValueError(msg)
            if runner != "local" and isinstance(record.get("artifacts"), dict):
                artifacts[runner] = record["artifacts"]
            if isinstance(record.get("input_bundle"), dict):
                bundles[runner] = record["input_bundle"]
            observations[runner] = normalize_local(record) if runner == "local" else normalize_hosted(record)
        local = observations.get("local")
        hosted = observations.get("hosted")

        def valid_remote(name: str) -> bool:
            item = observations.get(name)
            return bool(
                item
                and item["status"] in {"accepted", "rejected"}
                and item["execution_status"] in {"completed", "failed"}
            )

        paired = local is not None and valid_remote("hosted")
        complete = local is not None and valid_remote("hosted") and valid_remote("dev")
        disagreements = {}
        # Pairwise differences retain their source attribution. Unknown or
        # missing observations never count as an agreement or disagreement.
        pairwise = {}
        for first, second in (("local", "hosted"), ("local", "dev"), ("hosted", "dev")):
            if first not in observations or second not in observations:
                continue
            if first != "local" and not valid_remote(first):
                continue
            if second != "local" and not valid_remote(second):
                continue
            a, b = observations[first], observations[second]
            measured = {}
            for field in fields:
                left, right = a.get(field), b.get(field)
                if left is None or right is None:
                    continue
                if field.endswith("_status") and (left == "unknown" or right == "unknown"):
                    continue
                measured[field] = left != right
            pairwise[f"{first}_vs_{second}"] = measured
            if (first, second) == ("local", "hosted"):
                disagreements = measured
        bundle_equal = bundles["hosted"] == bundles["dev"] if "hosted" in bundles and "dev" in bundles else None
        artifact_sets = {}
        for runner, artifact in artifacts.items():
            if artifact.get("status") == "downloaded":
                artifact_sets[runner] = {x["path"]: x["sha256"] for x in artifact.get("files", [])}
        identical_artifacts = (
            artifact_sets["hosted"] == artifact_sets["dev"]
            if "hosted" in artifact_sets and "dev" in artifact_sets
            else None
        )
        comparisons.append({
            "artifacts": artifacts,
            "hosted_artifacts_identical": identical_artifacts,
            "input_bundles": bundles,
            "hosted_bundle_equal": bundle_equal,
            "local_vs_hosted_bundle_equal": (
                bundles["local"] == bundles["hosted"] if "local" in bundles and "hosted" in bundles else None
            ),
            "local_vs_dev_bundle_equal": (
                bundles["local"] == bundles["dev"] if "local" in bundles and "dev" in bundles else None
            ),
            "path": path,
            "sha256": case["sha256"],
            "observations": observations,
            "paired": paired,
            "triple": complete,
            "hosted_unsupported": bool(hosted and hosted["status"] == "unsupported"),
            "pairwise": pairwise,
            "disagreements": disagreements,
            "status_disagreement": disagreements.get("execution_status"),
            "validation_disagreement": disagreements.get("validation_status"),
            "semantic_disagreement": None,
        })
    pair_names = ("local_vs_hosted", "local_vs_dev", "hosted_vs_dev")
    return {
        "cases": comparisons,
        "runners": sorted(results),
        "summary": {
            "total": len(comparisons),
            "hosted_artifacts_compared": sum(item["hosted_artifacts_identical"] is not None for item in comparisons),
            "hosted_artifact_differences": sum(item["hosted_artifacts_identical"] is False for item in comparisons),
            "hosted_bundles_compared": sum(item["hosted_bundle_equal"] is not None for item in comparisons),
            "hosted_bundle_disagreements": sum(item["hosted_bundle_equal"] is False for item in comparisons),
            "paired": sum(item["paired"] for item in comparisons),
            "triple": sum(item["triple"] for item in comparisons),
            "hosted_unsupported": sum(item["hosted_unsupported"] for item in comparisons),
            "hosted_errors": sum(
                item["observations"].get("hosted", {}).get("status") == "error" for item in comparisons
            ),
            "local_only": sum(
                "local" in item["observations"] and "hosted" not in item["observations"] for item in comparisons
            ),
            "hosted_only": sum(
                "hosted" in item["observations"] and "local" not in item["observations"] for item in comparisons
            ),
            "unobserved": sum(not item["observations"] for item in comparisons),
            "pairs": {
                name: {
                    "comparable": sum(name in item["pairwise"] for item in comparisons),
                    "measured_disagreements": {
                        field: sum(item["pairwise"].get(name, {}).get(field) is True for item in comparisons)
                        for field in fields
                    },
                }
                for name in pair_names
            },
            "measured_disagreements": {
                field: sum(item["disagreements"].get(field) is True for item in comparisons) for field in fields
            },
            "status_disagreements": sum(item["status_disagreement"] is True for item in comparisons),
            "validation_disagreements": sum(item["validation_disagreement"] is True for item in comparisons),
            "semantic_disagreements": 0,
            "semantic_comparisons": 0,
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action", choices=("inventory", "run", "hosted-queue", "import-hosted", "import-local", "compare")
    )
    parser.add_argument("--runner", choices=("spinbrycg", "hosted"), default="spinbrycg")
    parser.add_argument("--command", help="Explicit adapter executable plus arguments")
    parser.add_argument("--input", type=Path, help="Completed hosted result JSON")
    parser.add_argument("--out", type=Path, default=Path("analysis/three-way-corpus"))
    parser.add_argument("--contains", help="Filter fixture paths")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--timeout", type=int, default=300)
    args = parser.parse_args()
    if args.limit is not None and args.limit <= 0:
        parser.error("--limit must be positive")
    inv = [case for case in inventory() if not args.contains or args.contains in case["path"]]
    if args.limit is not None:
        inv = inv[: args.limit]
    args.out.mkdir(parents=True, exist_ok=True)
    save(args.out / "inventory.json", {"cases": inv})
    if args.action == "inventory":
        print(f"{len(inv)} fixtures indexed: {args.out / 'inventory.json'}")
    elif args.action == "hosted-queue":
        save(
            args.out / "hosted-queue.json",
            {
                "service": "https://bmrb-extract.pdbj.org/info",
                "instructions": "Submit each applicable case using its file_type/pathway; record the exact returned diagnostics and download artifacts. Never infer a response from a local result.",
                "cases": [{**c, "status": "pending"} for c in inv],
            },
        )
    elif args.action == "run":
        if not args.command:
            parser.error("--command is required: supply a real adapter executable")
        rows = []
        for index, case in enumerate(inv, 1):
            print(f"[{index}/{len(inv)}] {args.runner}: {case['path']}", flush=True)
            rows.append(
                execute(case, args.command, args.out / "artifacts" / args.runner / f"{index:04d}", args.timeout)
            )
        save(args.out / f"{args.runner}.json", {"created_at": datetime.now(UTC).isoformat(), "cases": rows})
    elif args.action == "import-local":
        if args.input is None:
            parser.error("--input required")
        data = json.loads(args.input.read_text(encoding="utf-8"))
        expected = {c["path"]: c["sha256"] for c in inv}
        rows = []
        for record in data.get("cases", []):
            path = record["path"]
            if path not in expected:
                if path.startswith("workflow/"):
                    continue
                parser.error(f"Unknown local corpus fixture: {path}")
            # Preserve original evidence: output production is not validation.
            rows.append({**record, "sha256": expected[path]})

        save(args.out / "local.json", {"cases": rows, "images": data.get("images", {})})
    elif args.action == "import-hosted":
        if args.input is None:
            parser.error("--input required")
        data = json.loads(args.input.read_text(encoding="utf-8"))
        expected = {c["path"]: c["sha256"] for c in inv}
        rows = data.get("cases", [])
        if not isinstance(rows, list):
            parser.error("Hosted JSON requires a cases array")
        for record in rows:
            path = record["path"]
            if path not in expected or record.get("sha256") != expected[path]:
                parser.error(f"Unknown input or mismatched digest: {path}")
            if record.get("status") not in OUTCOMES:
                parser.error(f"Invalid hosted status: {path}")
        save(args.out / "hosted.json", data)
    else:
        save(args.out / "comparison.json", compare(args.out, inv))
        print(f"Comparison written to {args.out / 'comparison.json'}")


if __name__ == "__main__":
    main()
