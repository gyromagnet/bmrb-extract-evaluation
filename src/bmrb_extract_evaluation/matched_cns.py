"""Independent, bounded 2L9R direct hydrogen-bond source audit.

This profile measures every submitted model, retains every raw violation, and
never certifies the full parent deposition or an unspecified force potential.
"""

from __future__ import annotations

import argparse
import gzip
import json
import math
import re
from collections import Counter
from dataclasses import asdict, dataclass
from decimal import Decimal
from pathlib import Path
from typing import TypedDict

from bmrb_extract_evaluation.build_nmr_submission_suite import Input, assemble
from bmrb_extract_evaluation.matched_bundle import coordinate_categories, correspondence, identity, star_categories
from bmrb_extract_evaluation.shift_profile import frames

FIRST_LINE = 1856
LAST_LINE = 1893
MODEL_COUNT = 20
SHIFT_COUNT = 806
RDC_COUNT = 91
RDC_FRAME_COUNT = 2
RESIDUE_COUNT = 69
SMALL_LIMIT = 0.1
MEDIUM_LIMIT = 0.2
LARGE_LIMIT = 0.5
RESTRAINT_COUNT = 38
CNS_RECORD = re.compile(
    r"\s*assign\s+\(\(resid\s+(\d+)\s+and\s+name\s+(O)\s*\)\)\s*"
    r"\(\s*\(resid\s+(\d+)\s+and\s+name\s+(HN|N)\s*\)\)\s+"
    r"(\d+\.\d+)\s+(\d+\.\d+)\s+(\d+\.\d+)\s*"
)


def require(*, condition: bool, message: str) -> None:
    """Fail closed on a changed or unsupported source contract."""
    if not condition:
        raise ValueError(message)


@dataclass(frozen=True)
class Restraint:
    source_line: int
    oxygen_residue: str
    nitrogen_residue: str
    nitrogen_atom: str
    target: Decimal
    minus: Decimal
    plus: Decimal

    @property
    def lower(self) -> Decimal:
        return self.target - self.minus

    @property
    def upper(self) -> Decimal:
        return self.target + self.plus


def restraints(text: str) -> tuple[Restraint, ...]:
    """Read complete, direct selections only; no pseudoatoms or averaging."""
    result = []
    for offset, line in enumerate(text.splitlines()):
        match = CNS_RECORD.fullmatch(line)
        require(condition=match is not None, message=f"Unsupported CNS selection at record {offset + 1}")
        if match is not None:
            oxygen, _, nitrogen, atom, target, minus, plus = match.groups()
            item = Restraint(FIRST_LINE + offset, oxygen, nitrogen, atom, *(Decimal(v) for v in (target, minus, plus)))
            require(condition=item.lower > 0 and item.upper >= item.lower, message="Invalid distance interval")
            result.append(item)
    require(condition=len(result) == RESTRAINT_COUNT, message="Expected complete 38-record hydrogen-bond section")
    keys = [(r.oxygen_residue, r.nitrogen_residue, r.nitrogen_atom) for r in result]
    require(condition=len(set(keys)) == len(keys), message="Duplicate direct restraint")
    return tuple(result)


def verify_sources(root: Path) -> None:
    """Bind all acquisition identities and the decompression relationship."""
    manifest = json.loads((root / "sources.json").read_text())
    require(condition=manifest["pdb"] == "2L9R" and manifest["bmrb"] == "17484", message="Wrong source accessions")
    require(condition=manifest["hbond_lines"] == [FIRST_LINE, LAST_LINE], message="Changed extraction interval")
    for source in manifest["sources"]:
        path = root / source["name"]
        require(condition=path.parent == root, message="Source path must be a direct child")
        observed = identity(path)
        require(
            condition=observed.sha256 == source["sha256"] and observed.size == source["size"],
            message=f"Changed {path.name}",
        )
    require(
        condition=gzip.decompress((root / "2l9r.mr.gz").read_bytes()) == (root / "2l9r.mr").read_bytes(),
        message="Changed archive",
    )


def shift_view(source: Path, destination: Path) -> dict:
    """Remove exactly two RDC frames and their declaration; prove retained facts."""
    original = frames(source)
    excluded = tuple(frame for frame in original if frame.name in {"rdc_list_1", "rdc_list_2"})
    require(condition=len(excluded) == RDC_FRAME_COUNT, message="Expected two explicitly excluded RDC lists")
    count = sum(len(table.rows) for frame in excluded for table in frame.loops.values() if table.category == "rdc")
    require(condition=count == RDC_COUNT, message="Changed excluded RDC observations")
    text = source.read_text(encoding="utf-8")
    # This pinned archive has named frames with standalone closing delimiters.
    # Semantic equality below guards the extraction, including multiline fields.
    for number in (1, 2):
        text, count = re.subn(rf"(?m)^save_RDC_list_{number}\n.*?^save_\s*$", "", text, flags=re.DOTALL)
        require(condition=count == 1, message="Nonunique RDC frame boundaries")
    text, count = re.subn(r"(?m)^\s+RDCs\s+2\s+17484[^\S\n]*\n", "", text)
    require(condition=count == 1, message="Nonunique RDC declaration")
    destination.write_text(text, encoding="utf-8")
    derived = frames(destination)
    retained = tuple(frame for frame in original if frame not in excluded)
    require(
        condition=[frame.name for frame in retained] == [frame.name for frame in derived],
        message="Changed retained frames",
    )
    for before, after in zip(retained, derived, strict=True):
        require(
            condition=before.scalars == after.scalars and before.loops.keys() == after.loops.keys(),
            message="Changed retained metadata",
        )
        for category, table in before.loops.items():
            expected = tuple(row for row in table.rows if category != "data_set" or row["type"] != "RDCs")
            require(condition=expected == after.loops[category].rows, message=f"Changed retained {category} facts")
    return {
        "operation": "explicit RDC exclusion",
        "removed_frames": 2,
        "excluded_rdc_observations": RDC_COUNT,
        "retained_frames": len(derived),
        "source": asdict(identity(source)),
        "derived": asdict(identity(destination)),
    }


class Measurement(TypedDict):
    model: str
    source_line: int
    distance: float
    lower: str
    upper: str
    violation: float


def geometry(coordinates: Path, shifts: Path, records: tuple[Restraint, ...]) -> dict:
    """Resolve each shift/selection in every model and report raw distances."""
    links = correspondence(shifts, coordinates)
    require(
        condition=not links["errors"] and not links["unresolved_atom_names"], message="Molecular correspondence failed"
    )
    require(
        condition=links["shift_observations"] == SHIFT_COUNT and links["sequence_components"] == RESIDUE_COUNT,
        message="Changed molecule",
    )
    atoms = coordinate_categories(coordinates)["atom_site"]
    models = sorted({row["pdbx_pdb_model_num"] for row in atoms}, key=int)
    require(condition=models == [str(n) for n in range(1, MODEL_COUNT + 1)], message="Expected all 20 models")
    index = {(r["pdbx_pdb_model_num"], r["label_asym_id"], r["label_seq_id"], r["label_atom_id"]): r for r in atoms}
    require(condition=len(index) == len(atoms), message="Nonunique coordinate atom identity")
    shifts_rows = star_categories(shifts)["atom_chem_shift"]
    measurements: list[Measurement] = []
    for model in models:
        for row in shifts_rows:
            atom = index.get((model, "A", row["comp_index_id"], row["atom_id"]))
            require(
                condition=atom is not None and atom["label_comp_id"] == row["comp_id"],
                message="Shift atom absent from a model",
            )
        for record in records:
            first = index.get((model, "A", record.oxygen_residue, "O"))
            # CNS HN is the backbone N-attached proton, named H in this CIF.
            second = index.get((model, "A", record.nitrogen_residue, "H" if record.nitrogen_atom == "HN" else "N"))
            require(condition=first is not None and second is not None, message="Restraint atom absent from a model")
            if first is not None and second is not None:
                distance = math.dist(
                    [float(first[f"cartn_{axis}"]) for axis in "xyz"],
                    [float(second[f"cartn_{axis}"]) for axis in "xyz"],
                )
                require(condition=math.isfinite(distance), message="Nonfinite coordinate distance")
                violation = max(float(record.lower) - distance, distance - float(record.upper), 0.0)
                measurements.append({
                    "model": model,
                    "source_line": record.source_line,
                    "distance": distance,
                    "lower": str(record.lower),
                    "upper": str(record.upper),
                    "violation": violation,
                })
    violations = [row["violation"] for row in measurements]
    return {
        "models": len(models),
        "atoms": len(atoms),
        "shifts": SHIFT_COUNT,
        "restraints": len(records),
        "measurements": measurements,
        "raw_violations": sum(v > 0 for v in violations),
        "reported_small_0.1_to_0.2": sum(SMALL_LIMIT <= v <= MEDIUM_LIMIT for v in violations),
        "reported_medium_above_0.2_to_0.5": sum(MEDIUM_LIMIT < v <= LARGE_LIMIT for v in violations),
        "reported_large_above_0.5": sum(v > LARGE_LIMIT for v in violations),
        "max_violation": max(violations),
        "full_deposition_qualified": False,
        "unchecked": [
            "full CNS potential and force constants",
            "remaining parent restraint categories",
            "full dictionary validation",
            "experimental correctness of shifts/coordinates",
        ],
    }


def preservation(source: Path, output: Path) -> dict:
    """Compare all supplied shift fields, retaining author labels and nulls."""
    before = star_categories(source)["atom_chem_shift"]
    after = star_categories(output)["atom_chem_shift"]
    keys = ("entity_assembly_id", "entity_id", "comp_index_id", "comp_id", "atom_id", "assigned_chem_shift_list_id")

    def indexed(rows: tuple[dict[str, str], ...]) -> dict[tuple[str, ...], dict[str, str]]:
        result = {tuple(row[key] for key in keys): row for row in rows}
        require(condition=len(result) == len(rows), message="Nonunique shift identity")
        return result

    left, right = indexed(before), indexed(after)
    require(condition=left.keys() == right.keys(), message="Missing or additional shift observations")
    changes = []
    for key, row in left.items():
        for field, value in row.items():
            if field in {"id", "entry_id"}:
                continue  # Row/entry identifiers are explicitly mapped, not molecular facts.
            observed = right[key].get(field, ".")
            if field == "auth_asym_id" and value == "." and observed == "A":
                continue  # Unique, independently verified chain correspondence.
            if observed != value:
                changes.append({"source_id": row["id"], "field": field, "source": value, "output": observed})
    return {
        "pass": not changes,
        "changes": changes,
        "observations": len(before),
        "row_id_mapping": [{"source": row["id"], "output": right[key]["id"]} for key, row in left.items()],
        "derived_chain": "A",
        "nullable_column_rule": "Only absent source '.' values may be omitted",
    }


def constraint_preservation(records: tuple[Restraint, ...], output: Path, coordinates: Path) -> dict:
    """Check direct pairs, original CNS names, multiplicity, bounds and weight."""
    sequence = {r["num"]: r["mon_id"] for r in coordinate_categories(coordinates)["entity_poly_seq"]}
    expected = Counter(
        (
            r.oxygen_residue,
            sequence[r.oxygen_residue],
            "O",
            r.nitrogen_residue,
            sequence[r.nitrogen_residue],
            "H" if r.nitrogen_atom == "HN" else "N",
            r.nitrogen_atom,
            r.target,
            r.lower,
            r.upper,
            Decimal(1),
        )
        for r in records
    )
    rows = star_categories(output).get("gen_dist_constraint", ())
    observed = Counter(
        (
            r["comp_index_id_1"],
            r["comp_id_1"],
            r["atom_id_1"],
            r["comp_index_id_2"],
            r["comp_id_2"],
            r["atom_id_2"],
            r["auth_atom_name_2"],
            Decimal(r["target_val"]),
            Decimal(r["distance_lower_bound_val"]),
            Decimal(r["distance_upper_bound_val"]),
            Decimal(r["weight"]),
        )
        for r in rows
    )
    simple = all(
        all(
            r[field] == "1"
            for field in (
                "entity_assembly_id_1",
                "entity_assembly_id_2",
                "entity_id_1",
                "entity_id_2",
                "gen_dist_constraint_list_id",
            )
        )
        and all(r[field] == "." for field in ("combination_id", "member_id", "member_logic_code"))
        and r["auth_asym_id_1"] == r["auth_asym_id_2"] == "A"
        and all(
            r[f"auth_seq_id_{side}"] == r[f"comp_index_id_{side}"]
            and r[f"auth_comp_id_{side}"] == r[f"comp_id_{side}"]
            and r[f"auth_atom_id_{side}"] == r[f"atom_id_{side}"]
            for side in (1, 2)
        )
        and r["auth_atom_name_1"] == "O"
        for r in rows
    )
    return {
        "pass": expected == observed and simple,
        "expected": sum(expected.values()),
        "observed": sum(observed.values()),
        "scope": "direct pairs, CNS HN/H map, bounds, targets, unit weight",
    }


def coordinate_preservation(source: Path, output: Path) -> dict:
    """Retain every atom_site field and every model, independently of row order."""
    before = coordinate_categories(source)["atom_site"]
    after = coordinate_categories(output)["atom_site"]

    def facts(rows):
        return Counter(tuple(sorted(row.items())) for row in rows)

    return {
        "pass": facts(before) == facts(after),
        "source_atoms": len(before),
        "output_atoms": len(after),
        "scope": "All atom_site fields, including model IDs, coordinates, occupancy and B factors",
    }


def prepare(root: Path, out: Path) -> dict:
    """Build a separately named subset candidate, leaving the official set frozen."""
    require(condition=not out.exists(), message="Use a fresh output directory to preserve previous evidence")
    verify_sources(root)
    out.mkdir(parents=True)
    view = out / "shift-view.str"
    derivation = shift_view(root / "bmr17484_3.str", view)
    text = "".join((root / "2l9r.mr").read_text().splitlines(keepends=True)[FIRST_LINE - 1 : LAST_LINE])
    records = restraints(text)
    report = geometry(root / "2l9r.cif", view, records)
    assemble(
        out,
        "matched-2l9r-hbonds",
        [
            Input("coordinates", "co-cif", "2l9r.cif", root / "2l9r.cif"),
            Input("chemical_shifts", "nm-shi", "shift-view.str", view),
            Input("restraints", "nm-res-cns", "hbonds.tbl", contents=text),
        ],
        category="matched-source-subset",
        formats=["nmr-star", "cns"],
        claims=["Matched direct-atom Hbond subset"],
        evidence="archival-source-candidate",
        generated_reference=False,
    )
    result = {
        "schema_version": 1,
        "derivation": derivation,
        "source_geometry": report,
        "restraints": [asdict(record) for record in records],
        "full_deposition_qualified": False,
    }
    (out / "source-audit.json").write_text(json.dumps(result, default=str, indent=2, sort_keys=True) + "\n")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--result-star", type=Path)
    parser.add_argument("--result-cif", type=Path)
    args = parser.parse_args()
    require(condition=bool(args.result_star) == bool(args.result_cif), message="Both output artifacts are required")
    result = prepare(args.source, args.out)
    if args.result_star and args.result_cif:
        packet = args.out / "matched-2l9r-hbonds/files"
        shift_result = preservation(args.out / "shift-view.str", args.result_star)
        restraint_result = constraint_preservation(
            restraints((packet / "02_hbonds.tbl").read_text(encoding="utf-8")),
            args.result_star,
            args.source / "2l9r.cif",
        )
        coordinate_result = coordinate_preservation(args.source / "2l9r.cif", args.result_cif)
        comparisons = {
            "shifts": shift_result,
            "restraints": restraint_result,
            "coordinates": coordinate_result,
            "output_identities": [asdict(identity(args.result_star)), asdict(identity(args.result_cif))],
            "full_deposition_qualified": False,
            "native_execution_attested": False,
            "scope": "Independent artifact comparison; native evidence and warning dispositions are separate",
        }
        (args.out / "preservation.json").write_text(
            json.dumps(comparisons, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        summary = {key: value for key, value in comparisons.items() if key != "shifts"}
        summary["shifts"] = {key: value for key, value in shift_result.items() if key != "row_id_mapping"}
        print(json.dumps(summary, indent=2))
        return int(not all((shift_result["pass"], restraint_result["pass"], coordinate_result["pass"])))
    print(
        json.dumps({key: value for key, value in result["source_geometry"].items() if key != "measurements"}, indent=2)
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
