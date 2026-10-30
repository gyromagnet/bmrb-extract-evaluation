"""Matched-source controls reject invented identities, changed bytes and stale maps."""

from __future__ import annotations

import hashlib
import json
from typing import TYPE_CHECKING

import pytest

from bmrb_extract_evaluation.matched_bundle import (
    archive_atom_mappings,
    correspondence,
    frame_categories,
    main,
    prepare,
    shift_view_profile,
)

if TYPE_CHECKING:
    from pathlib import Path

STAR = """data_example
save_entry
_Entry.Sf_category entry_information
_Entry.ID 99
loop_
_Related_entries.Database_name
_Related_entries.Database_accession_code
PDB 1ABC
stop_
save_
save_assembly
_Assembly.Sf_category assembly
loop_
_Entity_assembly.ID
_Entity_assembly.Entity_ID
_Entity_assembly.Asym_ID
1 1 A
stop_
save_
save_entity
_Entity.Sf_category entity
loop_
_Entity_comp_index.Entity_ID
_Entity_comp_index.ID
_Entity_comp_index.Comp_ID
1 1 MET
stop_
save_
save_shifts
_Assigned_chem_shift_list.Sf_category assigned_chemical_shifts
loop_
_Atom_chem_shift.ID
_Atom_chem_shift.Entity_assembly_ID
_Atom_chem_shift.Entity_ID
_Atom_chem_shift.Comp_index_ID
_Atom_chem_shift.Comp_ID
_Atom_chem_shift.Atom_ID
_Atom_chem_shift.Val
1 1 1 1 MET H 8.420
stop_
save_
"""
CIF = """data_example
_entry.id 1ABC
_database_2.database_id BMRB
_database_2.database_code 99
_struct_asym.id A
_struct_asym.entity_id 1
loop_
_entity_poly_seq.entity_id
_entity_poly_seq.num
_entity_poly_seq.mon_id
1 1 MET
loop_
_atom_site.label_asym_id
_atom_site.label_seq_id
_atom_site.label_comp_id
_atom_site.label_atom_id
_atom_site.pdbx_PDB_model_num
_atom_site.Cartn_x
_atom_site.Cartn_y
_atom_site.Cartn_z
A 1 MET H1 1 0.000 0.000 0.000
"""
ARCHIVE = """<PRE>
Entry H atom name         Submitted Coord H atom name
1 H1 MET 1 H MET 1 0.000 0.000 0.000
</PRE>
"""
pytestmark = pytest.mark.medium


@pytest.fixture
def collection(tmp_path: Path) -> Path:
    root = tmp_path / "collection with spaces"
    root.mkdir()
    rows = []
    for name, body, role, code in (
        ("model.cif", CIF, "coordinates", "co-cif"),
        ("shifts.str", STAR, "nmr_star", "nm-uni-str"),
        ("native.mr", "!BIOSYM restraint 1\n", "restraints", "nm-res-bio"),
    ):
        payload = body.encode()
        (root / name).write_bytes(payload)
        rows.append({
            "name": name,
            "purpose": role,
            "upload_code": code,
            "sha256": hashlib.sha256(payload).hexdigest(),
            "size": len(payload),
            "url": None,
        })
    (root / "packet.json").write_text(json.dumps({"files": rows}))
    return root


def test_identity_view_preserves_bytes_and_snapshot_cannot_be_replaced(collection: Path, tmp_path: Path):
    mapping = tmp_path / "archive.html"
    mapping.write_text(ARCHIVE)
    out = tmp_path / "out"
    target = prepare(collection, out, archive_map=mapping, archive_map_url="https://example.org/?a=1&b=2")
    manifest = json.loads((target / "packet.json").read_text())
    entry = next(row for row in manifest["files"] if row["purpose"] == "chemical_shifts")
    assert (target / entry["path"]).read_bytes() == (collection / "shifts.str").read_bytes()
    assert manifest["source_metadata"]["shift_view"]["operation"] == "identity"
    report = json.loads((target / "correspondence.json").read_text())
    assert report["mapped_atom_names_found"] == 1
    assert report["archive_naming_reference"]["url"] == "https://example.org/?a=1&b=2"
    assert not report["qualified"]
    before = (target / "packet.json").read_bytes()
    with pytest.raises(ValueError, match="already exists"):
        prepare(collection, out)
    assert (target / "packet.json").read_bytes() == before


@pytest.mark.parametrize(
    "extra",
    [
        "save_restraints\n_Gen_dist_constraint_list.Sf_category general_distance_constraints\nsave_\n",
        "save_restraints\nloop_\n_Gen_dist_constraint.ID\n1\nstop_\nsave_\n",
        "save_shifts\n_Spectral_peak_list.Text_data 'embedded peak content'\nsave_\n",
    ],
)
def test_shift_view_refuses_other_experimental_content(collection: Path, extra: str):
    path = collection / "shifts.str"
    path.write_text(STAR + extra)
    with pytest.raises(ValueError, match="No identity shift-view contract"):
        shift_view_profile(path)


def test_quoted_control_like_text_is_not_an_experimental_category(collection: Path):
    path = collection / "shifts.str"
    path.write_text(
        STAR.replace(
            "_Assembly.Sf_category assembly",
            "_Assembly.Sf_category assembly\n_Assembly.Details '_Gen_dist_constraint.ID'",
        )
    )
    assert shift_view_profile(path)["shift_observations"] == 1
    assert frame_categories("'_Fake.Sf_category' value") == ()


@pytest.mark.parametrize("suffix", ["", "\nloop_"])
def test_missing_category_value_is_not_silently_ignored(suffix: str):
    with pytest.raises(ValueError, match="no scalar value"):
        frame_categories("_Assigned_chem_shift_list.Sf_category" + suffix)


def test_empty_shift_loop_cannot_establish_view(collection: Path):
    path = collection / "shifts.str"
    path.write_text(STAR.replace("1 1 1 1 MET H 8.420\n", ""))
    with pytest.raises(ValueError, match="No chemical-shift observations"):
        shift_view_profile(path)


def test_scalar_cif_chain_and_archive_alias_are_verified(collection: Path, tmp_path: Path):
    mapping = tmp_path / "archive.html"
    mapping.write_text(ARCHIVE)
    unmapped = correspondence(collection / "shifts.str", collection / "model.cif")
    assert len(unmapped["unresolved_atom_names"]) == 1
    mapped = correspondence(collection / "shifts.str", collection / "model.cif", mapping)
    assert mapped["archive_naming_map"]["verified"]
    assert mapped["mapped_atom_names_found"] == 1
    assert not mapped["errors"]
    assert not mapped["qualified"]
    (collection / "model.cif").write_text(CIF.replace("H1 1 0.000", "H1 1 2.000"))
    stale = correspondence(collection / "shifts.str", collection / "model.cif", mapping)
    assert stale["errors"]
    assert stale["mapped_atom_names_found"] == 0
    assert stale["unresolved_atom_names"]


@pytest.mark.parametrize(
    "bad",
    [
        ARCHIVE.replace("</PRE>", ""),
        ARCHIVE.replace("0.000", "NaN", 1),
        ARCHIVE.replace("1 H1", "2 H1"),
        ARCHIVE.replace("</PRE>", "2 H1 MET 1 H MET 1 0 0 0\n</PRE>"),
        "<PRE>\nEntry H atom name         Submitted Coord H atom name\n</PRE>",
    ],
)
def test_incomplete_or_ambiguous_archival_map_fails(bad: str, tmp_path: Path):
    path = tmp_path / "bad.html"
    path.write_text(bad)
    with pytest.raises(ValueError, match=r"Incomplete|Nonfinite|Unsupported|Empty"):
        archive_atom_mappings(path)


@pytest.mark.parametrize("model", [CIF + "data_other\n", CIF + "A 1 MET H1 2 0 0 0\n", CIF.replace("H1 1", "H1 .")])
def test_multiblock_and_multimodel_cases_cannot_reuse_single_model_map(model: str, collection: Path, tmp_path: Path):
    path = collection / "model.cif"
    path.write_text(model)
    mapping = tmp_path / "map.html"
    mapping.write_text(ARCHIVE)
    if "data_other" in model:
        with pytest.raises(ValueError, match="one CIF data block"):
            correspondence(collection / "shifts.str", path, mapping)
    else:
        assert correspondence(collection / "shifts.str", path, mapping)["errors"]


@pytest.mark.parametrize(
    ("mutation", "message"),
    [
        ("checksum", "identity changed"),
        ("path", "Unsafe"),
        ("code", "Unsupported"),
        ("missing", "Incomplete"),
        ("duplicate", "exactly one"),
    ],
)
def test_preparation_rejects_untrusted_collection(mutation: str, message: str, collection: Path, tmp_path: Path):
    p = collection / "packet.json"
    manifest = json.loads(p.read_text())
    if mutation == "checksum":
        (collection / "shifts.str").write_text(STAR + "# changed\n")
    elif mutation == "path":
        manifest["files"][0]["name"] = "../outside.cif"
    elif mutation == "code":
        manifest["files"][2]["upload_code"] = "nm-res-syb"
    elif mutation == "missing":
        manifest["files"].pop()
    else:
        manifest["files"].append(manifest["files"][0])
    p.write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match=message):
        prepare(collection, tmp_path / "out")


def test_missing_entity_link_and_sequence_changes_are_failures(collection: Path):
    shifts = collection / "shifts.str"
    shifts.write_text(STAR.replace("1 1 A", "1 2 A"))
    assert correspondence(shifts, collection / "model.cif")["errors"]
    shifts.write_text(STAR)
    (collection / "model.cif").write_text(CIF.replace("1 1 MET", "1 1 ALA"))
    assert correspondence(shifts, collection / "model.cif")["errors"]


def test_cli_preserves_reference_url(collection: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    mapping = tmp_path / "map.html"
    mapping.write_text(ARCHIVE)
    monkeypatch.setattr(
        "sys.argv",
        [
            "matched-bundle",
            "--collection",
            str(collection),
            "--out",
            str(tmp_path / "out"),
            "--archive-map",
            str(mapping),
            "--archive-map-url",
            "https://example.org/?a=1&b=2",
        ],
    )
    assert main() == 0


def test_multiple_loops_are_retained_and_multiple_entries_are_refused(collection: Path):
    path = collection / "shifts.str"
    extra = (
        STAR[STAR.index("save_shifts") :]
        .replace("save_shifts", "save_second")
        .replace("1 1 1 1 MET H 8.420", "2 1 1 1 MET H1 8.420")
    )
    path.write_text(STAR + extra)
    report = correspondence(path, collection / "model.cif")
    assert report["shift_observations"] == 2
    assert report["exact_atom_names_found"] == 1
    path.write_text(STAR + STAR)
    with pytest.raises(ValueError, match="one STAR data block"):
        shift_view_profile(path)


@pytest.mark.parametrize("change", ["source", "coordinates"])
def test_matching_sequence_without_reciprocal_accessions_is_not_enough(collection: Path, change: str):
    path = collection / ("shifts.str" if change == "source" else "model.cif")
    path.write_text(path.read_text().replace("1ABC", "2XYZ"))
    result = correspondence(collection / "shifts.str", collection / "model.cif")
    assert not result["accession_links"]["pass"]
    assert result["errors"]


@pytest.mark.parametrize("packet_id", ["../escape", "/absolute", "", ".", ".."])
def test_packet_identifier_cannot_escape_output(collection: Path, tmp_path: Path, packet_id: str):
    with pytest.raises(ValueError, match="Unsafe packet"):
        prepare(collection, tmp_path / "out", packet_id)


def test_offline_baseline_bytes_and_archive_native_block(tmp_path: Path):
    from pathlib import Path

    root = Path(__file__).resolve().parents[1] / "test_files" / "matched" / "2mtx"
    archive = root / "references" / "2mtx-original-display.html"
    text = archive.read_text()
    native = text[text.index("!BIOSYM restraint 1") : text.index("  Entry H atom name")]
    assert [line.rstrip() for line in native.strip().splitlines()] == [
        line.rstrip() for line in (root / "2MTX_biosym.mr").read_text().strip().splitlines()
    ]
    target = prepare(root, tmp_path / "offline", archive_map=archive)
    report = json.loads((target / "correspondence.json").read_text())
    assert report["shift_observations"] == 134
    assert report["exact_atom_names_found"] == 133
    assert report["mapped_atom_names_found"] == 1
    assert report["accession_links"]["pass"]
    assert not report["errors"]
    assert not report["qualified"]
