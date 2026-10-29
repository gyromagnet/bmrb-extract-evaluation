"""Build self-contained, provenance-auditable NMR Extract submission packets.

No remote submissions are performed. Requires the existing evaluation checkout;
optionally incorporates previously collected source-deposition packets. The
synthetic controls have curated reference identifiers, *not* experimental data.
A packet is not declared server-validated merely because its inputs exist.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from bmrb_extract_evaluation.official_set import load_contract, verified_index, write_index
from bmrb_extract_evaluation.packet_execution import run_packets

SYNTHETIC_SHIFT_COLUMNS = 13
MIN_SYNTHETIC_PPM = -10.0
MAX_SYNTHETIC_PPM = 300.0

SCHEMA_VERSION = 1


@dataclass(frozen=True)
class Format:
    label: str
    source: str
    upload_code: str
    purpose: str
    markers: tuple[str, ...] = ()
    caveat: str = ""


R = (
    Format("XPLOR-NIH", "restraints/xplor_nih/distance.tbl", "nm-res-xpl", "restraints", ("resid 12", "resid 24")),
    Format("CYANA", "restraints/cyana/upper.upl", "nm-res-cya", "restraints", ("12 ALA", "24 GLY")),
    Format("CNS", "restraints/cns/distance.tbl", "nm-res-cns", "restraints", ("resid 12", "resid 24")),
    Format(
        "AMBER",
        "restraints/amber/distance.rst",
        "nm-res-amb",
        "restraints",
        ("iat=1,2",),
        (
            "Numeric atom indices require a verified matching AMBER topology; "
            "this is an intake/conversion probe, not a validated physical rest"
            "raint."
        ),
    ),
    Format("ROSETTA", "restraints/rosetta/constraints.cst", "nm-res-ros", "restraints", ("AtomPair", "Dihedral")),
    Format("ARIA", "restraints/aria/ambiguous.assign", "nm-res-ari", "restraints", ("assign", "resid 12")),
    Format(
        "XPLOR-NIH/CNS",
        "restraints/cns/distance.tbl",
        "nm-res-xpl",
        "restraints",
        ("resid 12", "resid 24"),
        (
            "The same CNS/XPLOR-family input is submitted under the XPLOR sele"
            "ctor, testing selector interoperability; not a distinct file gram"
            "mar."
        ),
    ),
    Format(
        "TALOS",
        "restraints/talos/pred.tab",
        "nm-res-dyn",
        "restraints",
        ("VARS RESID",),
        "TALOS is a torsion-prediction table; acceptance as restraints is a server behavior to test.",
    ),
    Format(
        "PALES",
        "restraints/pales/rdc.tbl",
        "nm-res-dyn",
        "restraints",
        ("RESID_I", "DD"),
        "The existing backend maps PALES to nm-res-dyn; verify hosted reader selection.",
    ),
    Format("DYNAMO", "restraints/dynamo/noes.tab", "nm-res-dyn", "restraints", ("VARS", "INDEX")),
    Format(
        "GROMACS",
        "restraints/gromacs/distance.itp",
        "nm-res-gro",
        "restraints",
        ("distance_restraints",),
        "Numeric atom indices require a verified matching topology; no experimental consistency claim.",
    ),
    Format("SYBYL", "restraints/sybyl/restraints.txt", "nm-res-syb", "restraints", ("DISTANCE",)),
)
# Official reader obligations absent from the historical 12-label stress matrix.
# These are smoke candidates; independent grammar and atom correspondence remain unchecked.
OFFICIAL_EXTRA_RESTRAINTS = (
    Format("BIOSYM", "restraints/biosym/insight_ii.txt", "nm-res-bio", "restraints", ("NOE",)),
    Format(
        "CHARMM",
        "restraints/charmm/noe.str",
        "nm-res-cha",
        "restraints",
        ("ASSIGN SELE",),
        "Atom correspondence and any required topology remain independently unverified.",
    ),
    Format("ISD", "restraints/isd/distance.txt", "nm-res-isd", "restraints", ("12 ALA",)),
)

P = (
    Format("XEASY", "peaks/xeasy/noesy.peaks", "nm-pea-any", "peaks", ("8.120", "120.400")),
    Format("SPARKY", "peaks/sparky/peaks.list", "nm-pea-any", "peaks", ("8.120", "120.400")),
    Format("ARIA", "peaks/aria/peaks.xml", "nm-pea-any", "peaks", ("<peak ",)),
    Format("NMRVIEW", "peaks/nmrview/example.xpk", "nm-pea-any", "peaks", ("8.120", "120.400")),
    Format("PONDEROSA", "peaks/ponderosa/peaks.list", "nm-pea-any", "peaks", ("8.120", "120.400")),
    Format("NMRPIPE", "peaks/nmrpipe/peaks.tab", "nm-pea-any", "peaks", ("VARS", "8.120")),
    Format("CCPN", "peaks/ccpn/peaklist.txt", "nm-pea-any", "peaks", ("Position F1", "8.120")),
    Format("PIPP", "peaks/pipp/peaks.pck", "nm-pea-any", "peaks", ("8.120", "120.400")),
)
PEAK_SPECIFIC_CODES = {
    "XEASY": "nm-pea-xea",
    "SPARKY": "nm-pea-spa",
    "ARIA": "nm-pea-ari",
    "NMRVIEW": "nm-pea-vie",
    "PONDEROSA": "nm-pea-pon",
    "NMRPIPE": "nm-pea-pip",
    "CCPN": "nm-pea-ccp",
}
# PIPP remains a required but unsupported peak-family obligation. The pip
# selector names NMRPipe; no dedicated PIPP peak selector has been established.
ALTERNATE_RESTRAINTS = (
    Format("CYANA lower", "restraints/cyana/lower.lol", "nm-res-cya", "restraints", ("12 ALA",)),
    Format("AMBER dihedral", "restraints/amber/dihedral.rst", "nm-res-amb", "restraints", ("iat=1,2,3,4",)),
    Format("ARIA XML", "restraints/aria_xml/distance_restraints.xml", "nm-res-ari", "restraints", ("<",)),
    Format("CYANA NOA", "restraints/cyana_noa/cycle7.noa", "nm-res-cya", "restraints", ("Peak",)),
)
DYNAMO_OFFICIAL_SHAPE = """REMARK Original-shaped DYNAMO NOE table using documented columns and synthetic A12/A24 atoms
VARS INDEX GROUP RESID_I RESNAME_I ATOMNAME_I SEGNAME_I RESID_J RESNAME_J ATOMNAME_J SEGNAME_J D_LO D_HI FC W S
FORMAT %4d %3d %5d %6s %6s %4s %5d %6s %6s %4s %9.3f %9.3f %.2f %.2f %.2f
1 1 12 ALA HA A 24 GLY HN A 1.800 5.000 1.00 1.00 1.00
1 2 12 ALA HB2 A 24 GLY HN A 1.800 5.000 1.00 1.00 1.00
"""
DYNAMO_DOCUMENTATION = "https://spin.niddk.nih.gov/bax-apps/NMRPipe/newdocs/dynamo/"
ARIA_SPECTRUM_DOCUMENTED = (
    '<?xml version="1.0" encoding="UTF-8"?>\n<spectrum name="synthetic_15N_NOESY"'
    '>\n  <peak number="1" reliable="yes">\n    <volume value="120000" error="5000'
    '"/>\n    <intensity value="8000" error=""/>\n    <proton1><shift value="8.120'
    '" error="0.010"/><assignment><atom segid="A" residue="12" name="H"/></assig'
    'nment></proton1>\n    <proton2><shift value="4.210" error="0.020"/><assignme'
    'nt><atom segid="A" residue="12" name="HA"/></assignment></proton2>\n    <het'
    'ero1><shift value="120.400" error="0.100"/><assignment><atom segid="A" resi'
    'due="12" name="N"/></assignment></hetero1>\n    <hetero2><shift value="" err'
    'or=""/></hetero2>\n  </peak>\n</spectrum>\n'
)
ARIA_DOCUMENTATION = "https://aria.pasteur.fr/documentation/input-format/version-2.1/spectrum"


ALTERNATE_PEAKS = (Format("SPARKY ornament", "peaks/sparky/ornament.save", "nm-pea-any", "peaks"),)

# This reference system is intentionally synthetic, not a real experimental model.
# Amino acid identities are chosen to agree with native fixtures that explicitly
# identify residue 1=A, 2=G, 12=A, 24=G, 30=L, 31=V.
RESIDUES_A = dict.fromkeys(range(1, 32), "ALA") | {2: "GLY", 24: "GLY", 30: "LEU", 31: "VAL"}
RESIDUES_B = {1: "GLY", 2: "GLY", 3: "GLY"}
RESIDUES = {"A": RESIDUES_A, "B": RESIDUES_B}
STANDARD_ATOMS = ("N", "H", "CA", "C", "O")
SIDECHAIN = {
    "ALA": ("HA", "CB", "HB1", "HB2", "HB3"),
    "GLY": ("HA2", "HA3"),
    "LEU": ("HA", "CB", "HB2", "HB3", "CG", "HG", "CD1", "HD11", "HD12", "HD13", "CD2", "HD21", "HD22", "HD23"),
    "VAL": ("HA", "CB", "HB", "CG1", "HG11", "HG12", "HG13", "CG2", "HG21", "HG22", "HG23"),
}
EXPECTED_REFERENCE_ATOMS = (
    ("A", 1, "N"),
    ("A", 2, "HA2"),
    ("A", 11, "C"),
    ("A", 12, "HA"),
    ("A", 12, "N"),
    ("A", 12, "H"),
    ("A", 12, "HB1"),
    ("A", 12, "HB2"),
    ("A", 13, "HB2"),
    ("A", 24, "N"),
    ("A", 24, "H"),
    ("A", 24, "HA2"),
    ("A", 30, "H"),
    ("A", 31, "H"),
    ("A", 31, "HA"),
    ("B", 3, "H"),
)


def sha256(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1024 * 1024), b""):
            hasher.update(block)
    return hasher.hexdigest()


def slug(label: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", label.casefold()).strip("-")


def make_reference_model(residues: dict[str, dict[int, str]] | None = None) -> tuple[str, set[tuple[str, int, str]]]:
    """Create a deterministic, finite synthetic molecular atom inventory.

    Coordinates provide label/atom correspondence, not a physically refined
    structure. HN is mapped to the conventional backbone H atom.
    """
    header = """data_SYNTHETIC_FORMAT_REFERENCE
_entry.id SYNTHETIC_FORMAT_REFERENCE
# Synthetic geometry: deliberately NOT an experimentally refined structure.
loop_
_atom_site.group_PDB
_atom_site.id
_atom_site.type_symbol
_atom_site.label_atom_id
_atom_site.label_alt_id
_atom_site.label_comp_id
_atom_site.label_asym_id
_atom_site.label_entity_id
_atom_site.label_seq_id
_atom_site.pdbx_PDB_ins_code
_atom_site.Cartn_x
_atom_site.Cartn_y
_atom_site.Cartn_z
_atom_site.occupancy
_atom_site.B_iso_or_equiv
_atom_site.auth_seq_id
_atom_site.auth_comp_id
_atom_site.auth_asym_id
_atom_site.auth_atom_id
_atom_site.pdbx_PDB_model_num
"""
    lines = [header.rstrip("\n")]
    residues = RESIDUES if residues is None else residues
    available = set()
    atom_index = 0
    for chain, sequence in residues.items():
        for resid, comp in sequence.items():
            for atom_index_in_res, atom in enumerate((*STANDARD_ATOMS, *SIDECHAIN[comp])):
                atom_index += 1
                available.add((chain, resid, atom))
                symbol = atom[0] if atom[0] in "CNHO" else "C"
                x = (resid - 1) * 3.8 + (0.0 if atom == "N" else 1.45 if atom == "CA" else 2.8)
                y = (5.0 if chain == "B" else 0.0) + 0.25 * (resid % 3) + (atom_index_in_res % 4) * 0.55
                z = 0.25 * (resid % 4) + atom_index_in_res * 0.27
                lines.append(
                    f"ATOM {atom_index} {symbol} {atom} . {comp} {chain} "
                    f"{1 if chain == 'A' else 2} {resid} ? {x:.3f} {y:.3f} {z:.3f} "
                    f"1.00 10.0 {resid} {comp} {chain} {atom} 1"
                )
    lines.extend(("#", _reference_polymer_metadata(residues)))
    return "\n".join(lines) + "\n", available


def _reference_polymer_metadata(residues: dict[str, dict[int, str]]) -> str:
    """Describe the same synthetic entities and atom labels without inferred chain mappings."""
    lines = ["loop_", "_entity.id", "_entity.type"]
    chains = sorted(residues)
    lines.extend(f"{index} polymer" for index, _ in enumerate(chains, 1))
    lines.extend(["#", "loop_", "_struct_asym.id", "_struct_asym.entity_id"])
    lines.extend(f"{chain} {index}" for index, chain in enumerate(chains, 1))
    lines.extend([
        "#",
        "loop_",
        "_entity_poly.entity_id",
        "_entity_poly.type",
        "_entity_poly.pdbx_strand_id",
        "_entity_poly.pdbx_seq_one_letter_code",
    ])
    codes = {"ALA": "A", "GLY": "G", "LEU": "L", "VAL": "V"}
    for index, chain in enumerate(chains, 1):
        sequence = "".join(codes[residue] for _, residue in sorted(residues[chain].items()))
        lines.append(f"{index} 'polypeptide(L)' {chain} {sequence}")
    lines.extend([
        "#",
        "loop_",
        "_entity_poly_seq.entity_id",
        "_entity_poly_seq.num",
        "_entity_poly_seq.mon_id",
        "_entity_poly_seq.hetero",
    ])
    for index, chain in enumerate(chains, 1):
        lines.extend(f"{index} {number} {residue} n" for number, residue in sorted(residues[chain].items()))
    lines.extend([
        "#",
        "loop_",
        "_pdbx_poly_seq_scheme.asym_id",
        "_pdbx_poly_seq_scheme.entity_id",
        "_pdbx_poly_seq_scheme.seq_id",
        "_pdbx_poly_seq_scheme.mon_id",
        "_pdbx_poly_seq_scheme.ndb_seq_num",
        "_pdbx_poly_seq_scheme.pdb_seq_num",
        "_pdbx_poly_seq_scheme.auth_seq_num",
        "_pdbx_poly_seq_scheme.pdb_mon_id",
        "_pdbx_poly_seq_scheme.auth_mon_id",
        "_pdbx_poly_seq_scheme.pdb_strand_id",
        "_pdbx_poly_seq_scheme.pdb_ins_code",
        "_pdbx_poly_seq_scheme.hetero",
    ])
    for index, chain in enumerate(chains, 1):
        lines.extend(
            f"{chain} {index} {number} {residue} {number} {number} {number} {residue} {residue} {chain} . n"
            for number, residue in sorted(residues[chain].items())
        )
    lines.append("#")
    return "\n".join(lines)


def _model_inventory(model: str) -> tuple[set[tuple[str, int, str, str]], int]:
    model_atoms: set[tuple[str, int, str, str]] = set()
    duplicates = 0
    for line in model.splitlines():
        if not line.startswith("ATOM "):
            continue
        cells = line.split()
        # ATOM id type atom . comp chain entity seq ...
        chain, resid, comp, atom = cells[6], int(cells[8]), cells[5], cells[3]
        record = (chain, resid, comp, atom)
        duplicates += record in model_atoms
        model_atoms.add(record)
    return model_atoms, duplicates


def reference_self_check(model: str, shifts: str) -> dict[str, Any]:
    """Check every synthetic shift against modeled atom/residue identity.

    This is a *schema-independent* internal atom/assignment consistency test.
    It is not a structural geometry, chemistry, or wwPDB dictionary validator.
    """
    model_atoms, duplicates = _model_inventory(model)
    errors = []
    if duplicates:
        errors.append(f"duplicate model atom keys: {duplicates}")
    assignment_count = 0
    assigned: set[tuple[str, int, str, str]] = set()
    for line in shifts.splitlines():
        if not line or not line[0].isdigit():
            continue
        cells = line.split()
        if len(cells) != SYNTHETIC_SHIFT_COLUMNS:
            errors.append(f"Unexpected shift row width: {len(cells)}")
            continue
        chain = "A" if cells[1] == "1" else "B" if cells[1] == "2" else "?"
        resnum, comp, atom = int(cells[4]), cells[5], cells[6]
        row = (chain, resnum, comp, atom)
        assignment_count += 1
        if row in assigned:
            errors.append(f"Duplicate assigned shift: {row}")
        assigned.add(row)
        if row not in model_atoms:
            errors.append(f"Shift references unmodeled atom: {row}")
        expected_type = "N" if atom == "N" else "H"
        if cells[7] != expected_type:
            errors.append(f"Incorrect nucleus for {row}: {cells[7]}")
        try:
            val = float(cells[9])
            if not (MIN_SYNTHETIC_PPM <= val <= MAX_SYNTHETIC_PPM):
                errors.append(f"Out-of-range synthetic shift: {row}: {val}")
        except ValueError:
            errors.append(f"Non-numeric synthetic shift: {row}")
    expected_ppm = {
        ("A", 12, "ALA", "H"): 8.120,
        ("A", 12, "ALA", "N"): 120.400,
        ("A", 12, "ALA", "HA"): 4.210,
        ("A", 24, "GLY", "H"): 7.980,
        ("A", 24, "GLY", "N"): 118.200,
        ("A", 24, "GLY", "HA2"): 3.850,
    }
    errors.extend(f"Missing assigned peak-reference atom: {key}" for key in expected_ppm if key not in assigned)
    return {
        "atom_count": len(model_atoms),
        "shift_count": assignment_count,
        "peak_reference_atom_count": len(expected_ppm),
        "passes": not errors,
        "errors": errors,
    }


def make_reference_shifts(available: set[tuple[str, int, str]]) -> str:
    """Construct an assignment inventory matched to the generated model.

    The synthetic assigned 1H/15N positions for residues A12 and A24 are
    chosen to match the curated positive peak fixtures. No experiments implied.
    """
    header = """data_SYNTHETIC_SHIFTS
save_assigned_chemical_shifts
_Assigned_chem_shift_list.Sf_category assigned_chemical_shifts
_Assigned_chem_shift_list.Sf_framecode assigned_chemical_shifts
_Assigned_chem_shift_list.ID 1
loop_
_Atom_chem_shift.ID
_Atom_chem_shift.Entity_assembly_ID
_Atom_chem_shift.Entity_ID
_Atom_chem_shift.Comp_index_ID
_Atom_chem_shift.Seq_ID
_Atom_chem_shift.Comp_ID
_Atom_chem_shift.Atom_ID
_Atom_chem_shift.Atom_type
_Atom_chem_shift.Atom_isotope_number
_Atom_chem_shift.Val
_Atom_chem_shift.Val_err
_Atom_chem_shift.Ambiguity_code
_Atom_chem_shift.Assigned_chem_shift_list_ID
"""
    data = [header.rstrip("\n")]
    row_id = 0
    observed = {
        ("A", 12, "H"): 8.120,
        ("A", 12, "N"): 120.400,
        ("A", 12, "HA"): 4.210,
        ("A", 24, "H"): 7.980,
        ("A", 24, "N"): 118.200,
        ("A", 24, "HA2"): 3.850,
        ("A", 30, "H"): 7.700,
        ("A", 30, "N"): 115.100,
    }
    for chain, resid, atom in sorted(available):
        if atom not in {"N", "H", "HA", "HA2", "HA3", "HB", "HB1", "HB2", "HB3"}:
            continue
        val = (8.1 if atom == "H" else 4.2 if atom.startswith("HA") else 1.4) if atom.startswith("H") else 120.0
        val = observed.get((chain, resid, atom), val + (resid % 5) * 0.03)
        row_id += 1
        comp = RESIDUES[chain][resid]
        data.append(
            f"{row_id} {1 if chain == 'A' else 2} {1 if chain == 'A' else 2} "
            f"{resid} {resid} {comp} {atom} {atom[0]} {15 if atom == 'N' else 1} "
            f"{val:.3f} 0.020 1 1"
        )
    data += ["stop_", "save_", ""]
    return "\n".join(data)


@dataclass(frozen=True)
class Input:
    role: str
    code: str
    name: str
    source: Path | None = None
    contents: str | None = None
    origin: str | None = None
    assertions: tuple[str, ...] = ()


def core_file(f: Format, evaluation: Path, *, code: str | None = None) -> Input:
    path = evaluation / "test_files" / "synthetic" / "positive" / f.source
    return Input(
        f.purpose, code or f.upload_code, path.name, path, origin=f"synthetic/positive/{f.source}", assertions=f.markers
    )


def core_inputs(
    evaluation: Path,
    reference_cif: str,
    reference_str: str,
    restraints: tuple[Format, ...],
    peaks: tuple[Format, ...],
    *,
    peak_code: str | None = None,
) -> list[Input]:
    files = [
        Input(
            "coordinates",
            "co-cif",
            "reference_model.cif",
            contents=reference_cif,
            origin="generated:reference_model/v2",
        ),
        Input(
            "chemical_shifts",
            "nm-shi",
            "reference_shifts.str",
            contents=reference_str,
            origin="generated:reference_shifts/v2",
        ),
    ]
    files += [core_file(f, evaluation) for f in restraints]
    files += [core_file(f, evaluation, code=peak_code if len(peaks) == 1 else None) for f in peaks]
    return files


def validate_source(e: Input, body: bytes) -> list[str]:
    issues = []
    if not body:
        issues.append("zero-byte input")
    if b"\x00" in body[:4096] and not e.name.endswith(".psf"):
        issues.append("unexpected binary content")
    text = body.decode("utf-8", errors="replace")
    issues.extend(f"expected source marker absent: {token!r}" for token in e.assertions if token not in text)
    return issues


def assemble(
    out: Path,
    packet_id: str,
    inputs: list[Input],
    *,
    category: str,
    formats: list[str],
    claims: list[str],
    evidence: str,
    generated_reference: bool,
    source_metadata: dict[str, Any] | None = None,
    target_depsys: str = "onedep",
) -> dict[str, Any]:
    target = out / packet_id
    target.mkdir(parents=True, exist_ok=True)
    folder = target / "files"
    folder.mkdir(exist_ok=True)
    rows = []
    problems = []
    for i, item in enumerate(inputs):
        dest = folder / f"{i:02d}_{item.name}"
        if item.contents is not None:
            body = item.contents.encode("utf-8")
        elif item.source and item.source.is_file():
            body = item.source.read_bytes()
        else:
            problems.append(f"Missing source: {item.source or item.name}")
            rows.append({
                "purpose": item.role,
                "upload_code": item.code,
                "path": None,
                "source": item.origin,
                "missing": True,
            })
            continue
        dest.write_bytes(body)
        problems.extend(validate_source(item, body))
        rows.append({
            "purpose": item.role,
            "upload_code": item.code,
            "path": f"files/{dest.name}",
            "name": item.name,
            "source": item.origin or str(item.source),
            "size": len(body),
            "sha256": sha256(dest),
        })
    purposes = {x["purpose"] for x in rows if x.get("path")}
    if target_depsys == "onedep":
        combined = "coordinates" in purposes and bool(purposes & {"nef", "nmr_star"})
        separate = {"coordinates", "chemical_shifts", "restraints"}.issubset(purposes)
        if not (combined or separate):
            problems.append("Missing required OneDep data (coordinates and complete NMR data)")
    elif target_depsys == "bmrbdep":
        if not purposes & {"chemical_shifts", "nef", "nmr_star"}:
            problems.append("Missing BMRB-only shift or unified input")
    elif target_depsys == "repl_cs":
        if purposes != {"coordinates", "nmr_star", "chemical_shifts"}:
            problems.append("Replacement shifts require exactly coordinates, unified NMR-STAR, and chemical shifts")
    else:
        problems.append(f"Unknown target {target_depsys}")
    record = {
        "schema_version": SCHEMA_VERSION,
        "packet_id": packet_id,
        "target_depsys": target_depsys,
        "category": category,
        "format_labels": formats,
        "evidence_class": evidence,
        "generated_reference": generated_reference,
        "self_contained": not any(x.get("missing") for x in rows),
        "intake_structure_checked": not problems,
        "scientific_validation": "not established; requires semantic conversion and cross-file checks",
        "server_validation": "not attempted",
        "limitations": claims + problems,
        "source_metadata": source_metadata or {},
        "files": rows,
    }
    (target / "packet.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
    lines = [
        "# " + packet_id,
        "",
        f"Target: `{target_depsys}`.",
        "",
        "Format labels: " + ", ".join(formats),
        "",
        "Scientific validation: **NOT established**. Do not infer acceptance from file collection.",
        "",
        "## Caveats",
        "",
    ]
    lines += ["- " + c for c in claims + problems] or ["- None recorded; server validation remains pending."]
    (target / "README.md").write_text("\n".join(lines) + "\n")
    return record


def _prepare_reference(out: Path) -> tuple[str, str, set[tuple[str, int, str]]]:
    cif, atom_set = make_reference_model()
    for chain, resid, atom in EXPECTED_REFERENCE_ATOMS:
        if (chain, resid, atom) not in atom_set:
            msg = f"Synthetic reference lacks {chain}{resid}.{atom}"
            raise AssertionError(msg)
    shifts = make_reference_shifts(atom_set)
    checked = reference_self_check(cif, shifts)
    if not checked["passes"]:
        msg = f"Synthetic model/shift inconsistency: {checked['errors']}"
        raise ValueError(msg)
    out.mkdir(parents=True, exist_ok=True)
    (out / "synthetic-reference-validation.json").write_text(json.dumps(checked, indent=2) + "\n")
    return cif, shifts, atom_set


def synth_packets(
    evaluation: Path, out: Path, *, matrix: bool, variants: bool, include: frozenset[str] | None = None
) -> list[dict[str, Any]]:
    cif, shifts, atom_set = _prepare_reference(out)
    result = []

    def packet(
        packet_id: str,
        restraints: tuple[Format, ...],
        peaks: tuple[Format, ...],
        tag: str,
        *,
        peak_code: str | None = None,
    ) -> None:
        if include is not None and packet_id not in include:
            return
        relevant = [*restraints, *peaks]
        caveats = [f"{f.label}: {f.caveat}" for f in relevant if f.caveat]
        caveats += [
            (
                "Common synthetic backbone geometry is an atom/sequence alignment "
                "control, NOT an experimentally valid structure."
            ),
            "No proven topology-to-coordinate atom-index mapping for AMBER/GROMACS numeric restraints.",
            "Native format content is retained byte-for-byte from the evaluation fixture.",
        ]
        result.append(
            assemble(
                out,
                packet_id,
                core_inputs(evaluation, cif, shifts, restraints, peaks, peak_code=peak_code),
                category=tag,
                formats=[f"{f.purpose}:{f.label}" for f in relevant],
                claims=caveats,
                evidence="controlled-synthetic",
                generated_reference=True,
                source_metadata={"reference_atoms": len(atom_set), "reference_system": "A1-31; B1-3"},
            )
        )

    base = next(x for x in R if x.label == "CNS")
    for r in (*R, *OFFICIAL_EXTRA_RESTRAINTS) if include is not None else R:
        packet(f"restraint-{slug(r.label)}", (r,), (), "restraint-single")
    for p in P:
        packet(f"peak-{slug(p.label)}", (base,), (p,), "peak-single")
    for r, p in itertools.product(R, P) if matrix else ():
        packet(f"cross-{slug(r.label)}--{slug(p.label)}", (r,), (p,), "restraint-peak-pair")
    if variants:
        for p in P:
            packet(
                f"reader-selector-{slug(p.label)}",
                (base,),
                (p,),
                "explicit-reader-selector",
                peak_code=PEAK_SPECIFIC_CODES.get(p.label),
            )
        multi = [
            ("multi-cyana-upper-lower", (R[1], ALTERNATE_RESTRAINTS[0]), ()),
            ("multi-amber-distance-dihedral", (R[3], ALTERNATE_RESTRAINTS[1]), ()),
            ("multi-xplor-cns", (R[0], R[2]), ()),
            ("multi-aria-cns", (R[5], R[2]), ()),
            ("multi-aria-xml", (R[5], ALTERNATE_RESTRAINTS[2]), ()),
            ("multi-cyana-noa", (R[1], ALTERNATE_RESTRAINTS[3]), ()),
            ("multi-xeasy-sparky", (base,), (P[0], P[1])),
            ("multi-aria-nmrview", (base,), (P[2], P[3])),
            ("multi-nmrpipe-pipp", (base,), (P[5], P[7])),
            ("multi-ccpn-ponderosa", (base,), (P[6], P[4])),
            ("multi-all-eight-peaks", (base,), P),
            ("multi-all-twelve-restraint-classes", R, ()),
        ]
        for name, restraints, peaks in multi:
            packet(name, restraints, peaks, "multi-file-stress")
        # Extra content variants are not assumed compatible with the common
        # synthetic reference until the static and runtime checks have passed.
        packet("variant-sparky-ornament", (base,), (ALTERNATE_PEAKS[0],), "dialect-variant")
        result.extend((
            assemble(
                out,
                "variant-dynamo-documented",
                [
                    Input(
                        "coordinates",
                        "co-cif",
                        "reference_model.cif",
                        contents=cif,
                        origin="generated:reference_model/v2",
                    ),
                    Input(
                        "chemical_shifts",
                        "nm-shi",
                        "reference_shifts.str",
                        contents=shifts,
                        origin="generated:reference_shifts/v2",
                    ),
                    Input(
                        "restraints",
                        "nm-res-dyn",
                        "documented_noes.tab",
                        contents=DYNAMO_OFFICIAL_SHAPE,
                        origin=DYNAMO_DOCUMENTATION,
                        assertions=("VARS INDEX GROUP",),
                    ),
                ],
                category="dialect-variant",
                formats=["restraints:DYNAMO documented format"],
                evidence="documentation-derived-synthetic",
                generated_reference=True,
                claims=[
                    (
                        "Restraints are newly constructed from documented column conventio"
                        "ns; they are not a byte-for-byte historical deposition."
                    ),
                    "The DYNAMO documented grammar differs from the earlier simplified smoke-test fixture.",
                ],
            ),
            assemble(
                out,
                "variant-aria-peak-documented",
                [
                    Input(
                        "coordinates",
                        "co-cif",
                        "reference_model.cif",
                        contents=cif,
                        origin="generated:reference_model/v2",
                    ),
                    Input(
                        "chemical_shifts",
                        "nm-shi",
                        "reference_shifts.str",
                        contents=shifts,
                        origin="generated:reference_shifts/v2",
                    ),
                    core_file(base, evaluation),
                    Input(
                        "peaks",
                        "nm-pea-any",
                        "documented_aria_spectrum.xml",
                        contents=ARIA_SPECTRUM_DOCUMENTED,
                        origin=ARIA_DOCUMENTATION,
                        assertions=("<proton1>", "<hetero1>"),
                    ),
                ],
                category="dialect-variant",
                formats=["peaks:ARIA documented XML"],
                evidence="documentation-derived-synthetic",
                generated_reference=True,
                claims=[
                    (
                        "Nested proton1/proton2/hetero1/hetero2 XML reconstructed from ARI"
                        "A 2.1 specification; unverified by actual host."
                    )
                ],
            ),
        ))
    return result


def collected_packets(collected: Path, out: Path) -> list[dict[str, Any]]:
    """Retain and repackage earlier provenance-linked collections separately.

    A real archive packet can have matching accession but untyped restraints,
    absent shift-only inputs, or nonmatching sequence: it remains UNVERIFIED.
    """
    result = []
    if not collected.is_dir():
        return result
    for source_manifest in sorted(collected.glob("*/packet.json")):
        original = json.loads(source_manifest.read_text())
        origin = source_manifest.parent
        sources: list[Input] = []
        present_names = [row.get("name") for row in original.get("files", []) if row.get("status") == "present"]
        duplicate_names = {name for name in present_names if present_names.count(name) > 1}
        if duplicate_names:
            msg = (
                f"Collected packet {origin.name} has duplicate destination filenames "
                f"{sorted(duplicate_names)}. Re-run the corrected collector with "
                f"--only {origin.name}, then rebuild the suite."
            )
            raise ValueError(msg)
        for row in original.get("files", []):
            if row.get("status") != "present":
                continue
            src = origin / row["name"]
            if not src.is_file():
                continue
            if row.get("sha256") and sha256(src) != row["sha256"]:
                msg = f"Changed collected source: {src}"
                raise ValueError(msg)
            purpose, code = row.get("purpose"), row.get("upload_code")
            if not purpose or not code:
                # Keep unidentified support as an attached, audit-only file,
                # but do not falsely mark it as an accepted upload type.
                purpose, code = "untyped", "unclassified"
            sources.append(Input(purpose, code, row["name"], src, origin=row.get("url") or row.get("source")))
        if not sources:
            continue
        id_ = "archive-" + slug(original.get("packet_id") or origin.name)
        record = assemble(
            out,
            id_,
            sources,
            category="archive-candidate",
            formats=[original.get("packet_id", origin.name)],
            evidence="original-source-linked",
            generated_reference=False,
            claims=[
                "Original upstream files are colocated, but chemical and schema consistency has not been established.",
                "Untyped .mr/restraint and auxiliary files are preserved but not automatically submitted.",
                "BMRB NMR-STAR may be a combined entry, not a valid separate chemical-shift upload.",
            ],
            source_metadata={"original_manifest": str(source_manifest)},
        )
        result.append(record)
    return result


def unified_packets(evaluation: Path, out: Path) -> list[dict[str, Any]]:
    """Exercise complete NEF and BMRB-only workflows without inventing shifts."""
    root = evaluation / "test_files/synthetic/positive"
    mini_cif, _ = make_reference_model({"A": {1: "ALA", 2: "GLY"}})
    nf = root / "unified/nef/nef_1_1_minimal.nef"
    cs = root / "chemical_shifts/nmr_star/assigned_shifts.str"
    return [
        assemble(
            out,
            "unified-nef11-onedep",
            [
                Input(
                    "coordinates",
                    "co-cif",
                    "two_residue_model.cif",
                    contents=mini_cif,
                    origin="generated:two-residue-nef-reference",
                ),
                Input(
                    "nef", "nm-uni-nef", nf.name, source=nf, origin="synthetic/positive/unified/nef/nef_1_1_minimal.nef"
                ),
            ],
            category="unified",
            formats=["NEF 1.1"],
            evidence="controlled-synthetic",
            generated_reference=True,
            claims=[
                (
                    "The original NEF contains sequence, assigned chemical shifts, and"
                    " distance restraints; model uses the same residue IDs."
                ),
                "Synthetic coordinate geometry is not experimentally refined.",
            ],
        ),
        assemble(
            out,
            "bmrbdep-nef11",
            [
                Input(
                    "nef", "nm-uni-nef", nf.name, source=nf, origin="synthetic/positive/unified/nef/nef_1_1_minimal.nef"
                )
            ],
            category="bmrb-only",
            formats=["NEF 1.1"],
            evidence="controlled-synthetic",
            generated_reference=False,
            target_depsys="bmrbdep",
            claims=["Shift-containing unified input; BMRB-only pathway intake test."],
        ),
        assemble(
            out,
            "bmrbdep-nmrstar-shifts",
            [
                Input(
                    "chemical_shifts",
                    "nm-shi",
                    cs.name,
                    source=cs,
                    origin="synthetic/positive/chemical_shifts/nmr_star/assigned_shifts.str",
                )
            ],
            category="bmrb-only",
            formats=["NMR-STAR chemical shifts"],
            evidence="controlled-synthetic",
            generated_reference=False,
            target_depsys="bmrbdep",
            claims=[
                (
                    "Standalone shifts-only workflow; no coordinates or restraint file"
                    "s are required by the BMRB-only pathway."
                )
            ],
        ),
    ]


def negative_packets(evaluation: Path, out: Path) -> list[dict[str, Any]]:
    cif, atom_set = make_reference_model()
    shifts = make_reference_shifts(atom_set)
    base = evaluation / "test_files" / "synthetic" / "negative"
    inputs = [
        ("restraint-ambiguous", base / "restraints/bare/headerless_ambiguous_table.txt", "restraints", "nm-res-oth"),
        ("peak-malformed-xml", base / "peaks/xml/malformed_xml.xml", "peaks", "nm-pea-any"),
    ]
    result = []
    positive = evaluation / "test_files" / "synthetic" / "positive" / "restraints/cns/distance.tbl"
    for name, source, role, code in inputs:
        files = [
            Input("coordinates", "co-cif", "reference_model.cif", contents=cif),
            Input("chemical_shifts", "nm-shi", "reference_shifts.str", contents=shifts),
        ]
        if role == "peaks":
            files.append(Input("restraints", "nm-res-cns", "distance.tbl", source=positive))
        files.append(Input(role, code, source.name, source=source))
        result.append(
            assemble(
                out,
                "negative-" + name,
                files,
                category="negative-diagnostic",
                formats=["Unknown/ambiguous"],
                evidence="synthetic-negative",
                generated_reference=True,
                claims=[
                    "Expected malformed or ambiguous input; intended for rejection and diagnostic-quality testing."
                ],
            )
        )
    return result


def archive_candidates_as_submittable(out: Path) -> list[dict[str, Any]]:
    """Add separate strictly typed candidates without discarding untyped originals.

    The only source-preserving, standalone coherent option with all mandatory
    data categories currently identified is the 6R28/8ONU separated workflow,
    but their source restraint .mr format is unverified and must be validated.
    """
    result = []
    for name in ("6R28-original", "6R28-updated", "8ONU-original", "8ONU-updated"):
        directory = out / f"archive-{slug(name)}"
        manifest_path = directory / "packet.json"
        if not manifest_path.exists():
            continue
        original = json.loads(manifest_path.read_text())
        files = original["files"]
        by_name = {r["name"]: directory / r["path"] for r in files if r.get("path")}
        prefix = "6R28" if name.startswith("6R28") else "8ONU"
        suffix = "_updated" if name.endswith("-updated") else ""
        coords = f"{prefix}{suffix}.cif"
        shifts = f"{prefix}_cs{suffix}.str"
        restraint = f"{prefix}{suffix}.mr"
        if not all(n in by_name for n in (coords, shifts, restraint)):
            continue
        result.extend((
            assemble(
                out,
                "candidate-" + slug(name) + "-separated",
                [
                    Input("coordinates", "co-cif", coords, source=by_name[coords], origin=name),
                    Input("chemical_shifts", "nm-shi", shifts, source=by_name[shifts], origin=name),
                    Input("restraints", "nm-res-oth", restraint, source=by_name[restraint], origin=name),
                ],
                category="authentic-deposition-candidate",
                formats=[name, "unclassified .mr"],
                evidence="same-upstream-entry",
                generated_reference=False,
                claims=[
                    (
                        "The source .mr file contains archival wrapper metadata; upload co"
                        "de nm-res-oth is exploratory, not verified."
                    ),
                    (
                        "Sequence/atom matches must be checked from actual converted outpu"
                        "ts before classifying as validated."
                    ),
                ],
                source_metadata={"entry": prefix, "variant": suffix or "original"},
            ),
            assemble(
                out,
                "candidate-" + slug(name) + "-bmrbdep",
                [Input("chemical_shifts", "nm-shi", shifts, source=by_name[shifts], origin=name)],
                category="bmrb-only",
                formats=[name, "chemical shifts"],
                evidence="same-upstream-entry",
                generated_reference=False,
                target_depsys="bmrbdep",
                claims=["Source-matched shift file; hosted schema acceptance remains unverified."],
                source_metadata={"entry": prefix, "variant": suffix or "original"},
            ),
        ))
        combined = f"{prefix}_nmr-data{suffix}.str"
        if combined in by_name:
            result.extend((
                assemble(
                    out,
                    "candidate-" + slug(name) + "-unified",
                    [
                        Input("coordinates", "co-cif", coords, source=by_name[coords], origin=name),
                        Input("nmr_star", "nm-uni-str", combined, source=by_name[combined], origin=name),
                    ],
                    category="unified",
                    formats=[name, "unified NMR-STAR"],
                    evidence="same-upstream-entry",
                    generated_reference=False,
                    claims=[
                        (
                            "Unified NMR-STAR may contain the required shifts and restraints; "
                            "check saveframe coverage and conversion."
                        )
                    ],
                    source_metadata={"entry": prefix, "variant": suffix or "original"},
                ),
                assemble(
                    out,
                    "candidate-" + slug(name) + "-replace-shifts",
                    [
                        Input("coordinates", "co-cif", coords, source=by_name[coords], origin=name),
                        Input("nmr_star", "nm-uni-str", combined, source=by_name[combined], origin=name),
                        Input("chemical_shifts", "nm-shi", shifts, source=by_name[shifts], origin=name),
                    ],
                    category="replacement",
                    formats=[name, "repl_cs"],
                    evidence="same-upstream-entry",
                    generated_reference=False,
                    target_depsys="repl_cs",
                    claims=[
                        "Original/source-matched replacement chemical shift workflow; exact semantics must be verified."
                    ],
                    source_metadata={"entry": prefix, "variant": suffix or "original"},
                ),
            ))
    return result


def source_inventory(evaluation: Path, out: Path, *, official: bool = False) -> None:
    """Retain original provenance for the full scraped source catalog."""
    input_manifest = evaluation / "test_files" / "scraped" / "manifest.tsv"
    if not input_manifest.exists():
        return
    with input_manifest.open(newline="", encoding="utf-8") as stream:
        records = list(csv.DictReader(stream, delimiter="\t"))
    (out / "scraped-provenance-index.json").write_text(json.dumps(records, indent=2) + "\n")
    # A source-backed catalog of all relevant native-format examples.  Presence
    # of a source does not mean its mandatory associated files are present.
    source_formats = {"restraints": {}, "peaks": {}}
    restraints = (*R, *OFFICIAL_EXTRA_RESTRAINTS) if official else R
    for group, definitions in (("restraints", restraints), ("peaks", P)):
        for definition in definitions:
            subtype = definition.source.split("/")[1]
            # Dual-dialect XPLOR-NIH/CNS uses CNS-origin examples.
            if definition.label == "XPLOR-NIH/CNS":
                subtype = "cns"
            examples = [
                {
                    "path": row["path"],
                    "source_url": row.get("source_url"),
                    "upstream_id": row.get("upstream_id"),
                    "status": row.get("status"),
                }
                for row in records
                if row["path"].startswith(f"{group}/{subtype}/")
            ]
            source_formats[group][definition.label] = examples
    (out / "real-source-format-coverage.json").write_text(json.dumps(source_formats, indent=2) + "\n")


def report_suite(out: Path, packets: list[dict[str, Any]], *, official: bool = False) -> None:
    named_restraints = [f.label for f in ((*R, *OFFICIAL_EXTRA_RESTRAINTS) if official else R)]
    named_peaks = [f.label for f in P]
    generated = [r for r in packets if r["evidence_class"] == "controlled-synthetic"]
    combos = [r for r in generated if r["category"] == "restraint-peak-pair"]
    report = {
        "schema_version": SCHEMA_VERSION,
        "packet_count": len(packets),
        "counts_by_evidence": {
            x: sum(p["evidence_class"] == x for p in packets) for x in sorted({p["evidence_class"] for p in packets})
        },
        "named_restraint_categories": named_restraints,
        "named_peak_categories": named_peaks,
        "named_restraint_count": len(named_restraints),
        "named_peak_count": len(named_peaks),
        "synthetic_cross_format_combinations": len(combos),
        "non_format_categories": {
            "restraints_unknown": "not a defined grammar; separate ambiguity/negative probes only",
            "peaks_unknown": "not a defined grammar; separate ambiguity/negative probes only",
        },
        "server_validated_count": 0,
        "packet_ids": [p["packet_id"] for p in packets],
        "unresolved_caveat": (
            "Source file presence and common residue names do not establish ph"
            "ysically correct restraints or server acceptance."
        ),
    }
    (out / "suite.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    with (out / "packets.jsonl").open("w") as f:
        for p in packets:
            f.write(json.dumps(p, sort_keys=True) + "\n")
    with (out / "checksums.sha256").open("w") as f:
        for file in sorted(out.rglob("files/*")):
            if file.is_file():
                f.write(f"{sha256(file)}  {file.relative_to(out)}\n")
    text = f"""# NMR Extract submission packet suite

Generated packets: **{len(packets)}**. Restraint labels: **{len(named_restraints)}** named
(including overlapping XPLOR-NIH/CNS). Peak-list classes: **{len(P)}** named.
Cross-format pairs: **{len(combos)}**. Additional dialect, selector, multi-file,
archive-derived and diagnostic candidates are also recorded in `suite.json`.

## Validation meaning

- `self_contained=true`: all bytes included in packet; no runtime downloads.
- `intake_structure_checked=true`: existence and curated source markers checked.
- Neither field proves scientific correctness, converter acceptance or complete
  semantic consistency. The synthetic reference coordinates are intentionally
  **not** an experimentally refined structure.
- `server_validated_count=0`: no remote submissions are performed by builder.
- `archive-*`: original provenance-linked files from prior collection.
- `candidate-*`: separately typed combinations for further verification.
- `negative-*`: deliberately malformed/ambiguous test cases.

## Dry-run validation

Use the installed runner with this output directory (add --suite stress for a stress build):

    bmrb-packets check --out /path/to/packet-set

For one packet:

    bmrb-packets check --out /path/to/packet-set --only restraint-cyana

To run a packet through local and hosted instances, use `run` with
`BMRB_EXTRACT_ALLOW_REMOTE=1`. **This creates hosted jobs** and requires explicit
`--remote` as well. A matched run uses one bundled input set for every instance.

    BMRB_EXTRACT_ALLOW_REMOTE=1 bmrb-packets run \\
        --out analysis/nmr-packets --only cross-cyana--xeasy --remote

Use `--instances pdbj_local pdbj_hosted bmrb_hosted` (or other subset) as needed.

## Important limitations

- The synthetics validate naming/shape of specific fixture examples, not
  experimentally measured atom coordinates or restraint energies.
- AMBER/GROMACS numeric restraints lack proven atom-index/topology mapping.
- TALOS and PALES readers share upload code `nm-res-dyn` in the current backend;
  validate separately, including reader identity.
- Peak-list upload `nm-pea-any` may auto-detect differently than explicit
  reader selectors; both are represented as different packet types.
- "Unknown" refers to unclassified historical uploads, **not** an additional
  known format and is not counted as positive format coverage.
- Source-matched real packets can contain `.mr` wrappers whose actual parser
  format is unknown; these remain candidates rather than verified fixtures.
"""
    (out / "README.md").write_text(text)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", nargs="?", choices=("build", "check", "run"), default="build")
    parser.add_argument("--evaluation-root", type=Path, default=Path.cwd())
    parser.add_argument("--collected", type=Path, default=Path("analysis/submission-packets"))
    parser.add_argument("--out", type=Path)
    parser.add_argument("--suite", choices=("official", "stress"), default="official")
    parser.add_argument("--no-matrix", action="store_true", help="Skip 12x8 restraint/peak combinations")
    parser.add_argument("--no-variants", action="store_true", help="Skip multi-file and reader selector variants")
    parser.add_argument("--only", nargs="*", help="Packet names for check/run")
    parser.add_argument("--limit", type=int, help="Maximum packets for check/run")
    parser.add_argument(
        "--remote", action="store_true", help="Allow hosted submissions only with authorization env var"
    )
    parser.add_argument("--instances", nargs="+", choices=("pdbj_local", "bmrb_local", "pdbj_hosted", "bmrb_hosted"))
    parser.add_argument("--stop-on-error", action="store_true")
    args = parser.parse_args()
    if args.out is None:
        args.out = Path("analysis/official-packets" if args.suite == "official" else "analysis/stress-packets")
    if args.action == "build":
        if args.remote or args.instances or args.only or args.limit:
            parser.error("Build accepts no run/selection flags")
        evaluation = args.evaluation_root.resolve()
        out = args.out.resolve()
        if args.suite == "official" and ((out / "test-set.json").exists() or any(out.glob("*/packet.json"))):
            parser.error("Official packet sets are immutable; build in a fresh --out directory")
        out.mkdir(parents=True, exist_ok=True)
        if args.suite == "official" and (args.no_matrix or args.no_variants):
            parser.error("Official builds cannot omit matrix or variant requirements")
        include = load_contract().packet_ids if args.suite == "official" else None
        packets = synth_packets(
            evaluation, out, matrix=not args.no_matrix, variants=not args.no_variants, include=include
        )
        packets += negative_packets(evaluation, out)
        packets += unified_packets(evaluation, out)
        if args.suite == "stress":
            packets += collected_packets(args.collected.resolve(), out)
            packets += archive_candidates_as_submittable(out)
        found = {f.parent.name for f in out.glob("*/packet.json")}
        expected = {p["packet_id"] for p in packets}
        stale = found - expected
        if stale:
            raise SystemExit(
                "Output contains stale packet directories; use a fresh --out: " + ", ".join(sorted(stale)[:8])
            )
        source_inventory(evaluation, out, official=args.suite == "official")
        report_suite(out, packets, official=args.suite == "official")
        write_index(out, [p["packet_id"] for p in packets], suite_kind=args.suite)
        print(f"Test set: {args.suite}; official requirements remain unqualified until independently checked")
        print(f"Built {len(packets)} packets: {out}")
        print(
            f"Named restraint labels: {len(R) + (len(OFFICIAL_EXTRA_RESTRAINTS) if args.suite == 'official' else 0)}, "
            f"peak labels: {len(P)}, "
            f"cross pairs: {len([x for x in packets if x['category'] == 'restraint-peak-pair'])}"
        )
        print("All results unverified against local/hosted conversion; see suite.json and README.md")
        return 0
    if args.suite == "official" and verified_index(args.out)["suite_kind"] != "official":
        parser.error("Select --suite stress explicitly to inspect or run a stress suite")
    return run_packets(args)


if __name__ == "__main__":
    sys.exit(main())
