"""Contract tests for explicit corpus evidence submissions."""

from __future__ import annotations

import hashlib

import pytest

from bmrb_extract_evaluation.corpus_submission import parse_files

# These tests create and inspect real input files via tmp_path.
pytestmark = pytest.mark.medium


def test_one_file_never_adds_support(tmp_path):
    source = tmp_path / "shifts.str"
    source.write_text("data_test\n", encoding="utf-8")
    submission = parse_files([f"chemical_shifts={source}"], "bmrbdep")
    record = submission.record()
    assert record["target_depsys"] == "bmrbdep"
    assert len(record["files"]) == 1
    assert record["files"][0]["file_type"] == "nm-shi"
    assert record["files"][0]["sha256"] == hashlib.sha256(source.read_bytes()).hexdigest()


def test_multiple_files_preserve_order_and_purpose(tmp_path):
    files = []
    for name in ("shifts.str", "model.cif", "peaks.tab"):
        path = tmp_path / name
        path.write_text(name, encoding="utf-8")
        files.append(path)
    submission = parse_files(
        [
            f"chemical_shifts={files[0]}",
            f"coordinates={files[1]}",
            f"peaks:nm-pea-pip={files[2]}",
        ],
        "onedep",
    )
    assert [(item["purpose"], item["file_type"]) for item in submission.record()["files"]] == [
        ("chemical_shifts", "nm-shi"),
        ("coordinates", "co-cif"),
        ("peaks", "nm-pea-pip"),
    ]


def test_no_implicit_coordinates(tmp_path):
    source = tmp_path / "peaks.tab"
    source.write_text("test", encoding="utf-8")
    shifts = tmp_path / "shifts.str"
    shifts.write_text("data_test", encoding="utf-8")
    with pytest.raises(ValueError, match="coordinates"):
        parse_files([f"chemical_shifts={shifts}", f"peaks={source}"], "onedep")


def test_missing_file_rejected(tmp_path):
    with pytest.raises(FileNotFoundError):
        parse_files([f"chemical_shifts={tmp_path / 'absent.str'}"], "bmrbdep")


def test_explicit_override(tmp_path):
    source = tmp_path / "structure.pdb"
    source.write_text("END\n", encoding="utf-8")
    submission = parse_files([f"coordinates:co-pdb={source}", f"chemical_shifts={source}", f"peaks={source}"], "onedep")
    assert submission.files[0].file_type == "co-pdb"


def test_peaks_require_explicit_shifts(tmp_path):
    model = tmp_path / "model.cif"
    peak = tmp_path / "peaks.tab"
    model.write_text("data_model", encoding="utf-8")
    peak.write_text("peak", encoding="utf-8")
    with pytest.raises(ValueError, match="chemical_shifts"):
        parse_files([f"coordinates={model}", f"peaks={peak}"], "onedep")


def test_nef_cannot_be_mislabeled_as_shift_file(tmp_path):
    nef = tmp_path / "example.nef"
    nef.write_text("data_example", encoding="utf-8")
    with pytest.raises(ValueError, match="NEF"):
        parse_files([f"chemical_shifts={nef}"], "bmrbdep")
    assert parse_files([f"nef={nef}"], "bmrbdep").files[0].file_type == "nm-uni-nef"


def test_bmrbdep_rejects_peak_files_even_with_shifts(tmp_path):
    shifts = tmp_path / "shifts.str"
    peak = tmp_path / "peaks.tab"
    shifts.write_text("data_test", encoding="utf-8")
    peak.write_text("test", encoding="utf-8")
    with pytest.raises(ValueError, match="does not process peak"):
        parse_files([f"chemical_shifts={shifts}", f"peaks={peak}"], "bmrbdep")


def test_topology_requires_specific_upload_code(tmp_path):
    topology = tmp_path / "topology.prmtop"
    topology.write_text("test", encoding="utf-8")
    with pytest.raises(ValueError, match="UPLOAD_CODE"):
        parse_files([f"topology={topology}"], "bmrbdep")


def test_pdb_coordinate_type_cannot_be_inferred_as_cif(tmp_path):
    pdb = tmp_path / "model.pdb"
    pdb.write_text("END", encoding="utf-8")
    with pytest.raises(ValueError, match="co-pdb"):
        parse_files([f"coordinates={pdb}"], "onedep")
    assert parse_files([f"coordinates:co-pdb={pdb}"], "onedep").files[0].file_type == "co-pdb"
