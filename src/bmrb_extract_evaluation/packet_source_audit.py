"""Offline source qualification with explicit, bounded producer contracts.

This audit does not execute or import the converter. A checked syntax subset is
not full producer conformance or scientific qualification. Unknown properties
remain in the denominator; geometric violations are recorded, never repaired.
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
from defusedxml import ElementTree
from defusedxml.common import DefusedXmlException

from bmrb_extract_evaluation.packet_semantics import (
    UnsupportedSourceSemanticsError,
    _cns_restraints,
    _cyana_restraints,
    _num,
    _star_tables,
    _xeasy_expected,
    verify_integrity,
)

CYANA_REFERENCE = "https://www.cyana.org/wiki/Distance_restraint_file"
XEASY_REFERENCE = "https://www.cyana.org/wiki/XEASY_peak_list_file"
NMRVIEW_REFERENCE = "https://www.cyana.org/wiki/NMRView_peak_list_file"
ARIA_REFERENCE = "https://aria.pasteur.fr/documentation/input-format/version-2.3-1/spectrum"
CNS_REFERENCE = "https://cns-online.org/v1.3/tutorial/nmr/"
NMRVIEW_HEADER_LINES = 6
NMRPIPE_REFERENCE = "https://spin.niddk.nih.gov/bax-apps/NMRPipe/table/"


@dataclass(frozen=True)
class SourceReview:
    path: str
    sha256: str
    declared_type: str
    checked: tuple[str, ...]
    errors: tuple[str, ...]
    unverified: tuple[str, ...]
    references: tuple[str, ...]


@dataclass(frozen=True)
class PacketReview:
    packet: str
    manifest_sha256: str
    sources: tuple[SourceReview, ...]
    integrity_errors: tuple[str, ...]
    consistency_errors: tuple[str, ...]
    unverified: tuple[str, ...]
    # Qualification can only be asserted after every applicable property is checked.
    qualified: bool = False


def _peak_checks(path: Path, source: str, code: str) -> tuple[list[str], list[str], list[str]]:
    """Return checked properties, errors and primary references for known subsets."""
    if "/xeasy/" in source and code in {"nm-pea-any", "nm-pea-xea"}:
        _, errors = _xeasy_expected(path)
        return ["XEASY 3D header, row width, finite positions and volume"], errors, [XEASY_REFERENCE]
    if "/nmrview/" in source and code in {"nm-pea-any", "nm-pea-vie"}:
        lines = path.read_text(encoding="utf-8").splitlines()
        valid = len(lines) >= NMRVIEW_HEADER_LINES and lines[0].split() == ["label", "dataset", "sw", "sf"]
        valid = valid and all(token in lines[5].split() for token in ("vol", "int", "stat"))
        errors = [] if valid else ["NMRView lacks the documented six-line header"]
        return ["NMRView header structure"], errors, [NMRVIEW_REFERENCE]
    if "/aria/" in source and path.suffix == ".xml":
        text = path.read_text(encoding="utf-8")
        required = ("<volume value=", "<intensity value=", "<proton1>", "<proton2>", "<shift value=")
        errors = (
            [] if all(token in text for token in required) else ["ARIA spectrum lacks documented nested observations"]
        )
        return ["ARIA required observation elements"], errors, [ARIA_REFERENCE]
    return [], [], []


def _documented_table_checks(path: Path, source: str) -> tuple[list[str], list[str], list[str]]:
    contracts = {
        "/dynamo/": (
            ("RESID_I", "RESID_J", "D_LO", "D_HI"),
            "https://spin.niddk.nih.gov/bax-apps/NMRPipe/newdocs/dynamo/",
        ),
        "/pales/": (("RESID_I", "RESID_J", "D", "DD", "W"), "https://spin.niddk.nih.gov/bax/software/PALES/"),
        "/talos/": (
            ("RESID", "RESNAME", "PHI", "PSI", "DPHI", "DPSI", "DIST", "COUNT", "CLASS"),
            "https://spin.niddk.nih.gov/bax/software/TALOSORIG/",
        ),
        "/nmrpipe/": (("INDEX", "X_PPM", "Y_PPM"), NMRPIPE_REFERENCE),
    }
    contract = next((value for key, value in contracts.items() if key in source), None)
    if contract is None:
        return [], [], []
    required, reference = contract
    lines = [
        line.split()
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith(("#", "REMARK", "DATA"))
    ]
    headers = [row[1:] for row in lines if row[0] == "VARS"]
    formats = [row[1:] for row in lines if row[0] == "FORMAT"]
    errors = []
    if len(headers) != 1 or len(formats) != 1:
        return ["NMRPipe table declaration"], ["Expected one VARS and one FORMAT header"], [reference]
    labels, types = headers[0], formats[0]
    if not set(required) <= set(labels) or len(types) != len(labels):
        errors.append("Documented column names or VARS/FORMAT arity do not match")
    rows = [row for row in lines if row[0] not in {"VARS", "FORMAT"}]
    for index, row in enumerate(rows, 1):
        errors.extend(_table_row_errors(labels, types, row, index))
    if not rows:
        errors.append("No table observations")
    return ["documented NMRPipe-family column names, row widths and numeric types"], errors, [reference]


def _table_row_errors(labels: list[str], types: list[str], row: list[str], index: int) -> list[str]:
    if len(row) != len(labels) or len(types) != len(labels):
        return [f"Table row {index}: inconsistent column count"]
    errors = []
    for label, kind, value in zip(labels, types, row, strict=True):
        if not re.fullmatch(r"%[-+0-9.]*[disefg]", kind, re.IGNORECASE):
            errors.append(f"Unsupported table format specifier: {kind}")
        elif kind[-1].lower() != "s" and _num(value) is None:
            errors.append(f"Table row {index}: {label} is not a finite number")
        elif kind[-1].lower() in {"i", "d"} and not re.fullmatch(r"[-+]?\d+", value):
            errors.append(f"Table row {index}: {label} is not an integer")
    return errors


def _native_checks(path: Path, source: str, code: str) -> tuple[list[str], list[str], list[str]]:
    lexical_checks = []
    if path.suffix.lower() == ".xml":
        try:
            ElementTree.fromstring(path.read_text(encoding="utf-8"))
        except (ElementTree.ParseError, DefusedXmlException) as exc:
            return ["XML well-formedness"], [f"Malformed XML: {exc}"], []
        lexical_checks.append("XML well-formedness (not schema or producer conformance)")
    checked, errors, references = _format_checks(path, source, code)
    return lexical_checks + checked, errors, references


def _format_checks(path: Path, source: str, code: str) -> tuple[list[str], list[str], list[str]]:
    peak_checks = _peak_checks(path, source, code)
    if not (peak_checks[0] or peak_checks[1]):
        peak_checks = _documented_table_checks(path, source)
    if peak_checks[0] or peak_checks[1]:
        return peak_checks
    if code == "nm-res-cya" and path.suffix == ".upl":
        _cyana_restraints(path.read_text(encoding="utf-8"))
        return ["CYANA upper-distance row subset"], [], [CYANA_REFERENCE]
    if code in {"nm-res-cns", "nm-res-xpl"} and path.suffix == ".tbl":
        _cns_restraints(path.read_text(encoding="utf-8"))
        return ["CNS assign/OR distance subset"], [], [CNS_REFERENCE]
    if "/pipp/" in source and code == "nm-pea-pip":
        return (
            [],
            ["PIPP is assigned the NMRPipe selector; no dedicated PIPP peak reader is established"],
            [NMRPIPE_REFERENCE],
        )
    if code in {"co-cif", "nm-shi", "nm-uni-str", "nm-uni-nef"}:
        if code == "co-cif":
            gemmi.cif.read_file(str(path))
            checked = "CIF lexical structure using Gemmi"
        else:
            _star_tables(path)
            checked = "bounded STAR token and loop structure"
        return [checked], [], []
    return [], [], []


def _review(path: Path, source: str, code: str, name: str) -> SourceReview:
    unsupported = []
    try:
        checked, errors, references = _native_checks(path, source, code)
    except UnsupportedSourceSemanticsError as exc:
        checked, errors, references = [], [], [CNS_REFERENCE]
        unsupported.append(str(exc))
    except (ValueError, RuntimeError, OSError) as exc:
        checked, errors, references = [], [str(exc)], []
    return SourceReview(
        name,
        hashlib.sha256(path.read_bytes()).hexdigest(),
        code,
        tuple(checked),
        tuple(errors),
        (
            "complete producer syntax and semantic validation",
            "original-program acceptance",
            "deposition dictionary compliance",
            *unsupported,
        ),
        tuple(references),
    )


def _coordinate_positions(paths: list[Path]) -> dict[tuple[str, int, str], gemmi.Position]:
    atoms: dict[tuple[str, int, str], gemmi.Position] = {}
    for path in paths:
        structure = gemmi.read_structure(str(path))
        if len(structure) != 1:
            msg = "The bounded geometry check requires exactly one coordinate model"
            raise ValueError(msg)
        for chain in structure[0]:
            for residue in chain:
                sequence_number = residue.seqid.num
                if sequence_number is None:
                    msg = "Coordinate residue has no sequence number"
                    raise ValueError(msg)
                for atom in residue:
                    key = (chain.name.upper(), sequence_number, atom.name.upper())
                    if key in atoms:
                        msg = f"Alternate/duplicate coordinate identity requires explicit handling: {key}"
                        raise ValueError(msg)
                    if not all(math.isfinite(value) for value in (atom.pos.x, atom.pos.y, atom.pos.z)):
                        msg = f"Nonfinite coordinate: {key}"
                        raise ValueError(msg)
                    atoms[key] = atom.pos
    return atoms


def _direct_restraints(path: Path, code: str) -> list[dict]:
    if code == "nm-res-cya" and path.suffix == ".upl":
        return _cyana_restraints(path.read_text(encoding="utf-8"))
    if code in {"nm-res-cns", "nm-res-xpl"} and path.suffix == ".tbl":
        return _cns_restraints(path.read_text(encoding="utf-8"))
    msg = "restraint geometry and atom mapping"
    raise UnsupportedSourceSemanticsError(msg)


def _distance_consistency(packet: Path, entries: list[dict]) -> tuple[list[str], list[str]]:
    coordinates = [packet / row["path"] for row in entries if row.get("purpose") == "coordinates"]
    if not coordinates:
        return [], ["coordinate-dependent consistency: no model supplied"]
    atoms = _coordinate_positions(coordinates)
    errors, unverified = [], []
    for row in entries:
        if row.get("purpose") != "restraints":
            continue
        path = packet / row["path"]
        try:
            restraints = _direct_restraints(path, row.get("upload_code", ""))
        except UnsupportedSourceSemanticsError as exc:
            unverified.append(f"{row['path']}: {exc}")
            continue
        for index, restraint in enumerate(restraints, 1):
            missing = [key for key in (*restraint["left"], *restraint["right"]) if key not in atoms]
            if missing:
                unverified.append(f"{row['path']}:{index}: unresolved nomenclature/atom selections {missing}")
                continue
            if len(restraint["left"]) != 1 or len(restraint["right"]) != 1:
                unverified.append(f"{row['path']}:{index}: ambiguous-restraint averaging and geometry")
                continue
            distance = atoms[restraint["left"][0]].dist(atoms[restraint["right"][0]])
            upper = float(restraint["upper"])
            if distance > upper:
                errors.append(f"{row['path']}:{index}: distance {distance:.3f} A exceeds upper bound {upper:.3f} A")
    return errors, unverified


def audit_packet(packet: Path) -> PacketReview:
    manifest_path = packet / "packet.json"
    manifest = json.loads(manifest_path.read_text())
    digest = hashlib.sha256(manifest_path.read_bytes()).hexdigest()
    integrity = verify_integrity(packet, manifest)
    if integrity:
        return PacketReview(packet.name, digest, (), tuple(integrity), (), ("source checks blocked by integrity",))
    entries = manifest["files"]
    reviews = tuple(
        _review(packet / row["path"], row.get("source", ""), row.get("upload_code", ""), row["path"]) for row in entries
    )
    unknown = [
        "physical chemistry and ensemble quality",
        "restraints other than direct upper distances and peak/assignment correspondence",
    ]
    if manifest.get("generated_reference"):
        unknown.append("generated reference is an atom inventory; physical model validity has not been established")
    try:
        errors, unchecked = _distance_consistency(packet, entries)
        unknown.extend(unchecked)
    except (ValueError, RuntimeError) as exc:
        errors = [f"Coordinate/restraint consistency check: {exc}"]
    return PacketReview(packet.name, digest, reviews, (), tuple(errors), tuple(unknown))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="Built packet suite")
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    packets = sorted(path.parent for path in args.out.glob("*/packet.json"))
    reviews = [audit_packet(packet) for packet in packets]
    result = {
        "packets": [asdict(review) for review in reviews],
        "counts": dict(
            Counter(
                "failed"
                if review.integrity_errors or review.consistency_errors or any(s.errors for s in review.sources)
                else "unverified"
                for review in reviews
            )
        ),
        "qualified": 0,
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result["counts"], sort_keys=True))
    return 1 if reviews else 2


if __name__ == "__main__":
    raise SystemExit(main())
