"""Check the specific 6NOM topology controls and their shared distance intervals."""

import argparse
import json
import re
from decimal import Decimal
from pathlib import Path


def section(path, name):
    active = False
    for line, raw in enumerate(path.read_text().splitlines(), 1):
        record = raw.split(";", 1)[0].strip()
        if record.startswith("["):
            active = record.strip("[] ").strip() == name
        elif active and record:
            yield line, record.split()


def amber_parameters(path, field, width):
    text = path.read_text()
    match = re.search(rf"(?m)^%FLAG {field}\s*\n%FORMAT[^\n]+\n([^%]+)", text)
    if not match:
        raise ValueError(f"Missing AMBER parameter {field}")
    return [
        line[i : i + width].strip()
        for line in match.group(1).splitlines()
        for i in range(0, len(line), width)
        if line[i : i + width].strip()
    ]


def amber_atoms(path):
    names = amber_parameters(path, "ATOM_NAME", 4)
    labels = amber_parameters(path, "RESIDUE_LABEL", 4)
    first = [int(i) for i in amber_parameters(path, "RESIDUE_POINTER", 8)]
    if not first or first[0] != 1 or sorted(set(first)) != first or first[-1] > len(names):
        raise ValueError("Invalid AMBER residue pointers")
    return {
        i: (str(r), label, names[i - 1])
        for r, (begin, end, label) in enumerate(zip(first, [*first[1:], len(names) + 1], labels, strict=True), 1)
        for i in range(begin, end)
    }


def intervals(path, amber):
    if amber:
        for line, raw in enumerate(path.read_text().splitlines(), 1):
            if not raw.strip():
                continue
            match = re.fullmatch(
                r"\s*&rst iat=(\d+),(\d+), r1=[\d.]+, r2=([\d.]+), "
                r"r3=([\d.]+), r4=([\d.]+), rk2=([\d.]+), rk3=([\d.]+), /\s*",
                raw,
            )
            if not match:
                raise ValueError(f"Unexpected AMBER control record at {line}")
            a, b, low, high, plateau, _, _ = match.groups()
            yield line, int(a), int(b), (Decimal(low), Decimal(high), Decimal(plateau))
    else:
        for line, values in section(path, "distance_restraints"):
            a, b, _, _, _, low, high, plateau, _ = values
            yield line, int(a), int(b), tuple(Decimal(i) * 10 for i in (low, high, plateau))


def audit(topology, restraint, coordinate_atoms, amber):
    if amber:
        atoms = amber_atoms(topology)
    else:
        rows = [(int(i), (res, label, atom)) for _, (i, _, res, label, atom, *_) in section(topology, "atoms")]
        atoms = dict(rows)
        if len(rows) != len(atoms):
            raise ValueError("Duplicate GROMACS topology indices")
    if sorted(atoms) != list(range(1, len(atoms) + 1)) or not atoms:
        raise ValueError("Topology indices are absent or noncontiguous")
    rows = list(intervals(restraint, amber))
    return {
        "atom_indices": len(atoms),
        "restraint_rows": len(rows),
        "out_of_range_indices": [[line, a, b] for line, a, b, _ in rows if a not in atoms or b not in atoms],
        "unresolved_literal_coordinate_names": [
            [index, *key] for index, key in sorted(atoms.items()) if key not in coordinate_atoms
        ],
        "invalid_intervals": [line for line, _, _, bounds in rows if sorted(bounds) != list(bounds)],
        "scope": "Generated mapping. Raw topology labels are used without guessing forcefield aliases or atom order.",
    }


def compare(amber_topology, amber_restraint, gromacs_topology, gromacs_restraint):
    amber_map = amber_atoms(amber_topology)
    gro_map = {int(i): (res, label, atom) for _, (i, _, res, label, atom, *_) in section(gromacs_topology, "atoms")}
    left, right = list(intervals(amber_restraint, True)), list(intervals(gromacs_restraint, False))
    differences = []
    for arow, grow in zip(left, right):
        aline, a1, a2, abounds = arow
        gline, g1, g2, gbounds = grow
        if ((a1, a2), abounds) != ((g1, g2), gbounds):
            differences.append([aline, gline, [a1, a2], [g1, g2], list(map(str, abounds)), list(map(str, gbounds))])
    return {
        "amber_rows": len(left),
        "gromacs_rows": len(right),
        "aligned_rows_examined": min(len(left), len(right)),
        "topology_name_differences": [
            [i, amber_map.get(i), gro_map.get(i)]
            for i in sorted(amber_map.keys() | gro_map.keys())
            if amber_map.get(i) != gro_map.get(i)
        ],
        "ordered_index_or_bound_differences": differences,
        "scope": "Source order for this derived pair only. Compared r2/r3/r4 to 10 × low/up1/up2 in Å. Force functions, weighting and averaging require review.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("amber_topology", "amber_restraint", "gromacs_topology", "gromacs_restraint"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(**vars(args)), indent=2))
