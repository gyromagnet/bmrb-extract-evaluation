"""Independent explicit-assignment shift profile; never a deposition certificate.

Supports one A/G peptide chain and one list, explicit atoms and ambiguity code 1.
Every admitted source field has a stated interpretation. Other source constructs
fail closed. The CLI additionally requires hash-bound native attempt evidence.
"""

from __future__ import annotations

import operator
from collections import Counter
from dataclasses import dataclass, replace
from decimal import Decimal, InvalidOperation
from typing import TYPE_CHECKING, TypedDict

from bmrb_extract_evaluation.corpus_shift_preservation import Token, _is_control, _Lexer
from bmrb_extract_evaluation.packet_semantics import Table, _star_loop

if TYPE_CHECKING:
    from pathlib import Path


class ShiftProfileError(ValueError):
    """A source or result violates the declared explicit-assignment profile."""


@dataclass
class Frame:
    """Frame-scoped scalars and loops; pointers cannot cross lists accidentally."""

    name: str
    scalars: dict[str, str]
    loops: dict[str, Table]


@dataclass(frozen=True)
class Shift:
    """Canonical observation, including identity, uncertainty and multiplicity."""

    identifier: str
    sequence: str
    residue: str
    atom: str
    element: str
    isotope: str
    value: Decimal
    uncertainty: Decimal | str
    ambiguity: str
    value_scale: int
    uncertainty_scale: int | None


@dataclass(frozen=True)
class Snapshot:
    """A single explicit list with a resolved molecule and retained metadata."""

    sequence: tuple[tuple[str, str], ...]
    shifts: tuple[Shift, ...]
    metadata: tuple[tuple[str, str], ...]


# Explicit CCD/IUPAC atom names used by these constructed controls. This is a
# closed ALA/GLY profile, not a general residue/atom dictionary.
ATOMS = {
    "ALA": {
        "H": ("H", "1"),
        "HA": ("H", "1"),
        "HB1": ("H", "1"),
        "HB2": ("H", "1"),
        "HB3": ("H", "1"),
        "N": ("N", "15"),
        "CA": ("C", "13"),
    },
    "GLY": {"H": ("H", "1"), "HA2": ("H", "1"), "HA3": ("H", "1"), "N": ("N", "15"), "CA": ("C", "13")},
}
PROFILE_FRAME_COUNT = 3
NEF_META = {
    "format_name": "source_data_format",
    "format_version": "source_data_format_version",
    "program_name": "generated_software_name",
    "program_version": "generated_software_version",
    "creation_date": "generated_date",
    "uuid": "uuid",
}
STAR_SOURCE_SCALARS = {
    "entity.entry_id",
    "entity.sf_id",
    "assembly.paramagnetic",
    "assembly.sf_id",
    "assigned_chem_shift_list.entry_id",
    "assigned_chem_shift_list.sf_id",
    "assigned_chem_shift_list.sample_condition_list_id",
    "assigned_chem_shift_list.chem_shift_reference_id",
    "entity.sf_category",
    "entity.sf_framecode",
    "entity.id",
    "entity.name",
    "entity.type",
    "entity.polymer_type",
    "entity.polymer_seq_one_letter_code",
    "assembly.sf_category",
    "assembly.sf_framecode",
    "assembly.entry_id",
    "assembly.id",
    "assembly.name",
    "assigned_chem_shift_list.sf_category",
    "assigned_chem_shift_list.sf_framecode",
    "assigned_chem_shift_list.id",
}
STAR_SOURCE_COLUMNS = {
    "entity_comp_index": {"id", "auth_seq_id", "comp_id", "entry_id", "entity_id"},
    "entity_assembly": {
        "id",
        "entity_assembly_name",
        "entity_id",
        "entity_label",
        "asym_id",
        "pdb_chain_id",
        "entry_id",
        "assembly_id",
    },
    "atom_chem_shift": {
        "id",
        "entity_assembly_id",
        "entity_id",
        "comp_index_id",
        "seq_id",
        "comp_id",
        "atom_id",
        "atom_type",
        "atom_isotope_number",
        "val",
        "val_err",
        "ambiguity_code",
        "assigned_chem_shift_list_id",
    },
}
NEF_SOURCE_COLUMNS = {
    "nef_sequence": {"index", "chain_code", "sequence_code", "residue_name", "linking", "residue_variant"},
    "nef_chemical_shift": {
        "chain_code",
        "sequence_code",
        "residue_name",
        "atom_name",
        "value",
        "value_uncertainty",
        "element",
        "isotope_number",
    },
}


# Closed target vocabulary; additional scientific metadata needs a new profile.
OUTPUT_SCALARS = (
    frozenset([
        "assembly.entry_id",
        "assembly.id",
        "assembly.name",
        "assembly.paramagnetic",
        "assembly.sf_category",
        "assembly.sf_framecode",
        "assembly.sf_id",
        "assigned_chem_shift_list.chem_shift_reference_id",
        "assigned_chem_shift_list.chem_shift_reference_label",
        "assigned_chem_shift_list.data_file_name",
        "assigned_chem_shift_list.entry_id",
        "assigned_chem_shift_list.id",
        "assigned_chem_shift_list.sample_condition_list_id",
        "assigned_chem_shift_list.sample_condition_list_label",
        "assigned_chem_shift_list.sf_category",
        "assigned_chem_shift_list.sf_framecode",
        "assigned_chem_shift_list.sf_id",
        "deposited_data_files.atomic_coordinate_file_name",
        "deposited_data_files.atomic_coordinate_file_syntax",
        "deposited_data_files.constraint_file_name",
        "deposited_data_files.constraint_file_syntax",
        "deposited_data_files.entry_id",
        "deposited_data_files.id",
        "deposited_data_files.precheck_flag",
        "deposited_data_files.sf_category",
        "deposited_data_files.sf_framecode",
        "deposited_data_files.validate_flag",
        "entity.entry_id",
        "entity.id",
        "entity.name",
        "entity.polymer_common_type",
        "entity.polymer_seq_one_letter_code",
        "entity.polymer_type",
        "entity.sf_category",
        "entity.sf_framecode",
        "entity.sf_id",
        "entity.thiol_state",
        "entity.type",
        "entry.generated_date",
        "entry.generated_software_name",
        "entry.generated_software_version",
        "entry.id",
        "entry.nmr_star_version",
        "entry.sf_category",
        "entry.sf_framecode",
        "entry.signature",
        "entry.signed_by",
        "entry.source_data_format",
        "entry.source_data_format_version",
        "entry.uuid",
    ])
    | STAR_SOURCE_SCALARS
)


def require(*, condition: bool, message: str) -> None:
    """Reject unchecked or contradictory semantics without a success fallback."""
    if not condition:
        raise ShiftProfileError(message)


def frames(path: Path) -> tuple[Frame, ...]:
    """Read exactly one bounded STAR block and reject duplicate or stray content."""
    tokens = _Lexer(path.read_text(encoding="utf-8")).tokenize()
    require(
        condition=bool(tokens) and tokens[0].bare and tokens[0].value.lower().startswith("data_"),
        message="One data block required",
    )
    result: list[Frame] = []
    current: Frame | None = None
    index = 1
    while index < len(tokens):
        token = tokens[index]
        value = token.value.lower()
        require(condition=token.bare, message=f"Unexpected standalone value at line {token.line}")
        if value.startswith("save_") and value != "save_":
            require(
                condition=current is None and value[5:] not in {f.name for f in result},
                message="Duplicate/nested saveframe",
            )
            current = Frame(value[5:], {}, {})
        elif value == "save_":
            require(condition=current is not None, message="Unmatched saveframe close")
            if current is not None:
                result.append(current)
            current = None
        else:
            require(condition=current is not None, message="All profile data must belong to a saveframe")
            if current is not None:
                index = _frame_item(path, tokens, index, current)
        index += 1
    require(condition=current is None and bool(result), message="Unclosed or missing saveframe")
    return tuple(result)


def _frame_item(path: Path, tokens: list[Token], index: int, frame: Frame) -> int:
    token = tokens[index]
    value = token.value.lower()
    if value == "loop_":
        table, end = _star_loop(tokens, index, path)
        require(
            condition=end < len(tokens) and tokens[end].value.lower() == "stop_", message="Explicit loop stop required"
        )
        require(condition=table.category not in frame.loops, message="Duplicate loop category")
        frame.loops[table.category] = table
        return end
    require(
        condition=value.startswith("_") and "." in value and index + 1 < len(tokens),
        message="Unexpected STAR construct",
    )
    require(
        condition=not _is_control(tokens[index + 1]) and value[1:] not in frame.scalars,
        message="Missing/duplicate scalar",
    )
    frame.scalars[value[1:]] = tokens[index + 1].value
    return index + 1


def scalar(frame: Frame, category: str, name: str) -> str:
    """Require a declared scalar rather than silently supplying a default."""
    key = category + "." + name
    require(condition=key in frame.scalars, message=f"Missing {key}")
    return frame.scalars[key]


def rows(frame: Frame, category: str) -> tuple[dict[str, str], ...]:
    """Return a nonempty loop in the expected enclosing frame."""
    require(condition=category in frame.loops, message=f"Missing loop {category}")
    result = frame.loops[category].rows
    require(condition=bool(result), message=f"Empty loop {category}")
    return result


def one(document: tuple[Frame, ...], category: str) -> Frame:
    """Require one frame of a category, including its framecode correspondence."""
    found = [f for f in document if f.scalars.get(category + ".sf_category")]
    require(condition=len(found) == 1, message=f"Exactly one {category} frame required")
    frame = found[0]
    categories = {
        "entity": "entity",
        "assembly": "assembly",
        "assigned_chem_shift_list": "assigned_chemical_shifts",
        "entry": "entry_information",
    }
    require(
        condition=scalar(frame, category, "sf_category") == categories.get(category, category),
        message="Saveframe category mismatch",
    )
    require(condition=scalar(frame, category, "sf_framecode").lower() == frame.name, message="Framecode mismatch")
    return frame


def number(value: str, *, uncertainty: bool = False) -> Decimal | str:
    """Retain the two missing-value markers; never turn missing into zero."""
    if uncertainty and value in {".", "?"}:
        return value
    try:
        result = Decimal(value)
    except InvalidOperation as exc:
        msg = f"Non-numeric observation: {value}"
        raise ShiftProfileError(msg) from exc
    require(
        condition=result.is_finite() and (not uncertainty or result >= 0),
        message=f"Invalid numeric observation: {value}",
    )
    return result


def observation(
    identifier: str,
    seq: str,
    residue: str,
    atom: str,
    element: str,
    isotope: str,
    value: str,
    error: str,
    ambiguity: str,
) -> Shift:
    """Validate an explicit atom and isotope against the closed residue profile."""
    require(condition=identifier.isdigit() and int(identifier) > 0, message="Positive observation ID required")
    require(
        condition=ATOMS.get(residue, {}).get(atom) == (element, isotope),
        message=f"Atom/isotope mismatch: {residue}.{atom}/{element}{isotope}",
    )
    require(condition=ambiguity == "1", message="Only explicit ambiguity-code-1 assignments are qualified")
    amount = number(value)
    require(condition=isinstance(amount, Decimal), message="Finite value required")
    if not isinstance(amount, Decimal):
        msg = "Finite value required"
        raise ShiftProfileError(msg)
    uncertainty_value = number(error, uncertainty=True)
    return Shift(
        identifier,
        seq,
        residue,
        atom,
        element,
        isotope,
        amount,
        uncertainty_value,
        ambiguity,
        _scale(amount),
        _scale(uncertainty_value) if isinstance(uncertainty_value, Decimal) else None,
    )


def _scale(value: Decimal) -> int:
    exponent = value.as_tuple().exponent
    require(condition=isinstance(exponent, int), message="Finite decimal precision required")
    if not isinstance(exponent, int):
        msg = "Finite decimal precision required"
        raise ShiftProfileError(msg)
    return exponent


def _closed_source(document: tuple[Frame, ...], *, nef: bool) -> None:
    columns = NEF_SOURCE_COLUMNS if nef else STAR_SOURCE_COLUMNS
    for frame in document:
        _frame_layout(frame, nef=nef)
        allowed = STAR_SOURCE_SCALARS
        if nef:
            allowed = {
                f"{category}.{field}"
                for category in ("nef_nmr_meta_data", "nef_molecular_system", "nef_chemical_shift_list")
                for field in ("sf_category", "sf_framecode")
            }
            allowed |= {"nef_nmr_meta_data." + field for field in NEF_META}
        require(condition=set(frame.scalars) <= allowed, message="Source scalars outside qualified profile")
        for category, table in frame.loops.items():
            require(
                condition=category in columns
                and all(set(row) - {"sf_id", "entry_id"} == columns[category] - {"entry_id"} for row in table.rows),
                message=f"Source columns outside profile: {category}",
            )


def _validate(snapshot: Snapshot) -> Snapshot:
    require(
        condition=snapshot.sequence == (("1", "ALA"), ("2", "GLY")),
        message="Profile requires the declared ALA/GLY sequence",
    )
    sequence = dict(snapshot.sequence)
    require(condition=bool(snapshot.shifts), message="Empty chemical shift list")
    require(
        condition=len({s.identifier for s in snapshot.shifts}) == len(snapshot.shifts),
        message="Duplicate observation IDs",
    )
    require(
        condition=all(sequence.get(s.sequence) == s.residue for s in snapshot.shifts),
        message="Broken shift-to-residue reference",
    )
    return snapshot


def _nef(document: tuple[Frame, ...]) -> Snapshot:
    _closed_source(document, nef=True)
    require(
        condition=len(document) == PROFILE_FRAME_COUNT, message="NEF shift-only profile requires exactly three frames"
    )
    meta = one(document, "nef_nmr_meta_data")
    require(
        condition=scalar(meta, "nef_nmr_meta_data", "format_name") == "nmr_exchange_format"
        and scalar(meta, "nef_nmr_meta_data", "format_version") == "1.1",
        message="NEF version mismatch",
    )
    molecular = one(document, "nef_molecular_system")
    seq = tuple(sorted(rows(molecular, "nef_sequence"), key=operator.itemgetter("index")))
    require(
        condition=[(r["index"], r["chain_code"], r["linking"], r["residue_variant"]) for r in seq]
        == [("1", "A", "start", "."), ("2", "A", "end", ".")],
        message="NEF sequence index/linking/variant mismatch",
    )
    frame = one(document, "nef_chemical_shift_list")
    shifts = []
    for index, row in enumerate(rows(frame, "nef_chemical_shift"), 1):
        require(condition=row["chain_code"] == "A", message="Unresolved NEF chain")
        shifts.append(
            observation(
                str(index),
                row["sequence_code"],
                row["residue_name"],
                row["atom_name"],
                row["element"],
                row["isotope_number"],
                row["value"],
                row["value_uncertainty"],
                "1",
            )
        )
    metadata = [(target, scalar(meta, "nef_nmr_meta_data", key)) for key, target in NEF_META.items()]
    metadata.append(("list_framecode", frame.name))
    return _validate(
        Snapshot(
            tuple(sorted((r["sequence_code"], r["residue_name"]) for r in seq)), tuple(shifts), tuple(sorted(metadata))
        )
    )


def _star_sequence(document: tuple[Frame, ...]) -> tuple[tuple[tuple[str, str], ...], list[tuple[str, str]]]:
    entity = one(document, "entity")
    require(condition=scalar(entity, "entity", "id") == "1", message="Entity ID mismatch")
    metadata = [
        ("entity." + key, scalar(entity, "entity", key))
        for key in ("name", "type", "polymer_type", "polymer_seq_one_letter_code")
    ]
    require(
        condition=dict(metadata)["entity.type"] == "polymer"
        and dict(metadata)["entity.polymer_type"] == "polypeptide(L)"
        and dict(metadata)["entity.polymer_seq_one_letter_code"].strip() == "AG",
        message="Polymer metadata mismatch",
    )
    seq = rows(entity, "entity_comp_index")
    require(
        condition=all(r["entity_id"] == "1" and r["auth_seq_id"] == r["id"] for r in seq),
        message="Entity/author numbering mismatch",
    )
    assembly = one(document, "assembly")
    links = rows(assembly, "entity_assembly")
    require(condition=len(links) == 1, message="One assembly chain required")
    link = links[0]
    require(
        condition=(
            link["id"],
            link["entity_id"],
            link["asym_id"],
            link["pdb_chain_id"],
            link["entity_label"],
            link["assembly_id"],
        )
        == ("1", "1", "A", "A", "$" + entity.name, scalar(assembly, "assembly", "id")),
        message="Broken entity/assembly reference",
    )
    if "assembly.paramagnetic" in assembly.scalars:
        require(
            condition=scalar(assembly, "assembly", "paramagnetic") == "no",
            message="Only the declared diamagnetic control is supported",
        )
        metadata.append(("assembly.paramagnetic", "no"))
    metadata += [
        ("assembly.name", scalar(assembly, "assembly", "name")),
        ("entity_assembly.name", link["entity_assembly_name"]),
    ]
    return tuple((r["id"], r["comp_id"]) for r in seq), metadata


def _star(document: tuple[Frame, ...], *, source: bool, nef_origin: bool = False) -> Snapshot:
    if source:
        _closed_source(document, nef=False)
        require(
            condition=len(document) == PROFILE_FRAME_COUNT,
            message="STAR source requires exactly three supported frames",
        )
    frame = one(document, "assigned_chem_shift_list")
    require(condition=scalar(frame, "assigned_chem_shift_list", "id") == "1", message="List identity changed")
    _optional_references(document, frame)
    _entry_identity(document, source=source)
    _saveframe_identity(document)
    if nef_origin:
        molecular = one(document, "assembly")
        seq = rows(molecular, "chem_comp_assembly")
        require(
            condition=[
                (
                    r["entity_assembly_id"],
                    r["auth_asym_id"],
                    r["auth_seq_id"],
                    r["auth_comp_id"],
                    r["auth_variant_id"],
                    r["sequence_linking"],
                    r["nef_index"],
                )
                for r in seq
            ]
            == [("1", "A", "1", "ALA", ".", "start", "1"), ("1", "A", "2", "GLY", ".", "end", "2")],
            message="NEF molecular correspondence changed",
        )
        sequence = tuple((r["comp_index_id"], r["comp_id"]) for r in seq)
        meta = one(document, "entry")
        metadata = [(key, scalar(meta, "entry", key)) for key in NEF_META.values()]
        metadata.append(("list_framecode", frame.name))
    else:
        sequence, metadata = _star_sequence(document)
    shifts = tuple(
        _star_observation(row, nef_origin=nef_origin, source=source) for row in rows(frame, "atom_chem_shift")
    )
    return _validate(Snapshot(tuple(sorted(sequence)), shifts, tuple(sorted(metadata))))


def _entry_identity(document: tuple[Frame, ...], *, source: bool) -> None:
    if source:
        entry_id = scalar(one(document, "assembly"), "assembly", "entry_id")
    else:
        entry_id = scalar(one(document, "entry"), "entry", "id")
    require(condition=entry_id not in {".", "?"}, message="Missing entry identity")
    for frame in document:
        require(
            condition=all(value == entry_id for tag, value in frame.scalars.items() if tag.endswith(".entry_id")),
            message="Inconsistent entry identity",
        )
        require(
            condition=all(
                row["entry_id"] == entry_id for table in frame.loops.values() for row in table.rows if "entry_id" in row
            ),
            message="Broken row-to-entry reference",
        )


def _optional_references(document: tuple[Frame, ...], frame: Frame) -> None:
    for field, category in (
        ("sample_condition_list", "sample_condition_list"),
        ("chem_shift_reference", "chem_shift_reference"),
    ):
        identifier = frame.scalars.get("assigned_chem_shift_list." + field + "_id", ".")
        if identifier not in {".", "?"}:
            targets = [f for f in document if f.scalars.get(category + ".id") == identifier]
            require(condition=len(targets) == 1, message=f"Dangling {field}_id: {identifier}")


def _star_observation(row: dict[str, str], *, nef_origin: bool, source: bool) -> Shift:
    require(
        condition=row["assigned_chem_shift_list_id"] == "1"
        and row["entity_assembly_id"] == "1"
        and row["seq_id"] == row["comp_index_id"],
        message="Broken list/assembly/sequence pointer",
    )
    require(condition=row["entity_id"] in ({"1", "."} if not source else {"1"}), message="Broken entity pointer")
    expected_auth = {
        "auth_asym_id": "A",
        "auth_seq_id": row["seq_id"],
        "auth_comp_id": row["comp_id"],
        "auth_atom_id": row["atom_id"],
        "original_pdb_strand_id": "A",
        "original_pdb_residue_no": row["seq_id"],
        "original_pdb_residue_name": row["comp_id"],
        "original_pdb_atom_name": row["atom_id"],
    }
    for key, value in row.items():
        if key in expected_auth:
            require(
                condition=value in ({expected_auth[key]} if nef_origin else {expected_auth[key], ".", "?"}),
                message=f"Author identity changed: {key}",
            )
        elif key not in STAR_SOURCE_COLUMNS["atom_chem_shift"] | {"entry_id", "sf_id"}:
            require(condition=value in {".", "?"}, message=f"Unaccounted output shift field: {key}")
    return observation(
        row["id"],
        row["seq_id"],
        row["comp_id"],
        row["atom_id"],
        row["atom_type"],
        row["atom_isotope_number"],
        row["val"],
        row["val_err"],
        row["ambiguity_code"],
    )


class ProfileResult(TypedDict):
    """A bounded scientific verdict, separate from execution qualification."""

    profile: str
    profile_pass: bool
    full_deposition_qualified: bool
    units: str
    errors: list[str]


def compare(source: Path, output: Path) -> ProfileResult:
    """Check complete admitted shift facts, graph and metadata under one profile."""
    errors: list[str] = []
    try:
        _compare_snapshots(source, output)
    except (ValueError, KeyError, OSError) as exc:
        errors.append(str(exc))
    return {
        "profile": "explicit-shifts-v1",
        "profile_pass": not errors,
        "full_deposition_qualified": False,
        "units": "ppm (declared constructed-fixture profile)",
        "errors": errors,
    }


def _compare_snapshots(source: Path, output: Path) -> None:
    original = frames(source)
    nef = any("nef_nmr_meta_data.sf_category" in f.scalars for f in original)
    expected = _nef(original) if nef else _star(original, source=True)
    converted = frames(output)
    for frame in converted:
        _frame_layout(frame, nef=False)
    _output_layout(converted, nef_origin=nef)
    permitted = {
        "upload_data",
        "data_set",
        "datum",
        "entity_assembly",
        "entity_comp_index",
        "chem_comp_assembly",
        "atom_chem_shift",
    }
    require(condition=all(set(f.loops) <= permitted for f in converted), message="Unaccounted output data category")
    actual = _star(converted, source=False, nef_origin=nef)
    _statistics(converted, actual)
    require(condition=expected.sequence == actual.sequence, message="Sequence changed")
    require(condition=expected.metadata == actual.metadata, message="Source metadata changed")
    require(
        condition=Counter(replace(shift, identifier="generated") if nef else shift for shift in expected.shifts)
        == Counter(replace(shift, identifier="generated") if nef else shift for shift in actual.shifts),
        message="Shift loss/invention/duplication/assignment/value/uncertainty changed",
    )


def _frame_layout(frame: Frame, *, nef: bool) -> None:
    if not nef:
        require(
            condition=set(frame.scalars) <= OUTPUT_SCALARS, message="Output/source scalar outside qualified vocabulary"
        )
        for tag, expected in (
            ("entity.polymer_common_type", "protein"),
            ("entity.thiol_state", "not present"),
            ("entry.nmr_star_version", "3.2.6.0"),
        ):
            require(
                condition=tag not in frame.scalars or frame.scalars[tag] == expected,
                message=f"Unjustified derived metadata: {tag}",
            )
    categories = [key.removesuffix(".sf_category") for key in frame.scalars if key.endswith(".sf_category")]
    layout = {
        "entity": {"entity_comp_index"},
        "assembly": {"entity_assembly", "chem_comp_assembly"},
        "assigned_chem_shift_list": {"atom_chem_shift"},
        "entry": {"data_set", "datum"},
        "deposited_data_files": {"upload_data"},
    }
    if nef:
        layout = {
            "nef_nmr_meta_data": set(),
            "nef_molecular_system": {"nef_sequence"},
            "nef_chemical_shift_list": {"nef_chemical_shift"},
        }
    require(condition=len(categories) == 1 and categories[0] in layout, message="Unsupported/mixed saveframe category")
    require(condition=set(frame.loops) <= layout[categories[0]], message="Loop in wrong saveframe")


def _statistics(document: tuple[Frame, ...], snapshot: Snapshot) -> None:
    entry = one(document, "entry")
    counts = rows(entry, "datum")
    expected = Counter(f"{shift.isotope}{shift.element} chemical shifts" for shift in snapshot.shifts)
    observed = {row["type"]: int(row["count"]) for row in counts}
    require(
        condition=len(observed) == len(counts) and observed == expected, message="Derived scientific counts changed"
    )
    sets = rows(entry, "data_set")
    require(
        condition=len(sets) == 1 and sets[0]["type"] == "assigned_chemical_shifts" and sets[0]["count"] == "1",
        message="Derived list counts changed",
    )


def _saveframe_identity(document: tuple[Frame, ...]) -> None:
    identifiers = []
    for frame in document:
        declared = [value for tag, value in frame.scalars.items() if tag.endswith(".sf_id")]
        require(condition=len(declared) <= 1, message="Mixed saveframe identities")
        if declared:
            require(condition=declared[0].isdigit() and int(declared[0]) > 0, message="Invalid saveframe identity")
            identifiers.extend(declared)
        for table in frame.loops.values():
            require(
                condition=all("sf_id" not in row or declared == [row["sf_id"]] for row in table.rows),
                message="Broken loop-to-saveframe reference",
            )
    require(condition=len(identifiers) == len(set(identifiers)), message="Duplicate saveframe identifiers")


def _output_layout(document: tuple[Frame, ...], *, nef_origin: bool) -> None:
    expected = {
        "deposited_data_files": {"upload_data"},
        "entry": {"data_set", "datum"},
        "assembly": {"chem_comp_assembly"} if nef_origin else {"entity_assembly"},
        "assigned_chem_shift_list": {"atom_chem_shift"},
    }
    if not nef_origin:
        expected["entity"] = {"entity_comp_index"}
    found = []
    for frame in document:
        prefix = next(tag.removesuffix(".sf_category") for tag in frame.scalars if tag.endswith(".sf_category"))
        require(
            condition=prefix in expected and set(frame.loops) == expected[prefix],
            message="Invented or missing output molecular/data content",
        )
        found.append(prefix)
    require(
        condition=Counter(found) == Counter(dict.fromkeys(expected, 1)), message="Invented or missing output frames"
    )
