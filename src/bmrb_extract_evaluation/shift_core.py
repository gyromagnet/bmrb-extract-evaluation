"""Build and qualify two separately scoped scientific shift conversion controls."""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from importlib.resources import files
from pathlib import Path
from typing import NotRequired, TypedDict

from bmrb_extract_evaluation.build_nmr_submission_suite import Input, assemble
from bmrb_extract_evaluation.packet_execution import run_packets
from bmrb_extract_evaluation.packet_semantics import verify_evidence, verify_integrity
from bmrb_extract_evaluation.shift_profile import ShiftProfileError, compare, frames

type JsonValue = str | int | float | bool | list[JsonValue] | dict[str, JsonValue] | None


class AttemptIdentity(TypedDict):
    attempt_id: str
    output_sha256: str


class RepeatResult(TypedDict):
    errors: list[str]
    attempts: list[AttemptIdentity]
    byte_identical: NotRequired[bool]


class SourceFrameInventory(TypedDict):
    frame: str
    scalars: dict[str, str]
    loops: dict[str, list[dict[str, str]]]


class CoreResult(TypedDict):
    packet: str
    profile_qualified: bool
    full_deposition_qualified: bool
    errors: list[str]
    profile: NotRequired[str]
    attempt_id: NotRequired[str]
    manifest_sha256: NotRequired[str]
    source_sha256: NotRequired[str]
    output_sha256: NotRequired[str]
    checker_sha256: NotRequired[str]
    checker_sources: NotRequired[dict[str, str]]
    reference_profile_sha256: NotRequired[str]
    environment: NotRequired[dict[str, JsonValue]]
    source_inventory: NotRequired[list[SourceFrameInventory]]
    evidence: NotRequired[dict[str, JsonValue]]
    repeatability: NotRequired[RepeatResult]


REQUIRED_ATTEMPTS = 2
SEEDS = {
    "shift-core-star": ("qualification/shifts/star-shifts-only.str", "chemical_shifts", "nm-shi"),
    "shift-core-nef": ("qualification/shifts/nef-shifts-only.nef", "nef", "nm-uni-nef"),
}


def build(evaluation: Path, out: Path) -> None:
    """Bind source identities and the explicit profile without changing official cases."""
    if out.exists() and any(out.iterdir()):
        msg = "Use a fresh output directory; existing packet evidence is immutable"
        raise ShiftProfileError(msg)
    provenance_path = evaluation / "test_files/qualification/shifts/provenance.json"
    provenance = json.loads(provenance_path.read_text(encoding="utf-8"))
    if provenance.get("profile") != "explicit-shifts-v1" or provenance.get("units") != "ppm":
        msg = "Unsupported seed profile or units"
        raise ShiftProfileError(msg)
    out.mkdir(parents=True, exist_ok=True)
    (out / "shift-core-provenance.json").write_bytes(provenance_path.read_bytes())
    for item in provenance["sources"] + [provenance["derivative"], provenance["star_derivative"]]:
        actual = hashlib.sha256((evaluation / "test_files" / item["file"]).read_bytes()).hexdigest()
        if actual != item["sha256"]:
            raise ShiftProfileError("Seed provenance mismatch: " + item["file"])
    for name, (relative, role, code) in SEEDS.items():
        source = evaluation / "test_files" / relative
        assemble(
            out,
            name,
            [Input(role, code, source.name, source=source, origin=relative)],
            category="shift-core",
            formats=[code],
            evidence="controlled-synthetic",
            generated_reference=False,
            target_depsys="bmrbdep",
            claims=[
                "Explicit-shifts-v1 conversion control; units declared ppm; no experimental/deposition certificate."
            ],
            source_metadata={
                "profile": "explicit-shifts-v1",
                "provenance_sha256": hashlib.sha256(provenance_path.read_bytes()).hexdigest(),
            },
        )


def _provenance_errors(packet: Path, manifest: dict) -> list[str]:
    errors: list[str] = []
    provenance_path = packet.parent / "shift-core-provenance.json"
    metadata = manifest.get("source_metadata", {})
    if metadata.get("profile") != "explicit-shifts-v1" or not provenance_path.is_file():
        errors.append("Missing or unsupported seed profile provenance")
    elif hashlib.sha256(provenance_path.read_bytes()).hexdigest() != metadata.get("provenance_sha256"):
        errors.append("Seed provenance identity changed")
    else:
        provenance = json.loads(provenance_path.read_text(encoding="utf-8"))
        key = "star_derivative" if packet.name == "shift-core-star" else "derivative"
        if provenance.get("units") != "ppm" or manifest["files"][0]["sha256"] != provenance[key]["sha256"]:
            errors.append("Seed units or declared source identity changed")
    return errors


def qualify(packet: Path, evidence: Path) -> CoreResult:
    """Use only actual hash-bound generated artifacts from a completed local attempt."""
    manifest_path = packet / "packet.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    errors = verify_integrity(packet, manifest)
    errors.extend(_provenance_errors(packet, manifest))
    if len(manifest["files"]) != 1 or manifest.get("target_depsys") != "bmrbdep":
        errors.append("Exactly one BMRB-only input required")
    ledger = evidence / "runs.jsonl"
    if not ledger.is_file():
        errors.append("Missing native run ledger")
    if errors:
        return {"packet": packet.name, "profile_qualified": False, "full_deposition_qualified": False, "errors": errors}
    run = json.loads(ledger.read_text(encoding="utf-8").splitlines()[-1])
    observation = run["observations"]["bmrb_local"]
    attempt = Path(run["artifacts_root"])
    outputs = [
        attempt / item["path"]
        for item in observation["artifacts"]["files"]
        if item["path"].endswith("/output/C_8000001_nmr-data.str")
    ]
    if len(outputs) != 1:
        return {
            "packet": packet.name,
            "profile_qualified": False,
            "full_deposition_qualified": False,
            "errors": ["Exactly one actual generated output required"],
        }
    output = outputs[0]
    proof = verify_evidence(evidence, converted=outputs, inputs=manifest["files"])
    source = packet / manifest["files"][0]["path"]
    result = compare(source, output)
    errors = list(result["errors"])
    errors.extend(proof["errors"])
    repeatability = repeated_attempts(packet, evidence)
    errors.extend(repeatability["errors"])
    if observation.get("validation_warnings") != 0:
        errors.append("Native warning dispositions not established")
    return {
        "packet": packet.name,
        "profile_qualified": not errors,
        "full_deposition_qualified": False,
        "profile": result["profile"],
        "errors": errors,
        "attempt_id": run["attempt_id"],
        "manifest_sha256": hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "output_sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
        "reference_profile_sha256": hashlib.sha256(
            files("bmrb_extract_evaluation").joinpath("data/shift-profile-references.json").read_bytes()
        ).hexdigest(),
        "checker_sha256": hashlib.sha256(Path(__file__).with_name("shift_profile.py").read_bytes()).hexdigest(),
        "checker_sources": {
            name: hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()
            for name in ("shift_core.py", "shift_profile.py", "corpus_shift_preservation.py", "packet_semantics.py")
        },
        "environment": observation["environment"],
        "source_inventory": [
            {
                "frame": f.name,
                "scalars": f.scalars,
                "loops": {category: [dict(row) for row in table.rows] for category, table in f.loops.items()},
            }
            for f in frames(source)
        ],
        "evidence": proof,
        "repeatability": repeatability,
    }


def repeated_attempts(packet: Path, evidence: Path) -> RepeatResult:
    """Require two independently completed, equivalent and hash-verified attempts."""
    manifest = json.loads((packet / "packet.json").read_text(encoding="utf-8"))
    source = packet / manifest["files"][0]["path"]
    runs = [
        json.loads(line) for line in (evidence / "runs.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()
    ]
    if len(runs) < REQUIRED_ATTEMPTS or runs[-1]["attempt_id"] == runs[-2]["attempt_id"]:
        return {"errors": ["Two distinct native attempts required"], "attempts": []}
    errors = []
    expected = Counter((row["purpose"], row["sha256"]) for row in manifest["files"])
    environments = []
    identities: list[AttemptIdentity] = []
    for run in runs[-2:]:
        observation = run["observations"]["bmrb_local"]
        environments.append(observation["environment"])
        root = (evidence / "attempts" / run["attempt_id"]).resolve()
        if not root.is_relative_to((evidence / "attempts").resolve()):
            errors.append("Unsafe repeat attempt identity")
            continue
        observed = Counter((row["purpose"], row["sha256"]) for row in observation["input_bundle"]["files"])
        if (
            observed != expected
            or observation["execution_status"] != "completed"
            or observation["validation_status"] != "ok"
        ):
            errors.append("Repeat input identity or native outcome mismatch")
        if (
            observation["validation_warnings"]
            or observation["validation_errors"]
            or any(observation["diagnostics"].values())
        ):
            errors.append("Unresolved repeat diagnostics")
        if any(
            event["stage"] == "driver.diagnostic"
            and ("Error" in event.get("detail", "") or "Traceback" in event.get("detail", ""))
            for event in observation["stage_events"]
        ):
            errors.append("Repeat internal diagnostic")
        outputs = [
            item
            for item in observation["artifacts"]["files"]
            if item["path"].endswith("/output/C_8000001_nmr-data.str")
        ]
        if len(outputs) != 1:
            errors.append("Missing repeat output")
            continue
        output = (root / outputs[0]["path"]).resolve()
        if (
            not output.is_relative_to(root)
            or not output.is_file()
            or hashlib.sha256(output.read_bytes()).hexdigest() != outputs[0]["sha256"]
        ):
            errors.append("Repeat output identity mismatch")
            continue
        errors.extend(compare(source, output)["errors"])
        identities.append({"attempt_id": run["attempt_id"], "output_sha256": outputs[0]["sha256"]})
    if environments[0] != environments[1]:
        errors.append("Repeat environment differs")
    return {
        "errors": errors,
        "attempts": identities,
        "byte_identical": len(identities) == REQUIRED_ATTEMPTS
        and identities[0]["output_sha256"] == identities[1]["output_sha256"],
    }


def main() -> int:
    """Build candidates or write a hash-bound profile qualification decision."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("build", "run", "qualify"))
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--evaluation-root", type=Path)
    args = parser.parse_args()
    if args.action == "build":
        if args.evaluation_root is None:
            parser.error("build requires --evaluation-root")
        build(args.evaluation_root, args.out)
        return 0
    if args.action == "run":
        return run_packets(
            argparse.Namespace(
                out=args.out,
                action="run",
                remote=False,
                only=sorted(SEEDS),
                limit=None,
                instances=["bmrb_local"],
                stop_on_error=False,
            )
        )
    reports = [qualify(args.out / name, args.out / "evidence" / name) for name in sorted(SEEDS)]
    result = {"profile": "explicit-shifts-v1", "full_deposition_qualified": False, "packets": reports}
    (args.out / "shift-core-qualification.json").write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps({r["packet"]: r["profile_qualified"] for r in reports}, sort_keys=True))
    return 0 if all(r["profile_qualified"] for r in reports) else 1


if __name__ == "__main__":
    raise SystemExit(main())
