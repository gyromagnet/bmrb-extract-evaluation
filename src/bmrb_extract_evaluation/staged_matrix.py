"""Plan or explicitly execute bounded local NMR file-composition experiments.

Planning never runs Docker or submits to any hosted service. Execution requires
--execute --allow-local-execution --only CASE_ID. One original typed input
is added at a time, preserving the baseline and immutable source digests.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from pathlib import Path
from typing import Any

from bmrb_extract_evaluation.corpus_submission import InputFile, Submission
from bmrb_extract_evaluation.packet_semantics import verify_integrity

LOCAL_INSTANCES = frozenset({"pdbj_local", "bmrb_local"})
def _input_file(packet: Path, item: dict[str, Any]) -> InputFile:
    path = (packet / item["path"]).resolve()
    if not path.is_relative_to(packet.resolve()) or not path.is_file():
        msg = "Unsafe or absent source input"
        raise ValueError(msg)
    return InputFile(item["purpose"], path, item["upload_code"])


def _case_record(
    case_id: str, phase: str, focus: str, parent: str | None,
    target: str, files: tuple[InputFile, ...],
) -> dict[str, Any]:
    submission = Submission(target, files)
    return {
        "id": case_id,
        "phase": phase,
        "focus": focus,
        "parent": parent,
        "target": target,
        "files": [item.record() for item in files],
        "input_paths": [
            {"purpose": item.purpose, "path": str(item.path), "file_type": item.file_type}
            for item in files
        ],
        "argv": [
            "uv", "run", "bmrb-evaluate",
            *(arg for item in files for arg in ("--file", f"{item.purpose}:{item.file_type}={item.path}")),
            "--target", target, "--instances", "pdbj_local",
        ],
        "scientific_verdict": "not_assessed",
        "submission": submission.record(),
    }


class _ExperimentPlan:
    """Maintain a deterministic, deduplicated list of valid local experiments."""

    def __init__(self) -> None:
        """Start an ordered, empty experiment plan."""
        self.records: list[dict[str, Any]] = []
        self.skipped: list[dict[str, Any]] = []
        self.seen: set[tuple[str, tuple[tuple[str, str], ...]]] = set()

    def add(
        self, phase: str, focus: str, parent: str | None, target: str, items: list[InputFile]
    ) -> str | None:
        """Record only valid submission combinations, including their rejected alternatives."""
        fingerprint = (target, tuple((str(item.path), item.file_type) for item in items))
        if fingerprint in self.seen:
            return None
        try:
            submission = Submission(target, tuple(items))
        except ValueError as exc:
            self.skipped.append({
                "phase": phase,
                "focus": focus,
                "parent": parent,
                "reason": str(exc),
                "files": [item.path.name for item in items],
            })
            return None
        self.seen.add(fingerprint)
        case_id = f"e{len(self.records) + 1:02d}"
        self.records.append(_case_record(case_id, phase, focus, parent, target, submission.files))
        return case_id

    def add_shift_extensions(self, model: InputFile, shift: InputFile, by_purpose: dict[str, list[InputFile]]) -> None:
        """Compare a model+shifts baseline against one addition and their synthesis."""
        base = self.add("correlation", "coordinates + shifts", None, "onedep", [model, shift])
        for purpose in ("restraints", "peaks", "topology"):
            for extra in by_purpose.get(purpose, []):
                self.add("addition", f"add one {purpose} input", base, "onedep", [model, shift, extra])
        extras = [
            item
            for purpose in ("restraints", "peaks", "topology")
            for item in by_purpose.get(purpose, [])
        ]
        if len(extras) > 1:
            self.add("synthesis", "assemble shifts, peaks and restraints", base, "onedep", [model, shift, *extras])

    def populate(self, by_purpose: dict[str, list[InputFile]]) -> None:
        """Plan individually legal inputs before adding correlated file combinations."""
        coordinates = by_purpose.get("coordinates", [])
        model = coordinates[0] if len(coordinates) == 1 else None
        if len(coordinates) > 1:
            self.skipped.append({
                "phase": "individual",
                "focus": "coordinate-only conversion",
                "reason": "Multiple coordinate inputs; no unambiguous model baseline",
            })
        shifts = by_purpose.get("chemical_shifts", [])
        unified = [*by_purpose.get("nmr_star", []), *by_purpose.get("nef", [])]

        if model is not None:
            self.add("individual", "coordinate-only conversion", None, "onedep", [model])
        for item in [*shifts, *unified]:
            self.add("individual", f"{item.purpose} standalone", None, "bmrbdep", [item])

        if model is None:
            return
        for item in unified:
            self.add("correlation", f"coordinates + {item.purpose}", None, "onedep", [model, item])
        for shift in shifts:
            self.add_shift_extensions(model, shift, by_purpose)


def build_matrix(packet: Path) -> dict[str, Any]:
    """Build a linear, valid-submission matrix; no Cartesian file explosion."""
    manifest_path = packet / "packet.json"
    raw = manifest_path.read_bytes()
    manifest = json.loads(raw)
    errors = verify_integrity(packet, manifest)
    if errors:
        msg = "Packet source integrity failed: " + "; ".join(errors)
        raise ValueError(msg)
    by_purpose: dict[str, list[InputFile]] = {}
    for item in manifest["files"]:
        source = _input_file(packet, item)
        by_purpose.setdefault(source.purpose, []).append(source)

    plan = _ExperimentPlan()
    plan.populate(by_purpose)
    return {
        "schema_version": 1,
        "packet": manifest.get("packet_id", packet.name),
        "manifest_sha256": hashlib.sha256(raw).hexdigest(),
        "source_errors": [],
        "experiments": plan.records,
        "skipped": plan.skipped,
        "unverified": [
            "Individual-input outcomes need a retained actual output, not HTTP acceptance",
            "Additional-file cases are not directly comparable without the same target and baseline",
            "Scientific source-to-output invariants require independent stage_qualification",
            "No cross-file joins or output merging are certified by plan generation",
        ],
        "remote_submissions_permitted": False,
    }



def materialize_case_packets(packet: Path, matrix: dict[str, Any], output: Path) -> None:
    """Copy immutable input subsets for independent source/output auditing."""
    source_manifest = json.loads((packet / "packet.json").read_text(encoding="utf-8"))
    by_path = {
        str((packet / item["path"]).resolve()): item
        for item in source_manifest["files"]
    }
    for experiment in matrix["experiments"]:
        case_root = output / "packets" / experiment["id"]
        case_root.mkdir(parents=True, exist_ok=True)
        selected = []
        for declared in experiment["input_paths"]:
            item = by_path.get(declared["path"])
            if item is None or item["purpose"] != declared["purpose"]:
                msg = "Experiment includes source outside its parent packet"
                raise ValueError(msg)
            source = (packet / item["path"]).resolve()
            target = (case_root / item["path"]).resolve()
            if not target.is_relative_to(case_root.resolve()):
                msg = "Unsafe materialized case path"
                raise ValueError(msg)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            digest = hashlib.sha256(target.read_bytes()).hexdigest()
            if digest != item["sha256"]:
                msg = "Materialized source differs from original packet"
                raise ValueError(msg)
            selected.append(item)
        subset = {
            **source_manifest,
            "packet_id": str(source_manifest.get("packet_id", packet.name)) + "-" + experiment["id"],
            "target_depsys": experiment["target"],
            "files": selected,
            "parent_packet_manifest_sha256": matrix["manifest_sha256"],
            "stage": experiment["phase"],
        }
        (case_root / "packet.json").write_text(
            json.dumps(subset, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )


def run_local_case(
    packet: Path, experiment: dict[str, Any], output: Path, *,
    instance: str,
) -> dict[str, Any]:
    """Execute only a named local profile; no access to the remote runner."""
    if instance not in LOCAL_INSTANCES:
        msg = f"Unknown local instance: {instance}"
        raise ValueError(msg)
    manifest = json.loads((packet / "packet.json").read_text(encoding="utf-8"))
    if verify_integrity(packet, manifest):
        msg = "Source bytes changed after planning; refusing execution"
        raise ValueError(msg)
    # Lazy import: planning itself must not initialize a converter.
    from bmrb_extract_evaluation.corpus_explicit import collect  # noqa: PLC0415

    allowed = {
        (str((packet / item["path"]).resolve()), item["purpose"], item["upload_code"])
        for item in manifest["files"]
    }
    for item in experiment["input_paths"]:
        identity = (item["path"], item["purpose"], item["file_type"])
        if identity not in allowed:
            msg = "Experiment refers to an input not in the verified packet manifest"
            raise ValueError(msg)
    inputs = tuple(
        InputFile(item["purpose"], Path(item["path"]), item["file_type"])
        for item in experiment["input_paths"]
    )
    submission = Submission(experiment["target"], inputs)
    if submission.record() != experiment["submission"]:
        msg = "Submission input bytes/roles changed since matrix planning"
        raise ValueError(msg)
    return collect(
        submission,
        out=output,
        remote=False,
        skip_local=False,
        timeout=900,
        instances=(instance,),
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--packet", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--instance", choices=sorted(LOCAL_INSTANCES), default="pdbj_local")
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--allow-local-execution", action="store_true")
    parser.add_argument("--only", help="Exact experiment ID, required for local execution")
    args = parser.parse_args()
    if args.execute and (not args.allow_local_execution or not args.only):
        parser.error("Execution requires --allow-local-execution and --only CASE_ID")
    matrix = build_matrix(args.packet)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "matrix.json").write_text(json.dumps(matrix, indent=2) + "\n", encoding="utf-8")
    materialize_case_packets(args.packet, matrix, args.out)
    if args.execute:
        matching = [row for row in matrix["experiments"] if row["id"] == args.only]
        if len(matching) != 1:
            parser.error("Unknown --only experiment ID")
        result = run_local_case(args.packet, matching[0], args.out / args.only, instance=args.instance)
        (args.out / f"{args.only}-result.json").write_text(
            json.dumps(result, indent=2) + "\n", encoding="utf-8"
        )
        print(json.dumps(result, indent=2))
        return 0 if result.get("status") == "completed" else 1
    print(json.dumps({
        "packet": matrix["packet"],
        "experiments": [
            {"id": row["id"], "phase": row["phase"], "focus": row["focus"],
             "parent": row["parent"], "files": [f["name"] for f in row["files"]]}
            for row in matrix["experiments"]
        ],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
