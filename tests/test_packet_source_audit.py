"""Independent audit regressions: invalid sources and cross-file contradictions."""

from __future__ import annotations

import hashlib
import json
from typing import TYPE_CHECKING

import pytest

from bmrb_extract_evaluation.packet_source_audit import _native_checks, audit_packet

if TYPE_CHECKING:
    from pathlib import Path

pytestmark = pytest.mark.medium


def test_restraint_geometry_cannot_be_certified_by_matching_atom_names(tmp_path: Path):
    model = """data_test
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
_atom_site.Cartn_x
_atom_site.Cartn_y
_atom_site.Cartn_z
_atom_site.auth_seq_id
_atom_site.auth_asym_id
_atom_site.pdbx_PDB_model_num
ATOM 1 H HA . ALA A 1 1 0 0 0 1 A 1
ATOM 2 H H . GLY A 1 2 10 0 0 2 A 1
"""
    files = []
    for name, body, role, code in (
        ("model.cif", model, "coordinates", "co-cif"),
        ("upper.upl", "1 ALA HA 2 GLY H 5.0\n", "restraints", "nm-res-cya"),
    ):
        (tmp_path / name).write_text(body)
        files.append({
            "path": name,
            "purpose": role,
            "upload_code": code,
            "sha256": hashlib.sha256(body.encode()).hexdigest(),
        })
    (tmp_path / "packet.json").write_text(json.dumps({"files": files}))
    report = audit_packet(tmp_path)
    assert not report.qualified
    assert any("10.000 A exceeds upper bound 5.000 A" in error for error in report.consistency_errors)
    assert report.unverified


def test_integrity_stops_untrusted_source_reads(tmp_path: Path):
    (tmp_path / "packet.json").write_text(json.dumps({"files": [{"path": "../outside.str"}]}))
    report = audit_packet(tmp_path)
    assert report.integrity_errors
    assert not report.sources
    assert not report.qualified


def test_xeasy_dimension_header_is_required_even_with_complete_columns(tmp_path: Path):
    path = tmp_path / "noesy.peaks"
    path.write_text("1 8.12 120.4 4.21 1 U 8000 0 e 0 0 0 0\n")
    _, errors, references = _native_checks(path, "synthetic/positive/peaks/xeasy/noesy.peaks", "nm-pea-xea")
    assert any("header" in error for error in errors)
    assert references == ["https://www.cyana.org/wiki/XEASY_peak_list_file"]


def test_pipp_is_not_a_nmrpipe_selector_alias(tmp_path: Path):
    checked, errors, _ = _native_checks(tmp_path / "peaks.pck", "synthetic/positive/peaks/pipp/peaks.pck", "nm-pea-pip")
    assert not checked
    assert errors


def test_documented_table_rejects_missing_weights_and_nonfinite_numbers(tmp_path: Path):
    path = tmp_path / "rdc.tbl"
    valid = (
        "VARS RESID_I RESNAME_I ATOMNAME_I RESID_J RESNAME_J ATOMNAME_J D DD W\n"
        "FORMAT %d %s %s %d %s %s %f %f %f\n"
        "12 ALA N 12 ALA H -18.2 0.5 1.0\n"
    )
    path.write_text(valid)
    assert not _native_checks(path, "restraints/pales/rdc.tbl", "nm-res-dyn")[1]
    path.write_text(valid.replace("0.5 1.0", "0.5"))
    assert _native_checks(path, "restraints/pales/rdc.tbl", "nm-res-dyn")[1]
    path.write_text(valid.replace("-18.2", "NaN"))
    assert _native_checks(path, "restraints/pales/rdc.tbl", "nm-res-dyn")[1]


def test_model_declares_polymer_sequence_used_for_atom_correspondence(tmp_path: Path):
    from bmrb_extract_evaluation.build_nmr_submission_suite import make_reference_model
    from bmrb_extract_evaluation.packet_semantics import _tables

    model, _ = make_reference_model({"A": {1: "ALA", 2: "GLY"}})
    path = tmp_path / "model.cif"
    path.write_text(model)
    tables = {table.category: table.rows for table in _tables([path])}
    assert tables["entity_poly"][0]["pdbx_seq_one_letter_code"] == "AG"
    assert [row["mon_id"] for row in tables["entity_poly_seq"]] == ["ALA", "GLY"]
    assert tables["struct_asym"][0]["entity_id"] == "1"


@pytest.mark.parametrize("extra_direct", [False, True])
def test_unsupported_wildcard_is_unknown_without_hiding_other_failures(tmp_path: Path, *, extra_direct: bool):
    from bmrb_extract_evaluation.build_nmr_submission_suite import make_reference_model

    model, _ = make_reference_model({"A": {1: "ALA", 2: "GLY"}})
    entries = [
        ("model.cif", model, "coordinates", "co-cif"),
        (
            "wildcard.tbl",
            "assign (segid A and resid 1 and name HB#) (segid A and resid 2 and name HA2) 3 1 1\n",
            "restraints",
            "nm-res-xpl",
        ),
    ]
    if extra_direct:
        entries.append(("direct.upl", "1 ALA HA 2 GLY HA2 0.001\n", "restraints", "nm-res-cya"))
    files = []
    for name, body, purpose, code in entries:
        (tmp_path / name).write_text(body)
        files.append({
            "path": name,
            "purpose": purpose,
            "upload_code": code,
            "sha256": hashlib.sha256(body.encode()).hexdigest(),
        })
    (tmp_path / "packet.json").write_text(json.dumps({"files": files}))
    report = audit_packet(tmp_path)
    wildcard = next(source for source in report.sources if source.path == "wildcard.tbl")
    assert not wildcard.errors
    assert any("Unsupported CNS selection" in reason for reason in wildcard.unverified)
    assert any("Unsupported CNS selection" in reason for reason in report.unverified)
    assert bool(report.consistency_errors) == extra_direct
    assert not report.qualified


def test_unbalanced_cns_syntax_remains_an_error(tmp_path: Path):
    source = tmp_path / "broken.tbl"
    source.write_text("assign (segid A and resid 1 and name HA\n")
    (tmp_path / "packet.json").write_text(
        json.dumps({
            "files": [
                {
                    "path": source.name,
                    "purpose": "restraints",
                    "upload_code": "nm-res-cns",
                    "sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
                }
            ]
        })
    )
    report = audit_packet(tmp_path)
    assert "Unbalanced CNS selection" in report.sources[0].errors[0]


@pytest.mark.parametrize(
    "source", ["<peakList><peak>", "<peakList><peak></peakList>", '<!DOCTYPE p [<!ENTITY x "value">]><p>&x;</p>']
)
def test_xml_negative_is_rejected_independently_of_native_classification(tmp_path: Path, source: str):
    path = tmp_path / "unknown.xml"
    path.write_text(source)
    checked, errors, _ = _native_checks(path, "unknown.xml", "nm-pea-any")
    assert checked == ["XML well-formedness"]
    assert errors[0].startswith("Malformed XML:")


def test_well_formed_unknown_xml_does_not_claim_producer_conformance(tmp_path: Path):
    path = tmp_path / "unknown.xml"
    path.write_text("<notAnNmrSpectrum />")
    checked, errors, _ = _native_checks(path, "unknown.xml", "nm-pea-any")
    assert not errors
    assert checked == ["XML well-formedness (not schema or producer conformance)"]
