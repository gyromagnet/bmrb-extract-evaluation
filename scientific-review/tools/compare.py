"""Compare supplied local STAR/NEF artifacts without contacting either service."""

import argparse
import json
import re
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path

from bmrb_extract_evaluation.corpus_shift_preservation import compare_shifts
from bmrb_extract_evaluation.shift_profile import frames

# Explicit fields with the same units within one format. STAR and NEF use
# different keys and semantics, so they get separate reports.
NUMERIC = {
    "atom_chem_shift": {"val", "val_err"},
    "gen_dist_constraint": {
        "target_val",
        "target_val_uncertainty",
        "distance_val",
        "distance_lower_bound_val",
        "distance_upper_bound_val",
        "lower_linear_limit",
        "upper_linear_limit",
        "weight",
    },
    "nef_chemical_shift": {"value", "value_uncertainty"},
    "nef_distance_restraint": {"target_value", "target_value_uncertainty", "lower_limit", "upper_limit", "weight"},
    "nef_dihedral_restraint": {"target_value", "target_value_uncertainty", "lower_limit", "upper_limit", "weight"},
}


def normalize(category, values):
    record = {}
    for tag, value in values.items():
        if tag in NUMERIC.get(category, ()) and value not in {".", "?"}:
            try:
                decimal = Decimal(value)
                if decimal.is_finite():
                    value = "0" if decimal == 0 else format(decimal.normalize(), "f")
            except InvalidOperation:
                pass
        record[tag] = value
    return tuple(sorted(record.items()))


def inventory(path):
    result = defaultdict(list)
    for frame in frames(path):
        for category, table in frame.loops.items():
            for index, row in enumerate(table.rows, 1):
                result[(frame.name, category)].append((index, row))
    return result


def align_records(category, left, right):
    candidates = defaultdict(list)
    for index, row in reversed(right):
        candidates[normalize(category, row)].append((index, row))
    matches, missing = [], []
    for index, row in left:
        key = normalize(category, row)
        if not candidates[key]:
            missing.append({"source_loop_row": index, "data": row})
            continue
        output_index, output_row = candidates[key].pop()
        matches.append({
            "source_loop_row": index,
            "output_loop_row": output_index,
            "numeric_spelling_changed": sorted(k for k, value in row.items() if output_row[k] != value),
        })
    extra = [{"output_loop_row": index, "data": row} for group in candidates.values() for index, row in group]
    return matches, missing, sorted(extra, key=lambda item: item["output_loop_row"])


def comparison(source, output):
    before, after = inventory(source), inventory(output)
    structure = []
    for frame, category in sorted(before.keys() | after.keys()):
        left, right = before[frame, category], after[frame, category]
        item = {
            "frame": frame,
            "category": category,
            "source_rows": len(left),
            "output_rows": len(right),
        }
        if category in NUMERIC:
            matched, missing, extra = align_records(category, left, right)
            item.update({"matched_records": matched, "unmatched_source": missing, "unmatched_output": extra})
        structure.append(item)
    source_shifts = source.read_text()
    output_shifts = output.read_text()
    strict_shifts = None
    if re.search(r"(?im)^\s*_Atom_chem_shift\.Val\b", source_shifts) and re.search(
        r"(?im)^\s*_Atom_chem_shift\.Val\b", output_shifts
    ):
        strict_shifts = compare_shifts(source_shifts, output_shifts)
    return {
        "source": str(source),
        "output": str(output),
        "frame_loops": structure,
        "star_shift_oracle": strict_shifts,
        "scope": "Within-format frame-scoped multiset matching with exact decimals and original null markers. "
        "Identifiers and atom names are preserved. Renumbering, cross-format mappings, grouping, "
        "frame metadata and exhaustive scientific equivalence require separate review.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    print(json.dumps(comparison(args.source, args.output), indent=2))
