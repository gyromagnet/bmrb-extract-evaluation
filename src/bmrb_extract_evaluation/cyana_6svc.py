"""Run a local, matched 6SVC CYANA lower/upper-limit experiment."""

from __future__ import annotations

import argparse
import gzip
import json
from collections import Counter
from pathlib import Path

from bmrb_extract_evaluation.corpus_explicit import collect
from bmrb_extract_evaluation.corpus_submission import parse_files
from bmrb_extract_evaluation.wwpdb_archive_pairs import digest, gzip_inventory, star_inventory
from bmrb_extract_evaluation.wwpdb_restraint_witness import (
    LOL_COUNT,
    LOL_END,
    LOL_START,
    PINS,
    UPL_COUNT,
    UPL_END,
    UPL_START,
    Bound,
    as_upper,
    checked_bytes,
    compare,
    cyana_native,
    cyana_star,
    distance_rows,
    require,
    section,
)

SOURCE = Path("test_files/original_sources/2026-11-19/cyana-6svc/acquired-2026-11-19/6svc.mr.gz")
SUPPORT = Path("scientific-review/cases/cyana-6svc/inputs")
LOL = "bundleShort.lol"
UPL = "4_bundleShort.upl"
MODEL = "6SVC.cif"
SHIFTS = "bmr34432_3.str"
INPUT_HASHES = {
    MODEL: "3c8f60e573b521373164e76d4b6d4e86ef676134b1f52fc85251eef83ff06ceb",
    SHIFTS: "288a6e69bc55199dd2216b0ee3aa30bd8c09fae5e1f63f5cbc81b649b2279791",
    UPL: PINS["6svc"]["input"],
    LOL: "83040dc6a22323193a54e66062bd7cbac76d5091f84869b11f4a99c8bd913bbd",
}
SCENARIOS = {"upl": (UPL,), "lol": (LOL,), "both": (UPL, LOL)}
LOCAL_INSTANCES = ("bmrb_local", "pdbj_local")


def prepare(repository: Path, out: Path) -> dict:
    """Verify and stage exact source bytes; never touch the retained dossier."""
    compressed = checked_bytes(repository / SOURCE, PINS["6svc"]["v1"])
    archive_identity = gzip_inventory(compressed)
    raw = gzip.decompress(compressed)
    payloads = {name: checked_bytes(repository / SUPPORT / name, INPUT_HASHES[name]) for name in (MODEL, SHIFTS, UPL)}
    payloads[LOL] = section(raw, LOL_START, LOL_END)
    require(condition=digest(payloads[LOL]) == INPUT_HASHES[LOL], message="LOL slice identity mismatch")
    require(condition=payloads[UPL] == section(raw, UPL_START, UPL_END), message="UPL slice identity mismatch")
    lower = cyana_native(payloads[LOL], lower=True)
    upper = cyana_native(payloads[UPL], lower=False)
    require(condition=lower.total() == LOL_COUNT and upper.total() == UPL_COUNT, message="Unexpected source counts")
    inputs = out / "inputs"
    inputs.mkdir(parents=True, exist_ok=False)
    for name, payload in payloads.items():
        (inputs / name).write_bytes(payload)
    result = {
        "archive": {"path": str(SOURCE), **archive_identity},
        "inputs": INPUT_HASHES,
        "source_counts": {"lol": lower.total(), "upl": upper.total()},
        "slices": {"lol": [LOL_START, LOL_END], "upl": [UPL_START, UPL_END]},
    }
    (out / "sources.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def projected_bounds(facts: Counter[Bound]) -> Counter[Bound]:
    """Split a two-sided record into its two facts, preserving multiplicity."""
    projected: Counter[Bound] = Counter()
    for fact, count in facts.items():
        if fact.lower is not None:
            projected[Bound(fact.pair, fact.lower, None)] += count
        if fact.upper is not None:
            projected[Bound(fact.pair, None, fact.upper)] += count
        if fact.lower is None and fact.upper is None:
            projected[fact] += count
    return projected


def expected_facts(inputs: Path, scenario: str) -> Counter[Bound]:
    """Read and hash-check the exact native files for this experimental arm."""
    result: Counter[Bound] = Counter()
    for name in SCENARIOS[scenario]:
        result.update(cyana_native(checked_bytes(inputs / name, INPUT_HASHES[name]), lower=name == LOL))
    return result


def assess(expected: Counter[Bound], observed: Counter[Bound]) -> dict:
    """Distinguish exact logical records from a fact-preserving interval merge."""
    projected = projected_bounds(observed)
    lower = Counter({fact: count for fact, count in expected.items() if fact.lower is not None})
    upper = Counter({fact: count for fact, count in expected.items() if fact.upper is not None})
    loss = as_upper(lower) + upper
    return {
        "logical_records": compare(expected, observed),
        "bound_facts": compare(expected, projected),
        "all_upper_loss_model": compare(loss, projected) if lower else None,
        "lower_facts": sum(count for fact, count in projected.items() if fact.lower is not None),
        "upper_facts": sum(count for fact, count in projected.items() if fact.upper is not None),
        "scope": "author endpoints, exact decimals, bound direction and multiplicity; expansion/averaging unchecked",
    }


def _observed_star(folder: Path, observation: dict) -> Path | None:
    """Use only the fresh attempt's indexed STAR output, never the archived input."""
    candidates = [
        item
        for item in observation.get("artifacts", {}).get("files", [])
        if Path(item["path"]).name == "C_8000001_nmr-data.str"
    ]
    if not candidates:
        return None
    require(condition=len(candidates) == 1, message="Ambiguous fresh NMR-STAR output")
    item = candidates[0]
    path = (folder / item["path"]).resolve()
    require(condition=path.is_relative_to(folder.resolve()), message="Output escapes attempt folder")
    checked_bytes(path, item["sha256"])
    return path


def fact_details(expected: Counter[Bound], observed: Counter[Bound]) -> list[dict]:
    """Expose exact projected facts and counts for small causal probes."""
    projected = projected_bounds(observed)
    return [
        {
            "pair": fact.pair,
            "lower": str(fact.lower) if fact.lower is not None else None,
            "upper": str(fact.upper) if fact.upper is not None else None,
            "expected": expected[fact],
            "observed": projected[fact],
        }
        for fact in sorted(
            expected.keys() | projected.keys(),
            key=lambda fact: (fact.pair, str(fact.lower), str(fact.upper)),
        )
    ]


def assess_output(expected: Counter[Bound], output: Path, *, detail: bool = False) -> dict:
    """Treat a valid STAR file without restraints as a missing-data failure."""
    inventory = star_inventory(output)
    table = inventory["categories"].get("_gen_dist_constraint", {})
    rows = distance_rows(output.read_text(encoding="utf-8"), output) if table.get("rows", 0) else ()
    observed = cyana_star(rows, "auth_atom_name")
    return {
        **assess(expected, observed),
        "member_rows": len(rows),
        "output": str(output),
        "output_sha256": inventory["sha256"],
        **({"facts": fact_details(expected, observed)} if detail else {}),
    }


def run_bundle(
    inputs: Path,
    case_out: Path,
    instance: str,
    restraints: tuple[Path, ...],
    hashes: dict[str, str],
    expected: Counter[Bound],
    *,
    detail: bool = False,
) -> dict:
    """Run an explicitly hash-bound local bundle; never reuse an attempt."""
    case_out.mkdir(parents=True, exist_ok=False)
    specs = [f"coordinates:co-cif={inputs / MODEL}", f"chemical_shifts:nm-shi={inputs / SHIFTS}"]
    specs.extend(f"restraints:nm-res-cya={path}" for path in restraints)
    submission = parse_files(specs, "onedep")
    for item in submission.record()["files"]:
        require(condition=item["sha256"] == hashes[item["name"]], message="Submission identity changed")
    summary = collect(
        submission,
        out=case_out,
        remote=False,
        skip_local=False,
        timeout=900,
        instances=(instance,),
        json_events=True,
    )
    run = json.loads((case_out / "runs.jsonl").read_text(encoding="utf-8"))
    require(condition=run["attempt_id"] == summary["attempt_id"], message="Attempt identity mismatch")
    observation = run["observations"][instance]
    require(condition=observation["input_bundle"] == submission.record(), message="Executed bundle mismatch")
    result = {"summary": summary, "environment": observation["environment"], "scientific": None}
    try:
        output = _observed_star(Path(run["artifacts_root"]), observation)
        if output is not None:
            result["scientific"] = assess_output(expected, output, detail=detail)
    except (OSError, ValueError, KeyError, ArithmeticError) as exc:
        result["assessment_error"] = str(exc)
    (case_out / "assessment.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def run_case(out: Path, scenario: str, instance: str) -> dict:
    """Run one arm of the original full-source experiment."""
    inputs = out / "inputs"
    return run_bundle(
        inputs,
        out / scenario,
        instance,
        tuple(inputs / name for name in SCENARIOS[scenario]),
        INPUT_HASHES,
        expected_facts(inputs, scenario),
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, default=Path())
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--instance", choices=LOCAL_INSTANCES, default="bmrb_local")
    parser.add_argument("--prepare-only", action="store_true")
    args = parser.parse_args()
    sources = prepare(args.repository.resolve(), args.out.resolve())
    if args.prepare_only:
        print(json.dumps(sources, indent=2))
        return 0
    cases = {scenario: run_case(args.out.resolve(), scenario, args.instance) for scenario in SCENARIOS}
    passed = all(
        case["summary"]["status"] == "completed"
        and case["scientific"] is not None
        and case["scientific"]["bound_facts"]["preserved"]
        for case in cases.values()
    )
    report = {"sources": sources, "instance": args.instance, "cases": cases, "all_preserved": passed}
    (args.out / "result.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
