"""Independent, bounded BIOSYM geometry observations, with unresolved semantics explicit.

Numeric field layouts follow the separately maintained Wattos Discover grammar.
Backbone/prochiral names follow the BMRB atom-nomenclature reference. Wildcard
averaging, force functions and chirality are not guessed or certified here.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path

import gemmi

from bmrb_extract_evaluation.matched_bundle import coordinate_categories, molecular_index, star_categories

GRAMMAR_REFERENCE = "https://github.com/bmrb-io/wattos/blob/a0f81655796df5a9d1961fee4ee924cef0d4e2ac/wattos/src/Wattos/Converters/Discover/DiscoverParserAll.jj"
NOMENCLATURE_REFERENCE = "https://bmrb.io/ref_info/atom_nom.tbl"
BACKBONE_REFERENCE = "https://bmrb.io/standards/iupac.pdf"
FULL_TURN = 360.0
NOMENCLATURE_MIN_FIELDS = 4
TORSION_EXTENDED_WIDTH = 7
DISTANCE_WIDTHS = frozenset({2, 3, 5, 6, 7})
TORSION_WIDTHS = frozenset({2, 5, 7})
SELECTOR = re.compile(r"(?P<system>\d+):(?P<component>[A-Z0-9+]+)_(?P<sequence>-?\d+):(?P<atom>[A-Z0-9*]+)")


@dataclass(frozen=True)
class Selection:
    system: str
    component: str
    sequence: str
    atom: str


@dataclass(frozen=True)
class Record:
    section: str
    line: int
    selectors: tuple[Selection, ...]
    parameters: tuple[str, ...]


def parse_records(path: Path) -> tuple[Record, ...]:
    """Retain all numeric fields, source locations and section distinctions."""
    text = path.read_text(encoding="utf-8")
    header = text.splitlines()[0] if text else ""
    if header.strip() != "!BIOSYM restraint 1":
        msg = "Expected BIOSYM restraint 1 header"
        raise ValueError(msg)
    records = []
    section = ""
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.split("!", 1)[0].strip()
        if not line:
            continue
        if line.startswith("#"):
            section = line[1:].casefold()
            continue
        if section not in {"distance", "noe_distance", "nmr_dihedral", "chiral", "mixing_times"}:
            msg = f"Unsupported BIOSYM section at line {number}: {section}"
            raise ValueError(msg)
        fields = line.split()
        atom_count = {"distance": 2, "noe_distance": 2, "nmr_dihedral": 4, "chiral": 1, "mixing_times": 0}[section]
        selected = []
        for atom in fields[:atom_count]:
            match = SELECTOR.fullmatch(atom)
            if match is None:
                msg = f"Invalid atom selector at line {number}: {atom}"
                raise ValueError(msg)
            selected.append(Selection(**match.groupdict()))
        parameters = tuple(fields[atom_count:])
        _validate_fields(section, number, selected, parameters)
        records.append(Record(section, number, tuple(selected), parameters))
    return tuple(records)


def _validate_fields(section: str, line: int, selected: list[Selection], parameters: tuple[str, ...]) -> None:
    if section == "chiral":
        valid = len(selected) == 1 and parameters in {("S",), ("R",)}
    elif section == "mixing_times":
        valid = len(parameters) == 1
    else:
        widths = TORSION_WIDTHS if section == "nmr_dihedral" else DISTANCE_WIDTHS
        valid = len(parameters) in widths
    if not valid:
        msg = f"Unsupported {section} record width or symbol at line {line}"
        raise ValueError(msg)
    if section != "chiral" and not all(math.isfinite(float(value)) for value in parameters):
        msg = f"Nonfinite {section} value at line {line}"
        raise ValueError(msg)


def nomenclature_aliases(path: Path) -> dict[tuple[str, str], str]:
    """Use BMRB stereochemical correlations, retaining residue-specific differences."""
    aliases = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("#") or not line.strip():
            continue
        fields = line.split("\t")
        if len(fields) < NOMENCLATURE_MIN_FIELDS:
            msg = "Malformed atom-nomenclature reference"
            raise ValueError(msg)
        letter, canonical, stereo = fields[0], fields[2], fields[3]
        if stereo not in {"pro-R", "pro-S"}:
            continue
        component = gemmi.expand_one_letter(letter, gemmi.ResidueKind.AA)
        if not component:
            continue
        prefix = re.sub(r"[23]$", "", canonical)
        key = (component, prefix + stereo[-1])
        if key in aliases:
            msg = f"Ambiguous stereochemical alias in reference: {key}"
            raise ValueError(msg)
        aliases[key] = canonical
    return aliases


def angular_violation(angle: float, lower: float, upper: float) -> float:
    """Distance in degrees to a directed circular interval, including the -180 seam."""
    if not all(math.isfinite(value) for value in (angle, lower, upper)):
        msg = "Nonfinite angle or torsion bound"
        raise ValueError(msg)
    if abs(upper - lower) >= FULL_TURN:
        return 0.0
    width = (upper - lower) % FULL_TURN
    offset = (angle - lower) % FULL_TURN
    return 0.0 if offset <= width else min(offset - width, FULL_TURN - offset)


def _position(
    selection: Selection,
    assemblies: dict[str, tuple[str, str | None]],
    positions: dict[tuple[str, str, str, str], gemmi.Position],
    aliases: dict[tuple[str, str], str],
) -> gemmi.Position | None:
    if "*" in selection.atom:
        return None
    _, chain = assemblies.get(selection.system, (None, None))
    # HN is the documented protein backbone amide-hydrogen name, not a wildcard.
    atom = "H" if selection.atom == "HN" else aliases.get((selection.component, selection.atom), selection.atom)
    return positions.get((chain or "", selection.sequence, selection.component, atom))


def geometry_record(record: Record, positions: tuple[gemmi.Position | None, ...]) -> dict:
    """Observe supported geometry; unresolved groups never acquire a pass status."""
    result = asdict(record)
    if record.section not in {"distance", "noe_distance", "nmr_dihedral"}:
        return {**result, "status": "unverified", "reason": "Chirality or mixing-time semantics not evaluated"}
    if any(position is None for position in positions):
        return {**result, "status": "unverified", "reason": "Unresolved atom or wildcard/averaging semantics"}
    atoms = tuple(position for position in positions if position is not None)
    if record.section == "nmr_dihedral":
        lower, upper = map(
            float, record.parameters[-2:] if len(record.parameters) == TORSION_EXTENDED_WIDTH else record.parameters[:2]
        )
        first, second, third, fourth = atoms
        axis = third - second
        if (first - second).cross(axis).length() == 0 or axis.cross(fourth - third).length() == 0:
            msg = f"Degenerate torsion geometry at line {record.line}"
            raise ValueError(msg)
        measured = math.degrees(gemmi.calculate_dihedral(first, second, third, fourth))
        violation = angular_violation(measured, lower, upper)
        units = "degree"
    else:
        lower, upper = map(float, record.parameters[:2])
        if lower > upper:
            msg = f"Reversed distance bounds at line {record.line}"
            raise ValueError(msg)
        measured = atoms[0].dist(atoms[1])
        violation = max(lower - measured, measured - upper, 0.0)
        units = "angstrom"
    return {
        **result,
        "status": "within_bounds" if violation == 0 else "violation",
        "lower": lower,
        "upper": upper,
        "measured": measured,
        "violation": violation,
        "units": units,
    }


def audit(shifts: Path, coordinates: Path, restraints: Path, nomenclature: Path) -> dict:
    """Audit one-chain/model input without converter code or inferred tolerances."""
    cif = coordinate_categories(coordinates)
    models = {row["pdbx_pdb_model_num"] for row in cif["atom_site"]}
    if len(models) != 1 or any(not model.isdigit() or int(model) < 1 for model in models):
        msg = "BIOSYM geometry profile requires one explicit model"
        raise ValueError(msg)
    index, errors = molecular_index(star_categories(shifts), cif)
    if errors:
        msg = f"Molecular correspondence failed: {errors}"
        raise ValueError(msg)
    positions = {}
    for row in cif["atom_site"]:
        key = (row["label_asym_id"], row["label_seq_id"], row["label_comp_id"], row["label_atom_id"])
        if key in positions:
            msg = f"Coordinate atom is ambiguous: {key}"
            raise ValueError(msg)
        xyz = (float(row["cartn_x"]), float(row["cartn_y"]), float(row["cartn_z"]))
        if not all(math.isfinite(value) for value in xyz):
            msg = f"Nonfinite coordinate position: {key}"
            raise ValueError(msg)
        positions[key] = gemmi.Position(*xyz)
    aliases = nomenclature_aliases(nomenclature)
    records = parse_records(restraints)
    observations = [
        geometry_record(record, tuple(_position(s, index.assemblies, positions, aliases) for s in record.selectors))
        for record in records
    ]
    return {
        "sources": {
            name: hashlib.sha256(path.read_bytes()).hexdigest()
            for name, path in (
                ("shifts", shifts),
                ("coordinates", coordinates),
                ("restraints", restraints),
                ("nomenclature", nomenclature),
            )
        },
        "references": [GRAMMAR_REFERENCE, NOMENCLATURE_REFERENCE, BACKBONE_REFERENCE],
        "record_counts": dict(Counter(record.section for record in records)),
        "observation_counts": dict(Counter(row["status"] for row in observations)),
        "observations": observations,
        "qualified": False,
        "unchecked": [
            "wildcard membership and producer averaging",
            "force functions and weights",
            "absolute chirality",
            "coordinate chemistry and experimental fit",
            "source/output preservation",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("shifts", "coordinates", "restraints", "nomenclature", "report"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    result = audit(args.shifts, args.coordinates, args.restraints, args.nomenclature)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result["observation_counts"], sort_keys=True))
    return 1  # This bounded profile never certifies full qualification.


if __name__ == "__main__":
    raise SystemExit(main())
