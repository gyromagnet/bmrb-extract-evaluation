"""Hermetic stage-by-stage source and output qualification contracts."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import pytest

from bmrb_extract_evaluation.build_nmr_submission_suite import (
    make_reference_model,
    make_reference_shifts,
)
from bmrb_extract_evaluation.stage_qualification import (
    assess_stages,
    correlate_shifts_to_coordinates,
)

pytestmark = pytest.mark.medium


@pytest.fixture
def reference_packet(tmp_path: Path) -> Path:
    packet = tmp_path / "reference"
    packet.mkdir()
    model, atoms = make_reference_model()
    shifts = make_reference_shifts(atoms)
    sources = [
        ("00_reference_model.cif", "coordinates", "co-cif", model),
        ("01_reference_shifts.str", "chemical_shifts", "nm-shi", shifts),
    ]
    files = []
    for name, purpose, upload_code, content in sources:
        payload = content.encode("utf-8")
        (packet / name).write_bytes(payload)
        files.append({
            "path": name,
            "purpose": purpose,
            "upload_code": upload_code,
            "sha256": hashlib.sha256(payload).hexdigest(),
            "size": len(payload),
        })
    (packet / "packet.json").write_text(
        json.dumps({
            "packet_id": "reference",
            "target_depsys": "onedep",
            "generated_reference": True,
            "files": files,
        }),
        encoding="utf-8",
    )
    return packet


def _review(packet: Path) -> dict:
    manifest = json.loads((packet / "packet.json").read_text(encoding="utf-8"))
    return correlate_shifts_to_coordinates(packet, manifest)


def _replace_shift_comp(packet: Path) -> None:
    path = packet / "01_reference_shifts.str"
    lines = path.read_text(encoding="utf-8").splitlines()
    index = next(i for i, line in enumerate(lines) if line and line[0].isdigit())
    fields = lines[index].split()
    assert len(fields) == 13
    fields[5] = "XXX"
    lines[index] = " ".join(fields)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    manifest_path = packet / "packet.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["files"][1]["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    manifest["files"][1]["size"] = path.stat().st_size
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")


def test_reference_shift_atoms_correlate_with_coordinate_labels(reference_packet: Path) -> None:
    result = _review(reference_packet)
    assert result["status"] == "bounded_pass"
    assert result["source_shift_records"] > 0
    assert result["uniquely_matched_shift_records"] == result["source_shift_records"]
    assert result["unmatched_shift_records"] == 0
    assert result["ambiguous_shift_records"] == 0


def test_generated_reference_detects_cross_file_residue_mismatch(reference_packet: Path) -> None:
    _replace_shift_comp(reference_packet)
    result = _review(reference_packet)
    assert result["status"] == "failed"
    assert result["unmatched_shift_records"] == 1
    assert any("lack a matching" in item for item in result["errors"])


def test_real_source_does_not_condemn_missing_hydrogens(reference_packet: Path) -> None:
    _replace_shift_comp(reference_packet)
    manifest = json.loads((reference_packet / "packet.json").read_text(encoding="utf-8"))
    manifest["generated_reference"] = False
    result = correlate_shifts_to_coordinates(reference_packet, manifest)
    assert result["status"] == "unverified"
    assert not result["errors"]
    assert result["unmatched_shift_records"] == 1


def test_output_not_provided_is_an_explicit_unrun_stage(reference_packet: Path) -> None:
    report = assess_stages(reference_packet)
    assert report["correlations"]["shift_to_coordinate"]["status"] == "bounded_pass"
    assert report["synthesis"]["status"] == "not_run"
    assert report["status"] == "unverified"
    assert report["scientifically_qualified"] is False
    assert len(report["source"]["per_file"]) == 2


def test_missing_peak_and_restraint_inputs_are_not_applicable(reference_packet: Path) -> None:
    report = assess_stages(reference_packet)
    assert report["correlations"]["peak_to_shift"]["status"] == "not_applicable"
    assert report["correlations"]["restraint_to_coordinate"]["status"] == "not_applicable"
    assert report["correlations"]["shift_to_coordinate"]["status"] == "bounded_pass"


def test_source_coordinates_cannot_be_used_as_generated_coordinates(
    reference_packet: Path,
    tmp_path: Path,
) -> None:
    output = tmp_path / "actual_generated.str"
    output.write_text(
        (reference_packet / "01_reference_shifts.str").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    report = assess_stages(
        reference_packet,
        converted=[output],
        coordinates=[reference_packet / "00_reference_model.cif"],
    )
    assert report["synthesis"]["status"] == "failed"
    assert "Source packet files" in report["synthesis"]["errors"][0]


def test_source_masquerading_as_generated_output_rejected(reference_packet: Path) -> None:
    report = assess_stages(
        reference_packet,
        converted=[reference_packet / "01_reference_shifts.str"],
    )
    assert report["synthesis"]["status"] == "failed"
    assert report["status"] == "failed"
    assert report["scientifically_qualified"] is False



def test_additive_outputs_account_for_unchanged_shift_records(
    reference_packet: Path,
    tmp_path: Path,
) -> None:
    source = (reference_packet / "01_reference_shifts.str").read_text(encoding="utf-8")
    baseline = tmp_path / "baseline.str"
    augmented = tmp_path / "augmented.str"
    baseline.write_text(source, encoding="utf-8")
    augmented.write_text(source, encoding="utf-8")
    report = assess_stages(reference_packet, converted=[augmented], baseline=baseline)
    delta = report["additive_shift_preservation"]
    assert delta["comparison"]["status"] in {"preserved", "normalized"}
    assert delta["baseline_sha256"] == delta["augmented_sha256"]
    assert report["scientifically_qualified"] is False


def test_additive_outputs_detect_omitted_shift_records(
    reference_packet: Path,
    tmp_path: Path,
) -> None:
    source = (reference_packet / "01_reference_shifts.str").read_text(encoding="utf-8")
    lines = source.splitlines()
    index = next(i for i, line in enumerate(lines) if line and line[0].isdigit())
    augmented_text = "\n".join([*lines[:index], *lines[index + 1:]]) + "\n"
    baseline = tmp_path / "baseline.str"
    augmented = tmp_path / "augmented.str"
    baseline.write_text(source, encoding="utf-8")
    augmented.write_text(augmented_text, encoding="utf-8")
    report = assess_stages(reference_packet, converted=[augmented], baseline=baseline)
    delta = report["additive_shift_preservation"]["comparison"]
    assert delta["status"] == "unaccounted"
    assert len(delta["omitted"]) == 1


def test_hash_failure_blocks_all_other_stage_claims(reference_packet: Path) -> None:
    path = reference_packet / "01_reference_shifts.str"
    path.write_bytes(path.read_bytes() + b"\n# after manifest hashing\n")
    report = assess_stages(reference_packet)
    assert report["status"] == "failed"
    assert report["source"]["integrity_errors"]
    assert report["correlations"]["status"] == "blocked"
    assert report["synthesis"]["status"] == "blocked"


def test_no_model_means_no_implicit_shift_to_chain_mapping(reference_packet: Path) -> None:
    manifest = json.loads((reference_packet / "packet.json").read_text(encoding="utf-8"))
    manifest["files"] = [f for f in manifest["files"] if f["purpose"] != "coordinates"]
    result = correlate_shifts_to_coordinates(reference_packet, manifest)
    assert result["status"] == "not_applicable"
    assert result["checked"] is False
