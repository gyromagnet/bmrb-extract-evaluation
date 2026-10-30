"""Prepare immutable matched-source candidates and audit their correspondence.

This does not use converter reports to infer original source content. An identity
shift view retains every original byte and is accepted only for the explicitly
supported metadata/chemical-shift profile. Geometry and producer semantics are
separate qualification dimensions.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from dataclasses import asdict, dataclass
from pathlib import Path

import gemmi

from bmrb_extract_evaluation.build_nmr_submission_suite import Input, assemble
from bmrb_extract_evaluation.corpus_shift_preservation import _is_control, _Lexer
from bmrb_extract_evaluation.packet_semantics import _tables

# NMR-STAR metadata and shift categories present in the bounded baseline profile.
# Other data categories require an explicit extraction contract, never deletion.
ARCHIVE_ROW_FIELDS = 10
POSITION_PRINT_TOLERANCE = 0.001
# Floating point representation slack is far below the printed coordinate precision.
POSITION_COMPARISON_LIMIT = POSITION_PRINT_TOLERANCE + 1e-9

SHIFT_VIEW_LOOPS = frozenset({
    "entry_author",
    "sg_project",
    "struct_keywords",
    "data_set",
    "datum",
    "release",
    "related_entries",
    "citation_author",
    "entity_assembly",
    "entity_db_link",
    "entity_comp_index",
    "entity_poly_seq",
    "entity_natural_src",
    "entity_experimental_src",
    "chem_comp_descriptor",
    "chem_comp_identifier",
    "chem_comp_atom",
    "chem_comp_bond",
    "sample_component",
    "sample_condition_variable",
    "vendor",
    "task",
    "nmr_spectrometer_view",
    "experiment",
    "chem_shift_ref",
    "chem_shift_experiment",
    "atom_chem_shift",
})
SHIFT_VIEW_FRAMES = frozenset({
    "entry_information",
    "citations",
    "assembly",
    "entity",
    "natural_source",
    "experimental_source",
    "chem_comp",
    "sample",
    "sample_conditions",
    "software",
    "NMR_spectrometer",
    "NMR_spectrometer_list",
    "experiment_list",
    "chem_shift_reference",
    "assigned_chemical_shifts",
})

SHIFT_VIEW_SCALARS = frozenset({
    "entry",
    "citation",
    "assembly",
    "entity",
    "entity_natural_src_list",
    "entity_experimental_src_list",
    "chem_comp",
    "sample",
    "sample_condition_list",
    "software",
    "nmr_spectrometer",
    "nmr_spectrometer_list",
    "experiment_list",
    "chem_shift_reference",
    "assigned_chem_shift_list",
})


@dataclass(frozen=True)
class SourceIdentity:
    name: str
    sha256: str
    size: int
    url: str | None


def identity(path: Path, url: str | None = None) -> SourceIdentity:
    """Describe bytes without machine-specific paths or collection timestamps."""
    payload = path.read_bytes()
    return SourceIdentity(path.name, hashlib.sha256(payload).hexdigest(), len(payload), url)


def frame_categories(text: str) -> tuple[str, ...]:
    """Inventory scalar saveframe categories without mistaking quoted text for tags."""
    tokens = _Lexer(text).tokenize()
    result = []
    for index, token in enumerate(tokens):
        if token.bare and token.value.casefold().endswith(".sf_category"):
            if index + 1 == len(tokens) or _is_control(tokens[index + 1]):
                msg = "Saveframe category has no scalar value"
                raise ValueError(msg)
            result.append(tokens[index + 1].value)
    return tuple(result)


def shift_view_profile(path: Path) -> dict[str, str | int | list[str]]:
    """Prove that identity-copying this profile cannot add redundant restraints."""
    tables = _tables([path])
    loops = {table.category for table in tables}
    frames = frame_categories(path.read_text(encoding="utf-8"))
    tokens = _Lexer(path.read_text(encoding="utf-8")).tokenize()
    if sum(token.bare and token.value.casefold().startswith("data_") for token in tokens) != 1:
        msg = "Identity shift-view profile requires exactly one STAR data block"
        raise ValueError(msg)
    tag_categories = {
        token.value.split(".")[0].lstrip("_").casefold()
        for token in tokens
        if token.bare and token.value.startswith("_")
    }
    unknown = (loops - SHIFT_VIEW_LOOPS) | (tag_categories - SHIFT_VIEW_LOOPS - SHIFT_VIEW_SCALARS)
    unknown_frames = set(frames) - SHIFT_VIEW_FRAMES
    if unknown or unknown_frames:
        msg = f"No identity shift-view contract for loops {sorted(unknown)} or frames {sorted(unknown_frames)}"
        raise ValueError(msg)
    count = sum(len(table.rows) for table in tables if table.category == "atom_chem_shift")
    if not count:
        msg = "No chemical-shift observations"
        raise ValueError(msg)
    return {
        "operation": "identity",
        "source_sha256": identity(path).sha256,
        "output_sha256": identity(path).sha256,
        "shift_observations": count,
        "removed_frames": 0,
        "loop_categories": sorted(loops),
        "frame_categories": sorted(set(frames)),
        "scope": "Bounded shift/metadata profile; not full dictionary or scientific qualification",
    }


def coordinate_categories(path: Path) -> dict[str, tuple[dict[str, str], ...]]:
    """Read CIF scalar categories as well as loops; retain distinct null tokens."""
    document = gemmi.cif.read_file(str(path))
    if len(document) != 1:
        msg = "Matched coordinates require exactly one CIF data block"
        raise ValueError(msg)
    block = document.sole_block()
    result = {}
    for category in ("entity_poly_seq", "struct_asym", "atom_site", "pdbx_poly_seq_scheme", "database_2"):
        table = block.find_mmcif_category(f"_{category}.")
        keys = [tag.split(".", 1)[1].casefold() for tag in table.tags]
        result[category] = tuple(
            dict(
                zip(keys, (value if value in {".", "?"} else gemmi.cif.as_string(value) for value in row), strict=True)
            )
            for row in table
        )
    return result


@dataclass(frozen=True)
class ArchiveAtomMapping:
    source: tuple[str, str, str]
    target: tuple[str, str, str]
    position: tuple[float, float, float]


def archive_atom_mappings(path: Path) -> tuple[ArchiveAtomMapping, ...]:
    """Read a complete single-model archival hydrogen naming table."""
    text = path.read_text(encoding="utf-8")
    header = "Entry H atom name         Submitted Coord H atom name"
    if text.count(header) != 1 or not text.rstrip().endswith("</PRE>"):
        msg = "Incomplete or ambiguous archival naming table"
        raise ValueError(msg)
    body = text.split(header, 1)[1].rsplit("</PRE>", 1)[0]
    result = []
    sources = set()
    targets = set()
    for line in body.splitlines():
        if not line.strip():
            continue
        fields = line.split()
        if len(fields) != ARCHIVE_ROW_FIELDS or fields[0] != str(len(result) + 1):
            msg = "Unsupported archive naming row or model boundary"
            raise ValueError(msg)
        source = (fields[5], fields[6], fields[4])
        target = (fields[2], fields[3], fields[1])
        xyz = (float(fields[7]), float(fields[8]), float(fields[9]))
        if not all(math.isfinite(value) for value in xyz) or source in sources or target in targets:
            msg = "Nonfinite or duplicate archive naming identity"
            raise ValueError(msg)
        sources.add(source)
        targets.add(target)
        result.append(ArchiveAtomMapping(source, target, xyz))
    if not result:
        msg = "Empty archive naming table"
        raise ValueError(msg)
    return tuple(result)


def verify_archive_map(mappings: tuple[ArchiveAtomMapping, ...], atoms: tuple[dict[str, str], ...]) -> dict:
    """Bind archived names to actual coordinates, not atom-name similarity.

    The table and CIF print positions to three decimals. At most 0.001 A per
    axis is allowed for the combined rounding uncertainty of two printed values.
    No fitting, nearest-neighbour selection or coordinate alteration is performed.
    """
    chains = {row["label_asym_id"] for row in atoms}
    models = {row["pdbx_pdb_model_num"] for row in atoms}
    if (
        len(chains) != 1
        or chains & {".", "?", ""}
        or len(models) != 1
        or any(not model.isdigit() or int(model) < 1 for model in models)
    ):
        return {"verified": False, "errors": ["Archive naming profile requires one chain and one model"]}
    indexed: dict[tuple[str, str, str], list[dict[str, str]]] = {}
    for atom in atoms:
        key = (atom["label_comp_id"], atom["label_seq_id"], atom["label_atom_id"])
        indexed.setdefault(key, []).append(atom)
    errors = []
    for item in mappings:
        if item.source[:2] != item.target[:2]:
            errors.append(f"Archive profile does not establish residue renumbering: {item.source}")
        targets = indexed.get(item.target, [])
        if len(targets) != 1:
            errors.append(f"Archive target has no unique coordinate atom: {item.target}")
            continue
        row = targets[0]
        xyz = (float(row["cartn_x"]), float(row["cartn_y"]), float(row["cartn_z"]))
        if not all(math.isfinite(value) for value in xyz) or any(
            abs(a - b) > POSITION_COMPARISON_LIMIT for a, b in zip(xyz, item.position, strict=True)
        ):
            errors.append(f"Archive coordinate differs from the candidate: {item.target}")
    return {
        "verified": not errors,
        "errors": errors,
        "rows": len(mappings),
        "chain": next(iter(chains)),
        "model": next(iter(models)),
        "per_axis_tolerance_angstrom": 0.001,
    }


@dataclass(frozen=True)
class MolecularIndex:
    sequence: dict[tuple[str, str], str]
    assemblies: dict[str, tuple[str, str | None]]
    chains: dict[str, str]
    atoms: set[tuple[str, str, str, str]]


def molecular_index(
    star: dict[str, tuple[dict[str, str], ...]], cif: dict[str, tuple[dict[str, str], ...]]
) -> tuple[MolecularIndex, list[str]]:
    errors = []
    for category, rows, keys in (
        ("entity_comp_index", star.get("entity_comp_index", ()), ("entity_id", "id")),
        ("entity_assembly", star.get("entity_assembly", ()), ("id",)),
        ("struct_asym", cif.get("struct_asym", ()), ("id",)),
        ("entity_poly_seq", cif.get("entity_poly_seq", ()), ("entity_id", "num")),
    ):
        identifiers = [tuple(row[key] for key in keys) for row in rows]
        if len(set(identifiers)) != len(identifiers):
            errors.append(f"Duplicate {category} identities prevent unambiguous correspondence")
    source_sequence = {(r["entity_id"], r["id"]): r["comp_id"] for r in star.get("entity_comp_index", ())}
    coordinate_sequence = {(r["entity_id"], r["num"]): r["mon_id"] for r in cif.get("entity_poly_seq", ())}
    if not source_sequence or not coordinate_sequence:
        errors.append("Explicit entity polymer sequence is absent")
    if source_sequence != coordinate_sequence:
        errors.append("Entity sequence identifiers or component identities differ")
    assemblies = {r["id"]: (r["entity_id"], r.get("asym_id")) for r in star.get("entity_assembly", ())}
    chains = {r["id"]: r["entity_id"] for r in cif.get("struct_asym", ())}
    atoms = {
        (r["label_asym_id"], r["label_seq_id"], r["label_comp_id"], r["label_atom_id"])
        for r in cif.get("atom_site", ())
    }
    return MolecularIndex(source_sequence, assemblies, chains, atoms), errors


def link_shifts(
    records: tuple[dict[str, str], ...],
    context: MolecularIndex,
    mapping_index: dict[tuple[str, str, str], tuple[str, str, str]],
) -> dict:
    """Resolve explicit links and independently evidenced aliases per observation."""
    errors, missing, aliases = [], [], []
    resolved = 0
    for row in records:
        entity, chain = context.assemblies.get(row["entity_assembly_id"], (None, None))
        if entity != row["entity_id"] or context.chains.get(chain) != entity:
            errors.append(f"Shift {row['id']}: entity/assembly/chain link is not established")
            continue
        index, component = row["comp_index_id"], row["comp_id"]
        if context.sequence.get((entity, index)) != component:
            errors.append(f"Shift {row['id']}: sequence component mismatch")
        key = (chain, index, component, row["atom_id"])
        archived_target = mapping_index.get((component, index, row["atom_id"]))
        if key not in context.atoms and archived_target is not None:
            target_key = (chain, archived_target[1], archived_target[0], archived_target[2])
            if target_key in context.atoms:
                aliases.append({
                    "shift_id": row["id"],
                    "source_atom": row["atom_id"],
                    "target_atom": archived_target[2],
                    "evidence": "coordinate-verified archival naming table",
                })
                resolved += 1
                continue
        if key not in context.atoms:
            missing.append({
                "shift_id": row["id"],
                "chain": chain,
                "seq_id": index,
                "comp_id": component,
                "atom_id": row["atom_id"],
            })
        else:
            resolved += 1
    return {
        "exact_atom_names_found": resolved - len(aliases),
        "mapped_atom_names_found": len(aliases),
        "resolved_aliases": aliases,
        "unresolved_atom_names": missing,
        "errors": errors,
    }


def star_categories(path: Path) -> dict[str, tuple[dict[str, str], ...]]:
    """Retain every loop of a category instead of overwriting earlier lists."""
    result: dict[str, tuple[dict[str, str], ...]] = {}
    for table in _tables([path]):
        result[table.category] = result.get(table.category, ()) + table.rows
    return result


def accession_links(
    shifts: Path,
    coordinates: Path,
    star: dict[str, tuple[dict[str, str], ...]],
    cif: dict[str, tuple[dict[str, str], ...]],
) -> dict:
    """Require reciprocal entry references as well as molecular similarity."""
    tokens = _Lexer(shifts.read_text(encoding="utf-8")).tokenize()
    identifiers = [
        tokens[index + 1].value
        for index, token in enumerate(tokens[:-1])
        if token.bare and token.value.casefold() == "_entry.id" and not _is_control(tokens[index + 1])
    ]
    source_id = identifiers[0] if len(identifiers) == 1 else None
    coordinate_id = gemmi.cif.read_file(str(coordinates)).sole_block().find_value("_entry.id")
    related_pdb = {
        r["database_accession_code"].upper()
        for r in star.get("related_entries", ())
        if r["database_name"].upper() == "PDB"
    }
    related_bmrb = {r["database_code"] for r in cif.get("database_2", ()) if r["database_id"].upper() == "BMRB"}
    errors = []
    if not source_id or source_id not in related_bmrb:
        errors.append("Coordinate BMRB cross-reference does not identify the source entry")
    if not coordinate_id or coordinate_id.upper() not in related_pdb:
        errors.append("Source PDB cross-reference does not identify the coordinate entry")
    return {"source_entry_id": source_id, "coordinate_entry_id": coordinate_id, "pass": not errors, "errors": errors}


def correspondence(shifts: Path, coordinates: Path, archive_map: Path | None = None) -> dict:
    """Compare explicit entity/sequence/atom links; never guess a chain or atom alias."""
    star = star_categories(shifts)
    cif = coordinate_categories(coordinates)
    context, errors = molecular_index(star, cif)
    links = accession_links(shifts, coordinates, star, cif)
    errors.extend(links["errors"])
    mappings = () if archive_map is None else archive_atom_mappings(archive_map)
    mapping_report = verify_archive_map(mappings, cif.get("atom_site", ())) if mappings else None
    if mapping_report and not mapping_report["verified"]:
        errors.extend(mapping_report["errors"])
    mapping_index = (
        {item.source: item.target for item in mappings} if mapping_report and mapping_report["verified"] else {}
    )
    records = star.get("atom_chem_shift", ())
    result = link_shifts(records, context, mapping_index)
    errors.extend(result.pop("errors"))
    if not records:
        errors.append("No chemical-shift observations")
    return {
        **result,
        "shift_observations": len(records),
        "sequence_components": len(context.sequence),
        "archive_naming_map": mapping_report,
        "accession_links": links,
        "errors": sorted(set(errors)),
        "qualified": False,
        "unchecked": [
            "author numbering and naming maps",
            "ambiguity and isotope semantics",
            "restraint correspondence and geometry",
            "full dictionary relationships",
        ],
    }


def collected_sources(collection: Path) -> tuple[dict[str, Path], dict[str, bytes], list[SourceIdentity]]:
    """Verify and freeze each declared source before creating any output."""
    manifest = json.loads((collection / "packet.json").read_text(encoding="utf-8"))
    sources: dict[str, Path] = {}
    provenance = []
    payloads: dict[str, bytes] = {}
    for row in manifest["files"]:
        name = row["name"]
        if Path(name).name != name or not name or name in {".", ".."}:
            msg = "Unsafe collected source name"
            raise ValueError(msg)
        path = (collection / name).resolve()
        if not path.is_relative_to(collection.resolve()):
            msg = "Collected source escapes its collection"
            raise ValueError(msg)
        item = identity(path, row.get("url"))
        if item.sha256 != row["sha256"] or item.size != row["size"]:
            msg = f"Collected source identity changed: {name}"
            raise ValueError(msg)
        role = row["purpose"]
        if role not in {"coordinates", "nmr_star", "restraints"} or role in sources:
            msg = "Expected exactly one coordinates, shift/metadata entry and native restraint source"
            raise ValueError(msg)
        expected_codes = {"coordinates": "co-cif", "nmr_star": "nm-uni-str", "restraints": "nm-res-bio"}
        if row.get("upload_code") != expected_codes[role]:
            msg = f"Unsupported declared source type for {role}"
            raise ValueError(msg)
        sources[role] = path
        payloads[role] = path.read_bytes()
        if hashlib.sha256(payloads[role]).hexdigest() != item.sha256:
            msg = f"Source changed while preparing the candidate: {name}"
            raise ValueError(msg)
        provenance.append(item)
    if set(sources) != {"coordinates", "nmr_star", "restraints"}:
        msg = "Incomplete matched candidate"
        raise ValueError(msg)
    return sources, payloads, provenance


def prepare(
    collection: Path,
    out: Path,
    packet_id: str = "baseline-2mtx-biosym",
    *,
    archive_map: Path | None = None,
    archive_map_url: str | None = None,
) -> Path:
    """Bind a collected candidate to verified source bytes and a shift-view proof."""
    if Path(packet_id).name != packet_id or packet_id in {"", ".", ".."}:
        msg = "Unsafe packet identifier"
        raise ValueError(msg)
    target = out / packet_id
    if target.exists():
        msg = "Candidate already exists; use a new output root to preserve the snapshot"
        raise ValueError(msg)
    archive_payload = None if archive_map is None else archive_map.read_bytes()
    archive_identity = None if archive_map is None else identity(archive_map, archive_map_url)
    sources, payloads, provenance = collected_sources(collection)
    view = shift_view_profile(sources["nmr_star"])
    report = correspondence(sources["nmr_star"], sources["coordinates"], archive_map)
    for role, path in sources.items():
        if path.read_bytes() != payloads[role]:
            msg = f"Source changed during correspondence analysis: {path.name}"
            raise ValueError(msg)
    if archive_map is not None and archive_map.read_bytes() != archive_payload:
        msg = "Archive naming reference changed during correspondence analysis"
        raise ValueError(msg)
    # Upload roles are deliberately changed only after inspecting the original bytes.
    inputs = [
        Input(
            role,
            code,
            sources[source].name,
            contents=payloads[source].decode("utf-8"),
            origin=f"collected:{sources[source].name}",
        )
        for role, code, source in (
            ("coordinates", "co-cif", "coordinates"),
            ("chemical_shifts", "nm-shi", "nmr_star"),
            ("restraints", "nm-res-bio", "restraints"),
        )
    ]
    assemble(
        out,
        packet_id,
        inputs,
        category="matched-source-candidate",
        formats=["BIOSYM", "NMR-STAR", "mmCIF"],
        claims=["Qualification remains incomplete until source/atom/restraint correspondence is established"],
        evidence="archival-source-candidate",
        generated_reference=False,
        source_metadata={"sources": [asdict(item) for item in provenance], "shift_view": view},
    )
    if archive_map is not None and archive_payload is not None and archive_identity is not None:
        reference = target / "references"
        reference.mkdir()
        (reference / archive_map.name).write_bytes(archive_payload)
        report["archive_naming_reference"] = asdict(archive_identity)
    (target / "correspondence.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    return target


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collection", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--archive-map", type=Path)
    parser.add_argument("--archive-map-url")
    args = parser.parse_args()
    print(prepare(args.collection, args.out, archive_map=args.archive_map, archive_map_url=args.archive_map_url))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
