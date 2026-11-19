"""Compare retained dossier runs and selected source/output scientific invariants."""

import argparse
import json
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

from compare import normalize

from bmrb_extract_evaluation import matched_cns
from bmrb_extract_evaluation.packet_semantics import _tables

ROOT = Path(__file__).resolve().parents[1]
OBSERVATIONS = {
    "atom_chem_shift",
    "gen_dist_constraint",
    "torsion_angle_constraint",
    "rdc_constraint",
    "nef_sequence",
    "nef_chemical_shift",
    "nef_distance_restraint",
    "nef_dihedral_restraint",
    "nef_rdc_restraint",
    "nef_peak",
    "peak_row_format",
    "spectral_peak",
    "peak_char",
    "peak_general_char",
    "assigned_peak_chem_shift",
}


def read(path):
    return json.loads(path.read_text())


def records(path):
    rows = defaultdict(list)
    for table in _tables([path]):
        if table.category in OBSERVATIONS:
            rows[table.category].extend(table.rows)
    return rows


def inventory(rows):
    return {key: len(value) for key, value in sorted(rows.items())}


def representation_groups(rows):
    """Keep each union of members, ordered endpoint facts and the member logic."""
    groups = defaultdict(list)
    locators = defaultdict(list)
    for row in rows:
        key = (row["gen_dist_constraint_list_id"], row["id"])
        payload = {
            field: value
            for field, value in row.items()
            if field
            not in {
                "entry_id",
                "index_id",
                "id",
                "gen_dist_constraint_list_id",
            }
        }
        groups[key].append(normalize("gen_dist_constraint", payload))
        locators[key].append(row["index_id"])
    return {key: (tuple(sorted(observations)), locators[key]) for key, observations in groups.items()}


def grouped_matches(source, output):
    left = representation_groups(source)
    right = representation_groups(output)
    buckets = defaultdict(list)
    for key, (observations, members) in reversed(list(right.items())):
        buckets[observations].append((key, members))
    pairs, unmatched = [], []
    for key, (observations, members) in left.items():
        if buckets[observations]:
            right_key, right_members = buckets[observations].pop()
            pairs.append({
                "source_list_and_id": key,
                "source_member_indices": members,
                "output_list_and_id": right_key,
                "output_member_indices": right_members,
            })
        else:
            unmatched.append({"source_list_and_id": key, "source_member_indices": members})
    return {
        "source_groups": len(left),
        "output_groups": len(right),
        "exact_matched_groups": len(pairs),
        "mapped_groups": pairs,
        "unmatched_source_groups": unmatched,
        "unmatched_output_group_ids": [key for group in buckets.values() for key, _ in group],
        "scope": "Exact grouped member representation after entry/list/record ID mapping, including bounds and logical codes.",
    }


def run_record(directory):
    manifests = sorted(directory.glob("*/manifest.json"))
    if not manifests:
        return {"execution": "not_submitted", "retrieval": "awaiting_submission"}, {}
    conversions = [path for path in manifests if read(path)["conversion_id"] is not None]
    if len(conversions) > 1:
        raise ValueError(f"Select a single conversion attempt in {directory}")
    selected = conversions[0] if conversions else manifests[-1]
    manifest = read(selected)
    attempt = selected.parent
    recovered = attempt / "diagnostics/recovered-observation.json"
    observed = read(recovered if recovered.exists() else attempt / "diagnostics/observation.json")
    artifacts = {}
    for item in manifest["files"]:
        path = attempt / item["path"]
        if item["role"] == "nmr_data":
            artifacts[path.suffix] = path
        elif item["role"] == "model":
            artifacts.setdefault(".cif", path)
    return {
        "conversion_id": manifest["conversion_id"],
        "execution": observed.get("execution_status", "unknown"),
        "validation": observed.get("validation_status", "unknown"),
        "retrieval": manifest["retrieval_status"],
        "tasks": [
            {k: task.get(k) for k in ("task", "status", "report_status")} for task in observed.get("diagnostics", [])
        ],
        "manifest": str(selected.relative_to(directory.parent.parent)),
        "submitted_bundle": observed.get("input_bundle"),
        "other_attempts": [str(path.relative_to(directory.parent.parent)) for path in manifests if path != selected],
        "scientific_artifacts": {
            name: {
                "path": str(path.relative_to(directory.parent.parent)),
                "observations": inventory(records(path)) if name != ".cif" else None,
            }
            for name, path in sorted(artifacts.items())
        },
    }, artifacts


def compare_pipp_peak_values(source, output):
    lines = source.read_text().splitlines()
    columns = next(line.split()[1:] for line in lines if line.lstrip().startswith("VARS "))
    indices = [columns.index(name) for name in ("X", "Y", "Z", "Intensity")]
    before = Counter(
        tuple(Decimal(fields[i]) for i in indices)
        for line in lines
        if line.lstrip()[:1].isdigit()
        for fields in [line.split(maxsplit=max(indices) + 1)]
    )
    flat = output["peak_row_format"]
    heights = output["peak_general_char"]
    target_fields = ("position_1", "position_2", "position_3", "height")
    after = Counter(
        tuple(Decimal(row[k]) for k in target_fields)
        for row in flat
        if all(row.get(k) not in {None, ".", "?"} for k in target_fields)
    )
    dimensions = {
        (row["spectral_peak_list_id"], row["peak_id"], row["spectral_dim_id"]): row["chem_shift_val"]
        for row in output["peak_char"]
    }
    for row in heights:
        if row["measurement_method"] != "height":
            continue
        axis_values = [dimensions.get((row["spectral_peak_list_id"], row["peak_id"], str(axis))) for axis in (1, 2, 3)]
        values = [*axis_values, row["intensity_val"]]
        if all(value not in {None, ".", "?"} for value in values):
            after[tuple(Decimal(value) for value in values)] += 1
    return {
        "source": source.name,
        "source_numeric_peak_rows": before.total(),
        "output_peak_rows": len(flat) + len(heights),
        "star_peak_layout": "split" if heights else "row format",
        "matching_ordered_positions_and_signed_height": (before & after).total(),
        "scope": "Exact-decimal 3D ppm and signed source intensity to STAR height, retaining multiplicity.",
    }


def source_output(case, artifacts):
    comparison = {}
    inputs = case / "inputs"
    source_nmr = next(iter(sorted(inputs.glob("*.nef"))), None) or next(iter(sorted(inputs.glob("*.str"))), None)
    primary = artifacts.get(".str") or artifacts.get(".nef")
    if source_nmr and primary:
        source, output = records(source_nmr), records(primary)
        comparison = {
            "source_file": source_nmr.name,
            "output_file": primary.name,
            "source_observations": inventory(source),
            "output_observations": inventory(output),
            "scope": "Counts are representation-dependent. Row or group comparisons below carry the qualified scope.",
        }
        if case.name == "nef-1pqx" and primary.suffix == ".str":
            aliases = {
                "nef_chemical_shift": "atom_chem_shift",
                "nef_distance_restraint": "gen_dist_constraint",
                "nef_dihedral_restraint": "torsion_angle_constraint",
            }
            comparison["missing_regression_categories"] = {
                key: len(source[key])
                for key, alias in aliases.items()
                if source.get(key) and not (output.get(key) or output.get(alias))
            }
        elif case.name == "star-6r28" and primary.suffix == ".str":
            comparison["distance_groups"] = grouped_matches(
                source["gen_dist_constraint"], output["gen_dist_constraint"]
            )
            numeric_shifts = (
                "entity_assembly_id",
                "comp_index_id",
                "comp_id",
                "atom_id",
                "val",
                "val_err",
                "ambiguity_code",
            )

            def counts(rows):
                return Counter(
                    normalize("atom_chem_shift", {key: row.get(key, ".") for key in numeric_shifts})
                    for row in rows["atom_chem_shift"]
                )

            comparison["matching_scoped_shift_records"] = sum((counts(source) & counts(output)).values())
        elif case.name.startswith("pipp-"):
            peak_file = next(inputs.glob("*.PCK"))
            comparison["native_peak_table"] = compare_pipp_peak_values(peak_file, output)
        elif case.name == "pales-unmatched":
            table = inputs / "ubiquitin_rdc.tbl"
            comparison["intentional_mismatch_rdc_inventory"] = {
                "source_rows": sum(line.lstrip()[:1].isdigit() for line in table.read_text().splitlines()),
                "output_rows": len(output["rdc_constraint"]),
            }
        elif case.name == "cns-2l9r" and primary.suffix == ".str":
            model = inputs / "00_2l9r.cif"
            checks = {
                "shifts": lambda: matched_cns.preservation(source_nmr, primary),
                "distance_groups": lambda: matched_cns.constraint_preservation(
                    matched_cns.restraints((inputs / "02_hbonds.tbl").read_text()),
                    primary,
                    model,
                ),
            }
            if ".cif" in artifacts:
                checks["coordinates"] = lambda: matched_cns.coordinate_preservation(model, artifacts[".cif"])
            for method, check in checks.items():
                try:
                    comparison[method] = check()
                except (ValueError, KeyError) as exc:
                    comparison[method] = {"pass": False, "reason": str(exc)}
    return comparison


def compare_case(case):
    pdata, pdbj = run_record(case / "outputs/pdbj")
    bdata, bmrb = run_record(case / "outputs/bmrb")
    op = {"pdbj": pdata, "bmrb": bdata}
    if any(run["execution"] == "not_submitted" for run in op.values()):
        outcome = "case_not_run_on_both_hosts"
    elif pdata["execution"] == bdata["execution"]:
        outcome = "same_terminal_status"
    else:
        outcome = "different_terminal_status"
    same_representation = sorted({".str", ".nef"} & pdbj.keys() & bmrb.keys())
    return {
        "case": case.name,
        "service_outcomes": op,
        "operational_comparison": outcome,
        "paired_identical_inputs": pdata["submitted_bundle"] == bdata["submitted_bundle"]
        if pdata.get("submitted_bundle") and bdata.get("submitted_bundle")
        else None,
        "scientific_parity": "requires_record_comparison" if same_representation else "not_comparable",
        "paired_nmr_representations": same_representation,
        "source_to_pdbj": source_output(case, pdbj),
        "source_to_bmrb": source_output(case, bmrb),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case")
    args = parser.parse_args()
    directory = ROOT / "cases" / args.case
    if not directory.is_dir() or directory.parent != ROOT / "cases":
        parser.error("Unknown case")
    print(json.dumps(compare_case(directory), indent=2, sort_keys=True, ensure_ascii=False))


if __name__ == "__main__":
    main()
