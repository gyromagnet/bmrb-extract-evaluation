"""Offline assertions; requires gemmi for STAR parser test cases."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

import pytest

from bmrb_extract_evaluation import fixture_repair as repair
from bmrb_extract_evaluation import fixture_trials as trial
from bmrb_extract_evaluation import packet_semantics as validator

pytestmark = pytest.mark.medium


MALFORMED = """# XEASY/CYANA peak list: peak positions, color/type fields and intensity
1 8.120 120.400 4.210 1 U 8.000e+03 0 e 0 0
2 7.980 118.200 3.850 9 U 4.000e+03 0 e 0 0
3 7.700 115.100 2.000 8 U 2.000e+03 0 e 0 0
"""
SOURCE_SHIFTS = """data_SOURCE
save_shifts
loop_
_Atom_chem_shift.Entity_assembly_ID
_Atom_chem_shift.Seq_ID
_Atom_chem_shift.Comp_ID
_Atom_chem_shift.Atom_ID
_Atom_chem_shift.Val
1 12 ALA H 8.120
1 12 ALA N 120.400
stop_
save_
"""
CYANA = """# CYANA upper-distance restraints
12 ALA HA 24 GLY HN 5.00
12 ALA HB2 30 LEU HN 4.50
"""
OUTPUT = """data_CONVERTED
save_shifts
loop_
_Atom_chem_shift.Entity_assembly_ID
_Atom_chem_shift.Seq_ID
_Atom_chem_shift.Comp_ID
_Atom_chem_shift.Atom_ID
_Atom_chem_shift.Val
1 12 ALA H 8.120
1 12 ALA N 120.400
stop_
save_
save_peaks
loop_
_Peak.ID
_Peak.Volume_val
1 8000
2 4000
3 2000
stop_
loop_
_Peak_char.Peak_ID
_Peak_char.Spectral_dim_ID
_Peak_char.Chem_shift_val
1 1 8.120
1 2 120.400
1 3 4.210
2 1 7.980
2 2 118.200
2 3 3.850
3 1 7.700
3 2 115.100
3 3 2.000
stop_
save_
save_restraints
loop_
_Gen_dist_constraint.ID
_Gen_dist_constraint.Auth_asym_ID_1
_Gen_dist_constraint.Auth_seq_ID_1
_Gen_dist_constraint.Atom_ID_1
_Gen_dist_constraint.Auth_asym_ID_2
_Gen_dist_constraint.Auth_seq_ID_2
_Gen_dist_constraint.Atom_ID_2
_Gen_dist_constraint.Distance_upper_bound_val
1 A 12 HA A 24 H 5.00
2 A 12 HB2 A 30 H 4.50
stop_
save_
"""


def packet(root: Path, peak_text: str = MALFORMED + "") -> tuple[Path, Path]:
    p = root / "case"
    folder = p / "files"
    folder.mkdir(parents=True)
    content = {"00_reference_shifts.str": SOURCE_SHIFTS, "01_upper.upl": CYANA, "02_noesy.peaks": peak_text}
    files = []
    for name, body in content.items():
        (folder / name).write_text(body)
        files.append({
            "purpose": "chemical_shifts" if "shifts" in name else "restraints" if name.endswith("upl") else "peaks",
            "path": f"files/{name}",
            "upload_code": "nm-shi" if "shifts" in name else "nm-res-cya" if name.endswith("upl") else "nm-pea-xea",
            "sha256": hashlib.sha256(body.encode()).hexdigest(),
        })
    (p / "packet.json").write_text(json.dumps({"packet_id": "case", "files": files}))
    out = root / "converted.str"
    out.write_text(OUTPUT)
    return p, out


def test_fixture_repair_preserves_original_and_is_idempotent(tmp_path: Path):
    source = tmp_path / repair.SOURCE
    source.parent.mkdir(parents=True)
    source.write_text(MALFORMED)
    assert repair.repair_fixture(tmp_path)["changed"]
    assert (tmp_path / repair.NEGATIVE).read_text() == MALFORMED
    fixed = source.read_bytes()
    assert b"# Number of dimensions 3" in fixed
    assert repair.repair_fixture(tmp_path)["changed"] is False
    assert source.read_bytes() == fixed


def test_fixture_repair_rejects_unrecognized_inputs(tmp_path: Path):
    source = tmp_path / repair.SOURCE
    source.parent.mkdir(parents=True)
    source.write_text(MALFORMED.replace("8.000e+03", "5.000e+03"))
    with pytest.raises(ValueError, match="Unexpected row"):
        repair.repair_fixture(tmp_path)


@pytest.mark.skipif(validator.gemmi is None, reason="requires gemmi")
def test_full_source_to_converted_record_matching(tmp_path: Path):
    fixed = "# Number of dimensions 3\n" + (
        "\n".join((line + " 0 0") if line and not line.startswith("#") else line for line in MALFORMED.splitlines())
        + "\n"
    )
    p, out = packet(tmp_path, fixed)
    report = validator.verify(p, [out])
    assert report["pass"], report
    assert report["shifts"]["source_records"] == 2
    assert report["peaks"]["source_records"] == 3
    assert report["restraints"]["source_constraints"] == 2


@pytest.mark.skipif(validator.gemmi is None, reason="requires gemmi")
def test_rejects_warnings_and_lost_intensities(tmp_path: Path):
    fixed = "# Number of dimensions 3\n" + (
        "\n".join((line + " 0 0") if line and not line.startswith("#") else line for line in MALFORMED.splitlines())
        + "\n"
    )
    p, out = packet(tmp_path, fixed)
    out.write_text(OUTPUT.replace("1 8000", "1 ."))
    report = validator.verify(p, [out])
    assert not report["pass"]
    assert any("volume" in m for m in report["peaks"]["errors"])


@pytest.mark.skipif(validator.gemmi is None, reason="requires gemmi")
def test_rejects_unresolved_restraint_atoms(tmp_path: Path):
    fixed = "# Number of dimensions 3\n" + (
        "\n".join((line + " 0 0") if line and not line.startswith("#") else line for line in MALFORMED.splitlines())
        + "\n"
    )
    p, out = packet(tmp_path, fixed)
    out.write_text(OUTPUT.replace("A 12 HA A 24 H 5.00", "A 12 ? A 24 ? 5.00"))
    report = validator.verify(p, [out])
    assert not report["pass"]
    assert any("Restraint 1" in m for m in report["restraints"]["errors"])


@pytest.mark.skipif(validator.gemmi is None, reason="requires gemmi")
def test_rejects_bad_xeasy_shape_even_with_good_output(tmp_path: Path):
    p, out = packet(tmp_path)
    report = validator.verify(p, [out])
    assert not report["pass"]
    assert any("13 columns" in m for m in report["peaks"]["errors"])


def test_evidence_requires_explicit_ok_and_zero_errors(tmp_path: Path):
    evidence = tmp_path / "evidence"
    evidence_file = evidence / "attempts" / "a" / "status.jsonl"
    evidence_file.parent.mkdir(parents=True)
    records = [
        {"instance": "bmrb_local", "stage": "conversion.nmr", "state": "completed", "detail": "Output generated"},
        {
            "instance": "bmrb_local",
            "stage": "validation",
            "state": "warning",
            "detail": "warning; errors=3, warnings=0",
        },
    ]
    (evidence / "runs.jsonl").write_text(json.dumps({"attempt_id": "a"}) + "\n")
    evidence_file.write_text("\n".join(map(json.dumps, records)))
    assert validator.verify_evidence(evidence)["errors"]
    records[-1] = {
        "instance": "bmrb_local",
        "stage": "validation",
        "state": "completed",
        "detail": "ok; errors=0, warnings=0",
    }
    evidence_file.write_text("\n".join(map(json.dumps, records)))
    assert validator.verify_evidence(evidence)["errors"] == []


@pytest.mark.skipif(validator.gemmi is None, reason="requires gemmi")
def test_unchecked_formats_are_not_certified(tmp_path: Path):
    fixed = "# Number of dimensions 3\n" + (
        "\n".join((line + " 0 0") if line and not line.startswith("#") else line for line in MALFORMED.splitlines())
        + "\n"
    )
    p, out = packet(tmp_path, fixed)
    content = json.loads((p / "packet.json").read_text())
    other = p / "files" / "03_other.list"
    other.write_text("unverified Sparky list")
    content["files"].append({
        "purpose": "peaks",
        "path": "files/03_other.list",
        "sha256": hashlib.sha256(other.read_bytes()).hexdigest(),
    })
    (p / "packet.json").write_text(json.dumps(content))
    report = validator.verify(p, [out])
    assert not report["pass"]
    assert "peaks" in report["unverified_data_categories"]


@pytest.mark.skipif(validator.gemmi is None, reason="requires gemmi")
def test_coordinate_atom_inventory(tmp_path: Path):
    fixed = "# Number of dimensions 3\n" + (
        "\n".join((line + " 0 0") if line and not line.startswith("#") else line for line in MALFORMED.splitlines())
        + "\n"
    )
    p, out = packet(tmp_path, fixed)
    model = """data_test
loop_
_atom_site.auth_asym_id
_atom_site.auth_seq_id
_atom_site.auth_comp_id
_atom_site.auth_atom_id
A 12 ALA HA
A 12 ALA H
A 24 GLY H
"""
    model_in = p / "files" / "03_model.cif"
    model_in.write_text(model)
    manifest = json.loads((p / "packet.json").read_text())
    manifest["files"].append({
        "purpose": "coordinates",
        "path": "files/03_model.cif",
        "sha256": hashlib.sha256(model.encode()).hexdigest(),
    })
    (p / "packet.json").write_text(json.dumps(manifest))
    model_out = tmp_path / "converted.cif"
    model_out.write_text(model)
    assert not validator.verify(p, [out])["pass"]  # Coordinate inventory preservation unverified.
    assert validator.verify(p, [out], coordinates=[model_out])["pass"]
    model_out.write_text(model.replace("A 12 ALA HA", "A 12 ALA CB"))
    report = validator.verify(p, [out], coordinates=[model_out])
    assert not report["pass"]
    assert report["coordinates"]["errors"]


@pytest.mark.skipif(validator.gemmi is None, reason="requires gemmi")
def test_cns_ambiguity_requires_both_atom_alternatives(tmp_path: Path):
    text = (
        "assign (segid A and resid 12 and name HA) (segid A and resid 24 and name HN) 3.0 1.2 2.0\n"
        "assign ((segid A and resid 12 and name HB1) or (segid A and resid 12 and name HB2)) "
        "(segid B and resid 3 and name HN) 3.5 1.7 1.5\n"
    )
    rows = validator._cns_restraints(text)
    assert len(rows) == 2
    assert rows[1]["left"] == [("A", 12, "HB1"), ("A", 12, "HB2")]
    assert rows[1]["right"] == [("B", 3, "H")]
    assert rows[1]["upper"] == 5


def test_sf_framecode_trial_isolated_and_idempotent(tmp_path: Path):
    source = tmp_path / "source.str"
    target = tmp_path / "trial.str"
    source.write_text("save_assigned_chemical_shifts\n_Assigned_chem_shift_list.ID 1\nsave_\n")
    assert trial.make_trial(source, target)
    assert source.read_text() == "save_assigned_chemical_shifts\n_Assigned_chem_shift_list.ID 1\nsave_\n"
    assert "_Assigned_chem_shift_list.Sf_framecode assigned_chemical_shifts" in target.read_text()
    again = tmp_path / "again.str"
    assert not trial.make_trial(target, again)
    assert again.read_bytes() == target.read_bytes()


def test_checkout_xeasy_positive_and_negative_fixture_shapes():
    root = Path(__file__).resolve().parents[1]
    source = root / repair.SOURCE
    if not source.is_file():
        pytest.skip("Only applies when installed in bmrb-extract-evaluation checkout")
    negative = root / repair.NEGATIVE
    assert negative.is_file(), "Original XEASY regression fixture missing"
    _, positive_width = repair.lines_and_format(source.read_text())
    _, negative_width = repair.lines_and_format(negative.read_text())
    assert positive_width == 13
    assert negative_width == 11


def test_rebuilt_xeasy_packets_use_corrected_fixture():
    """Validate an explicitly selected, freshly built immutable packet suite.

    Historical official-packets archives are intentionally not rewritten.
    Supply BMRB_EVAL_PACKETS_DIR to check a newly built suite.
    """
    root = Path(__file__).resolve().parents[1]
    configured = os.environ.get("BMRB_EVAL_PACKETS_DIR")
    if not configured:
        pytest.skip("Set BMRB_EVAL_PACKETS_DIR to a newly built packet suite")
    packet_root = Path(configured).expanduser()
    if not packet_root.is_absolute():
        packet_root = root / packet_root
    assert packet_root.is_dir(), f"Packet suite does not exist: {packet_root}"
    source = root / repair.SOURCE
    assert source.is_file(), f"Missing XEASY source fixture: {source}"
    expected = source.read_bytes()
    inspected = 0
    for manifest_path in packet_root.glob("*/packet.json"):
        packet = manifest_path.parent
        data = json.loads(manifest_path.read_text())
        for row in data["files"]:
            if row.get("purpose") != "peaks" or not row.get("path"):
                continue
            if not row["path"].endswith("noesy.peaks"):
                continue
            inspected += 1
            built = packet / row["path"]
            assert built.read_bytes() == expected, f"Stale generated XEASY packet: {packet}"
            assert hashlib.sha256(built.read_bytes()).hexdigest() == row["sha256"]
    assert inspected > 0, f"No XEASY packet manifests found in {packet_root}"


PEAK_ROW_FORMAT = """data_CONVERTED
save_peaks
loop_
_Peak_row_format.ID
_Peak_row_format.Position_1
_Peak_row_format.Position_2
_Peak_row_format.Position_3
_Peak_row_format.Volume
1 8.120 120.400 4.210 8000
2 7.980 118.200 3.850 4000
3 7.700 115.100 2.000 2000
stop_
save_
"""


@pytest.mark.skipif(validator.gemmi is None, reason="requires gemmi")
def test_peak_row_format_upstream_schema_passes(tmp_path: Path):
    fixed = "# Number of dimensions 3\n" + (
        "\n".join((line + " 0 0") if line and not line.startswith("#") else line for line in MALFORMED.splitlines())
        + "\n"
    )
    p, out = packet(tmp_path, fixed)
    out.write_text(PEAK_ROW_FORMAT)
    rows = validator._tables([out])
    result = validator.compare_peaks(p, json.loads((p / "packet.json").read_text()), rows)
    assert result["errors"] == [], result
    assert result["representation"] == "peak_row_format"
    assert result["converted_peak_row_format_records"] == 3


@pytest.mark.skipif(validator.gemmi is None, reason="requires gemmi")
def test_peak_row_format_rejects_value_loss_and_row_loss(tmp_path: Path):
    fixed = "# Number of dimensions 3\n" + (
        "\n".join((line + " 0 0") if line and not line.startswith("#") else line for line in MALFORMED.splitlines())
        + "\n"
    )
    p, out = packet(tmp_path, fixed)
    manifest = json.loads((p / "packet.json").read_text())
    for bad_output in (
        PEAK_ROW_FORMAT.replace("1 8.120 120.400 4.210 8000", "1 8.120 120.400 4.210 7999"),
        PEAK_ROW_FORMAT.replace("2 7.980 118.200 3.850 4000\n", ""),
        PEAK_ROW_FORMAT.replace("3 7.700 115.100 2.000 2000", "3 7.700 115.100 9.000 2000"),
    ):
        out.write_text(bad_output)
        result = validator.compare_peaks(p, manifest, validator._tables([out]))
        assert result["errors"], result


@pytest.mark.skipif(validator.gemmi is None, reason="requires gemmi")
def test_peak_row_format_rejects_duplicate_ids(tmp_path: Path):
    fixed = "# Number of dimensions 3\n" + (
        "\n".join((line + " 0 0") if line and not line.startswith("#") else line for line in MALFORMED.splitlines())
        + "\n"
    )
    p, out = packet(tmp_path, fixed)
    out.write_text(PEAK_ROW_FORMAT.replace("stop_", "1 8.120 120.400 4.210 8000\nstop_"))
    result = validator.compare_peaks(p, json.loads((p / "packet.json").read_text()), validator._tables([out]))
    assert result["errors"]


def test_integrity_failure_does_not_read_external_sources(tmp_path: Path):
    p, out = packet(tmp_path)
    manifest = json.loads((p / "packet.json").read_text())
    manifest["files"][0]["path"] = "../../outside.str"
    (p / "packet.json").write_text(json.dumps(manifest))
    assert not validator.verify(p, [out])["pass"]


def test_nonfinite_observations_are_not_numbers():
    assert validator._num("NaN") is None
    assert validator._num("Infinity") is None


def test_cns_right_hand_ambiguity_and_unsupported_wildcards():
    text = (
        "assign (segid A and resid 12 and name HA) "
        "((segid B and resid 3 and name H) or (segid B and resid 4 and name H)) 3 1 2"
    )
    assert len(validator._cns_restraints(text)[0]["right"]) == 2
    with pytest.raises(ValueError, match="Unsupported CNS selection"):
        validator._cns_restraints(text.replace("name HA", "name HB#"))


def test_gemmi_adapter_preserves_unknown_and_inapplicable_tokens(tmp_path: Path):
    path = tmp_path / "missing.str"
    path.write_text("data_test\nloop_\n_Atom_chem_shift.Val\n_Atom_chem_shift.Val_err\n1.2 .\n1.3 ?\n")
    assert [row["val_err"] for row in validator._tables([path])[0].rows] == [".", "?"]


def test_output_must_be_hash_bound_to_the_attempt(tmp_path: Path):
    artifact = tmp_path / "output.str"
    artifact.write_text("original")
    row = {"path": "output.str", "size": 8, "sha256": hashlib.sha256(b"original").hexdigest()}
    assert not validator._artifact_errors(tmp_path, [row], [artifact])
    artifact.write_text("tampered")
    assert validator._artifact_errors(tmp_path, [row], [artifact])
    assert validator._artifact_errors(tmp_path, [], [artifact])


def test_star_framecode_references_are_not_cif_syntax_errors(tmp_path: Path):
    path = tmp_path / "references.str"
    path.write_text(
        "data_x\nsave_assembly\nloop_\n_Entity_assembly.ID\n"
        "_Entity_assembly.Entity_label\n1 $entity_1\n2 $entity_2\nstop_\nsave_\n"
    )
    table = validator._tables([path])[0]
    assert len(table.rows) == 2
    assert table.rows[0]["entity_label"] == "$entity_1"
