"""Strict semantic assertions for controlled NMR submission packets.

Uses Gemmi for CIF and an independent bounded tokenizer for STAR loops. Never
asserts scientific validity from a converter exit code. Converted STAR files
must be passed explicitly, so a copied input cannot accidentally count as output.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

import gemmi

from bmrb_extract_evaluation.corpus_shift_preservation import Token, _is_control, _Lexer


class UnsupportedSourceSemanticsError(ValueError):
    """The bounded checker cannot interpret a source construct safely."""


@dataclass(frozen=True)
class Table:
    category: str
    rows: tuple[dict[str, str], ...]
    source: str


def _tables(paths: list[Path]) -> list[Table]:
    tables = []
    for path in paths:
        if path.suffix.casefold() in {".cif", ".mmcif"}:
            tables.extend(table for block in gemmi.cif.read_file(str(path)) for table in _block_tables(block, path))
        else:
            tables.extend(_star_tables(path))
    return tables


def _star_tables(path: Path) -> list[Table]:
    """Read the bounded STAR loop subset, including STAR saveframe references.

    Gemmi's CIF reader rejects valid STAR framecode values such as $entity_1.
    Reuse the independent record oracle's tokenizer rather than alter those values
    or make the converter emit CIF quoting. This is not full STAR conformance.
    """
    tokens = _Lexer(path.read_text(encoding="utf-8")).tokenize()
    result = []
    index = 0
    while index < len(tokens):
        if tokens[index].bare and tokens[index].value.casefold() == "loop_":
            table, index = _star_loop(tokens, index, path)
            result.append(table)
        else:
            index += 1
    return result


def _star_loop(tokens: list[Token], start: int, path: Path) -> tuple[Table, int]:
    index = start + 1
    tags = []
    while index < len(tokens) and tokens[index].bare and tokens[index].value.startswith("_"):
        tags.append(tokens[index].value.casefold())
        index += 1
    categories = {tag.split(".", 1)[0] for tag in tags}
    if not tags or len(categories) != 1 or any("." not in tag for tag in tags):
        msg = f"Unsupported STAR loop header at line {tokens[start].line}"
        raise ValueError(msg)
    values = []
    while index < len(tokens) and not _is_control(tokens[index]):
        values.append(tokens[index].value)
        index += 1
    width = len(tags)
    if len(values) % width:
        msg = f"Unaligned STAR loop at line {tokens[start].line}: {tags[0]}"
        raise ValueError(msg)
    names = [tag.split(".", 1)[1] for tag in tags]
    if len(set(names)) != len(names):
        msg = f"Duplicate STAR loop tag at line {tokens[start].line}"
        raise ValueError(msg)
    rows = tuple(
        dict(zip(names, values[offset : offset + width], strict=True)) for offset in range(0, len(values), width)
    )
    return Table(tags[0].split(".", 1)[0].lstrip("_"), rows, str(path)), index


def _block_tables(block: gemmi.cif.Block, path: Path) -> list[Table]:
    tables: list[Table] = []
    for item in block:
        if item.frame is not None:
            tables.extend(_block_tables(item.frame, path))
        if item.loop is not None:
            table = _loop_table(item.loop, path)
            if table is not None:
                tables.append(table)
    return tables


def _loop_table(loop: gemmi.cif.Loop, path: Path) -> Table | None:
    tags = [tag.casefold() for tag in loop.tags]
    if not tags or any("." not in tag for tag in tags):
        return None
    categories = {tag.split(".", 1)[0] for tag in tags}
    if len(categories) != 1:
        return None
    values = list(loop.values)
    width = len(tags)
    if len(values) % width:
        msg = f"Unaligned STAR loop in {path}: {tags[0]}"
        raise ValueError(msg)
    rows = tuple(
        {
            tag.split(".", 1)[1]: value if value in {".", "?"} else gemmi.cif.as_string(value)
            for tag, value in zip(tags, values[index : index + width], strict=True)
        }
        for index in range(0, len(values), width)
    )
    return Table(tags[0].split(".", 1)[0].lstrip("_"), rows, str(path))


def _defined(value: str | None) -> bool:
    return value is not None and value not in {".", "?", ""}


def _get(row: dict[str, str], *names: str) -> str | None:
    for name in names:
        value = row.get(name)
        if _defined(value):
            return value
    return None


def _num(s: str | None) -> Decimal | None:
    try:
        value = Decimal(s) if s is not None and _defined(s) else None
        return value if value is not None and value.is_finite() else None
    except InvalidOperation:
        return None


def _canonical_shift(row: dict[str, str]) -> tuple[str, str, str, str, Decimal] | None:
    eid = _get(row, "entity_assembly_id", "entity_id")
    seq = _get(row, "seq_id", "comp_index_id", "auth_seq_id")
    comp = _get(row, "comp_id", "auth_comp_id")
    atom = _get(row, "atom_id", "auth_atom_id")
    val = _num(_get(row, "val", "chem_shift_val"))
    if eid is None:
        return None
    if seq is None:
        return None
    if comp is None:
        return None
    if atom is None:
        return None
    if val is None:
        return None
    return (eid, seq, comp.upper(), atom.upper(), val)


def _source_rows(packet: Path, manifest: dict[str, Any], purpose: str) -> list[Path]:
    return [
        packet / entry["path"] for entry in manifest["files"] if entry.get("purpose") == purpose and entry.get("path")
    ]


def verify_integrity(packet: Path, manifest: dict[str, Any]) -> list[str]:
    problems = []
    for entry in manifest["files"]:
        name = entry.get("path")
        if not name:
            problems.append(f"Missing source input: {entry.get('name')}")
            continue
        source = (packet / name).resolve()
        if not source.is_relative_to(packet.resolve()):
            problems.append(f"Unsafe packet path: {name}")
            continue
        if not source.is_file():
            problems.append(f"Input not present: {source}")
            continue
        expected = entry.get("sha256")
        if not expected:
            problems.append(f"Missing manifest SHA-256: {name}")
        elif hashlib.sha256(source.read_bytes()).hexdigest() != expected:
            problems.append(f"Manifest SHA-256 mismatch: {name}")
    return problems


def compare_shifts(packet: Path, manifest: dict[str, Any], output: list[Table]) -> dict[str, Any]:
    paths = _source_rows(packet, manifest, "chemical_shifts")
    if not paths:
        return {"checked": False, "errors": [], "reason": "No separate chemical shift file"}
    expected_tables = _tables(paths)
    expected_rows = [r for t in expected_tables if t.category == "atom_chem_shift" for r in t.rows]
    found_rows = [r for t in output if t.category == "atom_chem_shift" for r in t.rows]
    expected = Counter(x for r in expected_rows if (x := _canonical_shift(r)) is not None)
    observed = Counter(x for r in found_rows if (x := _canonical_shift(r)) is not None)
    missing = expected - observed
    extra = observed - expected
    errors = []
    if not expected_rows:
        errors.append("Source has no _Atom_chem_shift loop")
    if sum(expected.values()) != len(expected_rows):
        errors.append("Source has incomplete chemical-shift identities")
    if missing:
        errors.append(
            f"Converted chemical shifts missing or changed: {sum(missing.values())} rows; examples={list(missing)[:4]}"
        )
    if extra:
        errors.append(
            f"Converted chemical shifts added or duplicated: {sum(extra.values())} rows; examples={list(extra)[:4]}"
        )
    if not found_rows:
        errors.append("No converted _Atom_chem_shift records")
    return {
        "checked": True,
        "source_records": len(expected_rows),
        "converted_records": len(found_rows),
        "errors": errors,
    }


def _xeasy_expected(path: Path) -> tuple[list[dict[str, Any]], list[str]]:
    peaks, errors = [], []
    text = path.read_text(encoding="utf-8")
    headers = re.findall(r"(?im)^#\s*Number of dimensions\s+(\d+)\s*$", text)
    if headers != ["3"]:
        errors.append("XEASY requires one '# Number of dimensions 3' header for this 3D control")
    for lineno, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        row = line.split()
        if len(row) != XEASY_COLUMNS:
            errors.append(f"XEASY line {lineno}: expected 13 columns, got {len(row)}")
            continue
        try:
            peak = {"id": int(row[0]), "positions": tuple(Decimal(v) for v in row[1:4]), "volume": Decimal(row[6])}
        except (InvalidOperation, ValueError):
            errors.append(f"XEASY line {lineno}: invalid positions or volume")
            continue
        if any(not value.is_finite() for value in (*peak["positions"], peak["volume"])):
            errors.append(f"XEASY line {lineno}: nonfinite observation")
            continue
        peaks.append(peak)
    return peaks, errors


def _matching_number(value: Decimal | None, target: Decimal, tol: Decimal = Decimal("0.001")) -> bool:
    return value is not None and abs(value - target) <= tol


type PeakObservations = dict[str, list[tuple[tuple[Decimal, ...], Decimal | None]]]
PEAK_DIMENSIONS = 3
XEASY_COLUMNS = 13
CYANA_COLUMNS = 7
CNS_DISTANCE_FIELDS = 3
CNS_ENDPOINTS = 2


def _flattened_peaks(flattened: list[dict[str, str]], errors: list[str]) -> PeakObservations:
    observed: PeakObservations = defaultdict(list)
    for row in flattened:
        ident = _get(row, "index_id", "id")
        positions = tuple(_num(_get(row, f"position_{i}")) for i in (1, 2, 3))
        volume = _num(_get(row, "volume", "volume_val"))
        if ident is None or any(value is None for value in positions):
            errors.append(f"Incomplete _Peak_row_format row: id={ident}, positions={positions}")
            continue
        observed[ident].append((tuple(value for value in positions if value is not None), volume))
    return observed


def _peak_positions(char_rows: list[dict[str, str]], errors: list[str]) -> dict[str, dict[int, Decimal]]:
    positions: dict[str, dict[int, Decimal]] = defaultdict(dict)
    for row in char_rows:
        ident = _get(row, "peak_id")
        dim = _get(row, "spectral_dim_id")
        ppm = _num(_get(row, "chem_shift_val", "position_val"))
        if ident is None or dim is None or ppm is None:
            continue
        try:
            dimension = int(dim)
        except ValueError:
            continue
        if dimension in positions[ident] and positions[ident][dimension] != ppm:
            errors.append(f"Peak {ident}: conflicting position for dimension {dimension}")
        positions[ident][dimension] = ppm
    return positions


def _split_peaks(
    peak_rows: list[dict[str, str]],
    char_rows: list[dict[str, str]],
    general_rows: list[dict[str, str]],
    errors: list[str],
) -> PeakObservations:
    observed: PeakObservations = defaultdict(list)
    intensities: dict[str, list[Decimal | None]] = defaultdict(list)
    positions: dict[str, dict[int, Decimal]] = defaultdict(dict)
    for row in (*peak_rows, *general_rows):
        ident = _get(row, "peak_id", "id")
        if ident is not None:
            intensities[ident].append(_num(_get(row, "volume_val", "volume")))
    positions = _peak_positions(char_rows, errors)
    for row in peak_rows:
        ident = _get(row, "id", "peak_id")
        if ident is None:
            errors.append("Missing identity in _Peak row")
            continue
        dims = positions.get(ident, {})
        if set(dims) != {1, 2, 3}:
            errors.append(f"Peak {ident}: expected exactly dimensions 1, 2, 3 (seen={dims})")
            continue
        # Conventionally each _Peak has one volume; _Peak_general_char
        # is permitted only as an alternative, not evidence of duplicates.
        vols = [v for v in intensities.get(ident, []) if v is not None]
        volume = vols[0] if vols else None
        if len(set(vols)) > 1:
            errors.append(f"Peak {ident}: conflicting volume values {vols}")
        observed[ident].append((tuple(dims[i] for i in (1, 2, 3)), volume))

    return observed


def _compare_peak_records(expected: list[dict], observed: PeakObservations, errors: list[str]) -> None:
    expected_ids = Counter(str(peak["id"]) for peak in expected)
    observed_ids = Counter({ident: len(rows) for ident, rows in observed.items()})
    for peak in expected:
        ident = str(peak["id"])
        records = observed.get(ident, [])
        if len(records) != 1:
            errors.append(f"Peak {ident}: expected exactly one structured record, found {len(records)}")
            continue
        positions, volume = records[0]
        if volume is None or not _matching_number(volume, peak["volume"], Decimal("0.01")):
            errors.append(f"Peak {ident}: converted volume {peak['volume']} not verified (seen={volume})")
        if any(not _matching_number(positions[i], peak["positions"][i]) for i in range(3)):
            errors.append(f"Peak {ident}: positions differ from source (seen={positions})")
    if observed_ids != expected_ids:
        errors.append(
            f"Peak IDs or multiplicities differ: expected={dict(expected_ids)}, observed={dict(observed_ids)}"
        )
    if not observed:
        errors.append("No structured _Peak_row_format or _Peak records were found")


def compare_peaks(packet: Path, manifest: dict[str, Any], output: list[Table]) -> dict[str, Any]:
    inputs = _source_rows(packet, manifest, "peaks")
    codes = {entry.get("upload_code") for entry in manifest["files"] if entry.get("purpose") == "peaks"}
    auto_xeasy = all(
        str(entry.get("source", "")).endswith("/xeasy/noesy.peaks")
        for entry in manifest["files"]
        if entry.get("purpose") == "peaks"
    )
    sources = inputs if codes == {"nm-pea-xea"} or (codes == {"nm-pea-any"} and auto_xeasy) else []
    if not sources or len(sources) != len(inputs):
        return {"checked": False, "errors": [], "reason": "Some peak sources are not supported XEASY .peaks files"}
    expected = []
    errors = []
    for source in sources:
        peaks, failures = _xeasy_expected(source)
        expected.extend(peaks)
        errors.extend(f"{source.name}: {failure}" for failure in failures)

    # py-wwpdb_utils_nmr deliberately defaults to the *flattened* NMR-STAR
    # _Peak_row_format loop, rather than the split _Peak/_Peak_char loops.
    # Both are structured representations; do not call Peak_row_format raw text.
    flattened = [r for t in output if t.category == "peak_row_format" for r in t.rows]
    peak_rows = [r for t in output if t.category in {"peak", "spectral_peak"} for r in t.rows]
    char_rows = [r for t in output if t.category in {"peak_char", "spectral_peak_char"} for r in t.rows]
    general_rows = [r for t in output if t.category == "peak_general_char" for r in t.rows]
    representation = "peak_row_format" if flattened else "peak_and_peak_char" if peak_rows else "absent"

    # Refuse to silently choose a representation when two incompatible
    # structured representations occur in a single output.
    if flattened and (peak_rows or char_rows):
        errors.append(
            "Mixed _Peak_row_format and _Peak/_Peak_char representations; cannot certify unique peak identities"
        )
    observed = (
        _flattened_peaks(flattened, errors) if flattened else _split_peaks(peak_rows, char_rows, general_rows, errors)
    )
    _compare_peak_records(expected, observed, errors)
    return {
        "checked": True,
        "source_records": len(expected),
        "representation": representation,
        "converted_peak_row_format_records": len(flattened),
        "converted_peak_records": len(peak_rows),
        "converted_peak_char_records": len(char_rows),
        "errors": errors,
    }


def _normalized_atom(s: str) -> str:
    return "H" if s.upper() == "HN" else s.upper()


def _selection_end(text: str) -> int:
    depth = 0
    for index, char in enumerate(text):
        depth += (char == "(") - (char == ")")
        if depth == 0:
            return index + 1
    msg = f"Unbalanced CNS selection: {text}"
    raise ValueError(msg)


def _cns_selection(text: str) -> list[tuple[str, int, str]]:
    pattern = re.compile(r"segid\s+(\w+)\s+and\s+resid\s+(-?\d+)\s+and\s+name\s+(\w+)", re.IGNORECASE)
    matches = pattern.findall(text)
    remaining = re.sub(r"[()]|\bor\b", "", pattern.sub("", text), flags=re.IGNORECASE)
    if not matches or remaining.strip():
        msg = f"Unsupported CNS selection; no preservation claim: {text}"
        raise UnsupportedSourceSemanticsError(msg)
    return [(c.upper(), int(seq), _normalized_atom(atom)) for c, seq, atom in matches]


def _cns_restraints(text: str) -> list[dict[str, Any]]:
    result = []
    for raw_line in text.splitlines():
        line = raw_line.split("!", 1)[0].strip()
        if not line:
            continue
        if not line.lower().startswith("assign"):
            msg = f"Unsupported CNS record: {line}"
            raise UnsupportedSourceSemanticsError(msg)
        rest = line[len("assign") :].strip()
        selections = []
        for _ in range(CNS_ENDPOINTS):
            if not rest.startswith("("):
                msg = f"Missing CNS selection: {line}"
                raise ValueError(msg)
            end = _selection_end(rest)
            selections.append(_cns_selection(rest[:end]))
            rest = rest[end:].strip()
        values = rest.split()
        if len(values) != CNS_DISTANCE_FIELDS or any(_num(value) is None for value in values):
            msg = f"Unsupported CNS distance fields: {line}"
            raise ValueError(msg)
        center, minus, plus = (Decimal(value) for value in values)
        result.append({"left": selections[0], "right": selections[1], "upper": center + plus, "lower": center - minus})
    return result


def _cyana_restraints(text: str) -> list[dict[str, Any]]:
    result = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        items = line.split()
        if len(items) < CYANA_COLUMNS:
            msg = f"Unrecognized CYANA row: {line}"
            raise ValueError(msg)
        s1, _r1, a1, s2, _r2, a2, upper = items[:7]
        result.append({
            "left": [("A", int(s1), _normalized_atom(a1))],
            "right": [("A", int(s2), _normalized_atom(a2))],
            "upper": Decimal(upper),
            "lower": None,
        })
    return result


def _output_atom(row: dict[str, str], side: int) -> tuple[str, int, str] | None:
    chain = _get(row, f"auth_asym_id_{side}", f"asym_id_{side}")
    seq = _get(row, f"auth_seq_id_{side}", f"seq_id_{side}", f"comp_index_id_{side}")
    atom = _get(row, f"atom_id_{side}", f"auth_atom_id_{side}")
    if chain is None or seq is None or atom is None:
        return None
    try:
        return (chain.upper(), int(seq), _normalized_atom(atom))
    except ValueError:
        return None


def _check_restraint(item: dict, idx: int, actual_rows: list[dict[str, str]]) -> list[str]:
    errors: list[str] = []
    matches = []
    for row in actual_rows:
        a, b = _output_atom(row, 1), _output_atom(row, 2)
        if a is None or b is None:
            continue
        lr = (a in item["left"] and b in item["right"]) or (b in item["left"] and a in item["right"])
        upper = _num(_get(row, "distance_upper_bound_val", "upper_bound_val", "distance_val"))
        if lr and _matching_number(upper, item["upper"], Decimal("0.02")):
            matches.append((a, b))
    if not matches:
        errors.append(f"Restraint {idx}: atom-resolved endpoints and upper bound not verified: {item}")
    else:
        # An OR restraint must preserve each source alternative, not only one.
        errors.extend(
            f"Restraint {idx}: ambiguous atom alternative lost: {alternative}"
            for alternative in (*item["left"], *item["right"])
            if not any(alternative in pair for pair in matches)
        )
    return errors


def compare_restraints(packet: Path, manifest: dict[str, Any], output: list[Table]) -> dict[str, Any]:
    sources = _source_rows(packet, manifest, "restraints")
    codes = {entry.get("upload_code") for entry in manifest["files"] if entry.get("purpose") == "restraints"}
    if sources and (not codes <= {"nm-res-cya", "nm-res-cns", "nm-res-xpl"} or None in codes):
        return {"checked": False, "errors": [], "reason": "Some restraint source formats are unsupported"}
    expected = []
    for source in sources:
        if source.suffix == ".upl":
            expected.extend(_cyana_restraints(source.read_text()))
        elif source.suffix == ".tbl":
            expected.extend(_cns_restraints(source.read_text()))
    if not expected:
        return {"checked": False, "errors": [], "reason": "No supported CNS/CYANA source restraints"}
    actual_rows = [r for t in output if t.category == "gen_dist_constraint" for r in t.rows]
    errors = []
    for idx, item in enumerate(expected, 1):
        errors.extend(_check_restraint(item, idx, actual_rows))
    if not actual_rows:
        errors.append("No structured _Gen_dist_constraint records found")
    return {"checked": True, "source_constraints": len(expected), "converted_rows": len(actual_rows), "errors": errors}


def _coordinate_key(row: dict[str, str]) -> tuple[str, str, str, str] | None:
    chain = _get(row, "auth_asym_id", "label_asym_id")
    seq = _get(row, "auth_seq_id", "label_seq_id")
    comp = _get(row, "auth_comp_id", "label_comp_id")
    atom = _get(row, "auth_atom_id", "label_atom_id")
    if chain is None:
        return None
    if seq is None:
        return None
    if comp is None:
        return None
    if atom is None:
        return None
    return (chain.upper(), seq, comp.upper(), atom.upper())


def compare_coordinates(packet: Path, manifest: dict[str, Any], converted: list[Path]) -> dict[str, Any]:
    source_paths = _source_rows(packet, manifest, "coordinates")
    if not source_paths:
        return {"checked": False, "errors": [], "reason": "No input coordinates"}
    if not converted:
        return {"checked": False, "errors": [], "reason": "No converted coordinate files specified"}
    source_tables = _tables(source_paths)
    output_tables = _tables(converted)
    src_rows = [r for t in source_tables if t.category == "atom_site" for r in t.rows]
    dst_rows = [r for t in output_tables if t.category == "atom_site" for r in t.rows]
    src = Counter(_coordinate_key(row) for row in src_rows)
    dst = Counter(_coordinate_key(row) for row in dst_rows)
    src.pop(None, None)
    dst.pop(None, None)
    missing, extra = src - dst, dst - src
    errors = []
    if not src_rows or None in (_coordinate_key(row) for row in src_rows):
        errors.append("Source coordinates missing or contain incomplete _atom_site rows")
    if not dst_rows or None in (_coordinate_key(row) for row in dst_rows):
        errors.append("Converted coordinates missing or contain incomplete _atom_site rows")
    if missing:
        errors.append(
            f"Missing/changed converted coordinate atom identities: {sum(missing.values())}; "
            f"examples={list(missing)[:4]}"
        )
    if extra:
        errors.append(
            f"Unexpected/duplicated converted coordinate atom identities: {sum(extra.values())}; "
            f"examples={list(extra)[:4]}"
        )
    return {
        "checked": True,
        "source_atoms": len(src_rows),
        "converted_atoms": len(dst_rows),
        "geometry_checked": False,
        "errors": errors,
    }


def _artifact_errors(root: Path, artifacts: list[dict], converted: list[Path]) -> list[str]:
    errors = []
    recorded = {(root / row["path"]).resolve(): row for row in artifacts}
    for path in converted:
        resolved = path.resolve()
        row = recorded.get(resolved)
        if not resolved.is_relative_to(root.resolve()) or row is None:
            errors.append(f"Output is not an artifact of the recorded attempt: {path}")
            continue
        payload = path.read_bytes()
        if len(payload) != row["size"] or hashlib.sha256(payload).hexdigest() != row["sha256"]:
            errors.append(f"Recorded output hash or size differs: {path}")
    return errors


def _evidence_input_errors(observation: dict, inputs: list[dict]) -> list[str]:
    expected = Counter((row.get("purpose"), row.get("sha256")) for row in inputs)
    observed = Counter(
        (row.get("purpose"), row.get("sha256")) for row in observation.get("input_bundle", {}).get("files", [])
    )
    return [] if expected == observed else ["Recorded attempt input roles/hashes do not match this packet"]


def verify_evidence(
    evidence: Path,
    instance: str = "bmrb_local",
    *,
    converted: list[Path] | None = None,
    inputs: list[dict] | None = None,
) -> dict[str, Any]:
    ledger = evidence / "runs.jsonl"
    if not ledger.is_file():
        return {"checked": True, "errors": [f"No attempt ledger in {evidence}"]}
    runs = [json.loads(line) for line in ledger.read_text().splitlines() if line.strip()]
    if not runs:
        return {"checked": True, "errors": ["Empty attempt ledger"]}
    run = runs[-1]
    attempt = str(run["attempt_id"])
    root = (evidence / "attempts" / attempt).resolve()
    if not root.is_relative_to((evidence / "attempts").resolve()):
        return {"checked": True, "errors": ["Unsafe recorded attempt identity"]}
    progress = [json.loads(line) for line in (root / "status.jsonl").read_text().splitlines() if line.strip()]
    conversion = [p for p in progress if p.get("instance") == instance and p.get("stage") == "conversion.nmr"]
    validations = [p for p in progress if p.get("instance") == instance and p.get("stage") == "validation"]
    diagnostics = [
        p.get("detail", "")
        for p in progress
        if p.get("instance") == instance
        and p.get("stage") == "driver.diagnostic"
        and ("Error" in p.get("detail", "") or "Traceback" in p.get("detail", ""))
    ]
    problems = []
    if not conversion or conversion[-1].get("state") != "completed":
        problems.append("Conversion was not completed")
    if not validations or not re.search(r"\bok;\s*errors=0,\s*warnings=0\b", validations[-1].get("detail", "")):
        problems.append(f"Validation not OK: {validations[-1] if validations else 'missing'}")
    if diagnostics:
        problems.append("Native internal error diagnostics prevent a clean execution claim")
    observation = run.get("observations", {}).get(instance, {})
    if converted is not None:
        problems.extend(_artifact_errors(root, observation.get("artifacts", {}).get("files", []), converted))
    if inputs is not None:
        problems.extend(_evidence_input_errors(observation, inputs))
    return {
        "checked": True,
        "attempt": attempt,
        "errors": problems,
        "internal_diagnostics": diagnostics,
        "diagnostics_count": len(diagnostics),
    }


def verify(
    packet: Path, converted: list[Path], evidence: Path | None = None, coordinates: list[Path] | None = None
) -> dict[str, Any]:
    manifest = json.loads((packet / "packet.json").read_text())
    result: dict[str, Any] = {"packet": manifest.get("packet_id", packet.name)}
    result["integrity"] = {"checked": True, "errors": verify_integrity(packet, manifest)}
    if result["integrity"]["errors"]:
        result.update({"pass": False, "scientific_claim": "Packet integrity failed; source files were not inspected."})
        return result
    tables = _tables(converted)
    result["converted_files"] = [str(p) for p in converted]
    result["categories_found"] = sorted({t.category for t in tables})
    result["shifts"] = compare_shifts(packet, manifest, tables)
    result["peaks"] = compare_peaks(packet, manifest, tables)
    result["restraints"] = compare_restraints(packet, manifest, tables)
    result["coordinates"] = compare_coordinates(packet, manifest, coordinates or [])
    if evidence is not None:
        result["evidence"] = verify_evidence(
            evidence, converted=converted + (coordinates or []), inputs=manifest["files"]
        )
    role_to_section = {
        "chemical_shifts": "shifts",
        "peaks": "peaks",
        "restraints": "restraints",
        "coordinates": "coordinates",
    }
    required = {
        role_to_section[row["purpose"]]
        for row in manifest["files"]
        if row.get("path") and row.get("purpose") in role_to_section
    }
    # A partially implemented semantic validator must not certify formats it cannot inspect.
    unverified = sorted(
        {section for section in required if not result[section]["checked"]}
        | {
            str(row.get("purpose", "missing-purpose"))
            for row in manifest["files"]
            if row.get("purpose") not in role_to_section
        }
    )
    result["unverified_data_categories"] = unverified
    result["pass"] = (
        bool(required) and not unverified and not any(v.get("errors") for v in result.values() if isinstance(v, dict))
    )
    result["qualified"] = False
    result["unchecked_properties"] = [
        "full source and output dictionaries and producer semantics",
        "chemical-shift uncertainty, ambiguity, isotope and list correspondence",
        "peak assignments, uncertainty, dimensional metadata and units",
        "restraint weights, full bounds, multiplicity and ambiguous grouping",
        "coordinate geometry, occupancy, alternate conformers and model correspondence",
    ]
    result["scientific_claim"] = (
        "The implemented record subset matches. Unchecked properties prevent full scientific qualification."
        if result["pass"]
        else "Unverified or failed source-to-output record invariants."
    )
    return result


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--packet", type=Path, required=True, help="Packet directory containing packet.json")
    ap.add_argument(
        "--converted", type=Path, nargs="+", required=True, help="Actual generated STAR/NEF result files, not inputs"
    )
    ap.add_argument(
        "--evidence", type=Path, help="Optional evidence directory, requiring conversion completion and OK validation"
    )
    ap.add_argument(
        "--coordinates",
        type=Path,
        nargs="+",
        help="Actual converted coordinate mmCIF (for atom-inventory preservation)",
    )
    ap.add_argument("--report", type=Path, help="Optional JSON report path")
    args = ap.parse_args()
    try:
        result = verify(args.packet, args.converted, args.evidence, args.coordinates)
    except (OSError, ValueError, RuntimeError) as exc:
        result = {"pass": False, "errors": [str(exc)], "packet": str(args.packet)}
    body = json.dumps(result, indent=2, default=str) + "\n"
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(body)
    print(body, end="")
    return 0 if result["pass"] else 1


def inspect_main() -> None:
    """Print preserved structured output without applying scientific normalization."""
    parser = argparse.ArgumentParser(description=inspect_main.__doc__)
    parser.add_argument("converted", type=Path)
    parser.add_argument("--categories", nargs="+", default=["peak_row_format", "gen_dist_constraint"])
    args = parser.parse_args()
    rows = [
        {"category": table.category, "records": len(table.rows), "rows": list(table.rows)}
        for table in _tables([args.converted])
        if table.category in args.categories
    ]
    print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    raise SystemExit(main())
