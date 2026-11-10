"""Prepare immutable, locally testable 6NOM assigned-shift review trials.

Default mode is offline preflight only. --run invokes the existing evaluation
driver exclusively with the bmrb_local profile, never hosted endpoints.
Scientific correctness and backend compatibility remain unverified.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

CAMPAIGN = Path("review-packets/pdbj-2026-11-05")
SHIFT_CASES = {
    "aria": ("6nom-aria-shifts", "nm-shi-ari"),
    "nmrpipe": ("6nom-nmrpipe-shifts", "nm-shi-npi"),
    "nmrview": ("6nom-nmrview-shifts", "nm-shi-vie"),
    "pipp": ("6nom-pipp-shifts", "nm-shi-pip"),
    "xeasy": ("6nom-xeasy-shifts", "nm-shi-xea"),
}
NMRVIEW_DERIVATIVE = CAMPAIGN / "prepared/6nom-nmrview-residue-blocks/6nom-nmrview-residue-blocks.out"
NMRVIEW_ORIGINAL = CAMPAIGN / "blocked-attempts/6nom-nmrview-shifts/inputs/6nom-ppm.out"
NMRVIEW_ROW = re.compile(
    r"(?P<seq>\d+)\.(?P<atom>[A-Za-z0-9]+)\s+(?P<value>-?\d+(?:\.\d+)?)\s+(?P<flag>\S+)$"
)
DERIVED_ROW = re.compile(r"(?P<atom>[A-Za-z0-9]+)\s+(?P<value>-?\d+(?:\.\d+)?)$")
DEFAULT_OUT = Path("analysis/assigned-shift-local-preflight")
EXPECTED_SOURCE_FILES = 3


def sha256(path: Path) -> str:
    """Return the full digest of the original bytes."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_nmrview_original(path: Path) -> Counter[tuple[str, str, str]]:
    """Extract source shift triples; reject extra or malformed rows."""
    triples: Counter[tuple[str, str, str]] = Counter()
    for line in path.read_text(encoding="utf-8").splitlines():
        match = NMRVIEW_ROW.fullmatch(line)
        if match is None:
            msg = f"Malformed original NMRView shift row: {line!r}"
            raise ValueError(msg)
        if match["flag"] != "0":
            msg = f"Unexpected NMRView source flag: {match['flag']}"
            raise ValueError(msg)
        triples[match["seq"], match["atom"], match["value"]] += 1
    if not triples:
        msg = "NMRView source contains no shifts"
        raise ValueError(msg)
    return triples


def read_nmrview_derivative(path: Path) -> Counter[tuple[str, str, str]]:
    """Extract derived shift triples without confusing metadata with shifts."""
    triples: Counter[tuple[str, str, str]] = Counter()
    seq: str | None = None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("RES_ID "):
            seq = line.removeprefix("RES_ID ")
            if not seq.isdigit():
                msg = f"Invalid residue number: {seq!r}"
                raise ValueError(msg)
            continue
        if line.startswith(("RES_TYPE ", "SPIN_SYSTEM_ID ", "HETEROGENEITY ")) or line == "END_RES_DEF":
            continue
        match = DERIVED_ROW.fullmatch(line)
        if match is None or seq is None:
            msg = f"Malformed derived NMRView shift row: {line!r}"
            raise ValueError(msg)
        triples[seq, match["atom"], match["value"]] += 1
    return triples


def verify_nmrview_triplets(campaign: Path) -> int:
    """Verify exact source/derived residue, atom and decimal shift multiplicities."""
    original = read_nmrview_original(campaign / NMRVIEW_ORIGINAL.relative_to(CAMPAIGN))
    derivative = read_nmrview_derivative(campaign / NMRVIEW_DERIVATIVE.relative_to(CAMPAIGN))
    if original != derivative:
        missing = original - derivative
        added = derivative - original
        msg = f"NMRView derivative changed experimental shifts: missing={missing}, added={added}"
        raise ValueError(msg)
    return original.total()


def prepare_case(campaign: Path, out: Path, label: str) -> dict:
    """Stage verified source bytes without modifying the originals."""
    if label not in SHIFT_CASES:
        msg = f"Unknown shift trial: {label}"
        raise ValueError(msg)

    case, shift_code = SHIFT_CASES[label]
    root = campaign / "blocked-attempts" / case
    manifest = json.loads((root / "work/manifest.json").read_text(encoding="utf-8"))
    submission = manifest["submission"]
    if submission["target_depsys"] != "onedep":
        msg = f"{case} must use the recorded OneDep workflow"
        raise ValueError(msg)

    expected_types = {"co-cif", shift_code, "nm-res-xpl"}
    actual_types = {row["file_type"] for row in submission["files"]}
    if actual_types != expected_types or len(submission["files"]) != EXPECTED_SOURCE_FILES:
        msg = f"{case}: unexpected upload code inventory {actual_types!r}"
        raise ValueError(msg)

    staged = out / case / "inputs"
    staged.mkdir(parents=True, exist_ok=True)
    records = []
    for row in submission["files"]:
        original = root / "inputs" / row["name"]
        if not original.is_file():
            raise FileNotFoundError(original)
        actual_hash = sha256(original)
        if actual_hash != row["sha256"] or original.stat().st_size != row["size"]:
            msg = f"{case}: original source hash/size mismatch: {original}"
            raise ValueError(msg)
        selected = original
        if label == "nmrview" and row["file_type"] == shift_code:
            selected = campaign / NMRVIEW_DERIVATIVE.relative_to(CAMPAIGN)
            verify_nmrview_triplets(campaign)
        destination = staged / selected.name
        shutil.copyfile(selected, destination)
        records.append(
            {
                "file_type": row["file_type"],
                "purpose": row["purpose"],
                "original": str(original),
                "selected": str(selected),
                "staged": str(destination),
                "original_sha256": actual_hash,
                "staged_sha256": sha256(destination),
                "derived": selected != original,
            }
        )

    result = {
        "case": case,
        "format": label,
        "target": "onedep",
        "instance": "bmrb_local",
        "status": "preflight_only",
        "scientific_verdict": "not_reviewed",
        "hosted_conversion": "not_run",
        "inputs": records,
    }
    (out / case / "preflight.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def command_for_case(case: dict, root: Path) -> list[str]:
    """Use the existing evaluator's explicit local-only interface."""
    command = [
        sys.executable,
        "-m",
        "bmrb_extract_evaluation.corpus_evidence",
    ]
    for row in case["inputs"]:
        command.extend(["--file", f"{row['purpose']}:{row['file_type']}={row['staged']}"])
    command.extend(
        [
            "--target",
            "onedep",
            "--instances",
            "bmrb_local",
            "--out",
            str(root / case["case"] / "local-evidence"),
            "--progress-json",
        ]
    )
    return command


def main() -> int:
    """Verify and stage candidates; optionally execute local Docker conversions."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--only", choices=tuple(SHIFT_CASES), nargs="+", default=list(SHIFT_CASES))
    parser.add_argument(
        "--run", action="store_true", help="Execute using bmrb_local only; requires local Docker image"
    )
    args = parser.parse_args()
    repo = args.repo.resolve()
    campaign = repo / CAMPAIGN
    out = (repo / args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    records = []
    failed = []
    for label in args.only:
        case = prepare_case(campaign, out, label)
        command = command_for_case(case, out)
        case["command"] = command
        if args.run:
            log = out / case["case"] / "local-conversion.log"
            with log.open("w", encoding="utf-8") as output:
                result = subprocess.run(
                    command, cwd=repo, check=False, stdout=output, stderr=subprocess.STDOUT
                )
            case["exit_code"] = result.returncode
            case["log"] = str(log)
            case["status"] = "local_run_finished"
            if result.returncode != 0:
                failed.append(label)
        records.append(case)
        (out / case["case"] / "preflight.json").write_text(json.dumps(case, indent=2) + "\n", encoding="utf-8")

    summary = {
        "mode": "local_conversion" if args.run else "offline_preflight",
        "cases": records,
        "failed_local_runs": failed,
        "scientific_verdict": "not_reviewed",
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {"out": str(out), "cases": [case["case"] for case in records], "failed_local_runs": failed},
            indent=2,
        )
    )
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
