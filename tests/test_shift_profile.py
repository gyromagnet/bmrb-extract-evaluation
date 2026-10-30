"""Independent shift contracts and targeted scientific corruptions."""

from __future__ import annotations

from pathlib import Path
from typing import TypedDict

import pytest

from bmrb_extract_evaluation.shift_core import build, qualify
from bmrb_extract_evaluation.shift_profile import ShiftProfileError, compare, frames

pytestmark = pytest.mark.medium
ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    "star": ROOT / "test_files/synthetic/positive/chemical_shifts/nmr_star/assigned_shifts.str",
    "nef": ROOT / "test_files/qualification/shifts/nef-shifts-only.nef",
}


def change_shift(text: str, field: str, value: str) -> str:
    """Mutate one named scientific field, independent of whitespace alignment."""
    tokens = text.splitlines(keepends=True)
    fields = [line.strip().split(".")[1].lower() for line in tokens if line.strip().startswith("_Atom_chem_shift.")]
    first = next(line for line in tokens if len(line.split()) == len(fields) and line.split()[0] == "1")
    values = first.split()
    values[fields.index(field)] = value
    return text.replace(first, " ".join(values) + "\n", 1)


@pytest.mark.parametrize("kind", ["star", "nef"])
def test_complete_explicit_shift_facts_match_expected_serialization(kind: str):
    result = compare(SOURCES[kind], ROOT / f"tests/data/shift-core-{kind}-expected.str")
    assert result["profile_pass"], result["errors"]
    assert not result["full_deposition_qualified"]


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("val", "4.211"),
        ("val", "4.21"),
        ("val_err", "0.000"),
        ("val_err", "?"),
        ("atom_isotope_number", "2"),
        ("comp_id", "GLY"),
        ("seq_id", "2"),
        ("assigned_chem_shift_list_id", "2"),
        ("ambiguity_code", "2"),
        ("atom_id", "HB1"),
        ("entity_id", "2"),
        ("entity_assembly_id", "2"),
    ],
)
def test_output_corruptions_are_detected(tmp_path: Path, field: str, value: str):
    text = (ROOT / "tests/data/shift-core-star-expected.str").read_text()
    output = tmp_path / "corrupted.str"
    output.write_text(change_shift(text, field, value))
    assert not compare(SOURCES["star"], output)["profile_pass"]


@pytest.mark.parametrize("kind", ["star", "nef"])
def test_output_loss_and_duplication_are_detected(tmp_path: Path, kind: str):
    text = (ROOT / f"tests/data/shift-core-{kind}-expected.str").read_text()
    lines = text.splitlines(keepends=True)
    observation = next(line for line in lines if "ALA" in line and len(line.split()) > 20)
    output = tmp_path / "trial.str"
    for replacement in ("", observation * 2):
        output.write_text(text.replace(observation, replacement, 1))
        assert not compare(SOURCES[kind], output)["profile_pass"]


def test_unavailable_uncertainty_is_not_equivalent_to_zero(tmp_path: Path):
    text = SOURCES["star"].read_text().replace("1.390 . 1 1", "1.390 0 1 1")
    source = tmp_path / "source.str"
    source.write_text(text)
    result = compare(source, ROOT / "tests/data/shift-core-star-expected.str")
    assert not result["profile_pass"]


def test_unsupported_source_unit_or_ambiguity_never_qualifies(tmp_path: Path):
    text = SOURCES["star"].read_text()
    output = ROOT / "tests/data/shift-core-star-expected.str"
    for changed in (
        text.replace("0.020 1 1", "0.020 2 1"),
        text.replace(
            "save_assigned_chemical_shifts\n",
            "save_assigned_chemical_shifts\n_Assigned_chem_shift_list.Chem_shift_units Hz\n",
        ),
    ):
        source = tmp_path / "source.str"
        source.write_text(changed)
        assert not compare(source, output)["profile_pass"]


def test_dangling_metadata_pointer_is_not_native_success(tmp_path: Path):
    text = (ROOT / "tests/data/shift-core-star-expected.str").read_text()
    lines = text.splitlines(keepends=True)
    original = next(line for line in lines if "_Assigned_chem_shift_list.Sample_condition_list_ID " in line)
    output = tmp_path / "trial.str"
    output.write_text(text.replace(original, original.rsplit(None, 1)[0] + " 1\n"))
    assert "Dangling" in compare(SOURCES["star"], output)["errors"][0]


@pytest.mark.parametrize(
    "text", ["data_x save_a save_a save_", "data_x save_a _X.a 1 _X.a 2 save_", "data_x save_a _X.a 1", "data_x data_y"]
)
def test_frame_structure_is_fail_closed(tmp_path: Path, text: str):
    source = tmp_path / "bad.str"
    source.write_text(text)
    with pytest.raises(ShiftProfileError):
        frames(source)


def test_qualification_requires_actual_conversion_evidence(tmp_path: Path):
    build(ROOT, tmp_path)
    report = qualify(tmp_path / "shift-core-star", tmp_path / "evidence/shift-core-star")
    assert not report["profile_qualified"]
    assert report["errors"] == ["Missing native run ledger"]


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("'1H chemical shifts'   6", "'1H chemical shifts'   7"),
        ("synthetic_AG", "different_molecule"),
        ("$entity_1", "$entity_9"),
        ("_Atom_chem_shift.Val_err", "_Atom_chem_shift.Unknown_error"),
    ],
)
def test_graph_metadata_and_derived_counts_are_checked(tmp_path: Path, old: str, new: str):
    text = (ROOT / "tests/data/shift-core-star-expected.str").read_text()
    assert old in text
    output = tmp_path / "trial.str"
    output.write_text(text.replace(old, new, 1))
    assert not compare(SOURCES["star"], output)["profile_pass"]


def test_observation_row_order_is_not_scientific_identity(tmp_path: Path):
    text = (ROOT / "tests/data/shift-core-star-expected.str").read_text()
    lines = text.splitlines(keepends=True)
    selected = [index for index, line in enumerate(lines) if len(line.split()) > 20]
    observations = [lines[index] for index in selected]
    for index, observation in zip(selected, reversed(observations), strict=True):
        lines[index] = observation
    output = tmp_path / "reordered.str"
    output.write_text("".join(lines))
    assert compare(SOURCES["star"], output)["profile_pass"]


def test_corrected_seed_retains_observations_and_validates_frame_pointers(tmp_path: Path):
    source = ROOT / "test_files/qualification/shifts/star-shifts-only.str"
    output = ROOT / "tests/data/shift-core-star-seed-expected.str"
    assert compare(source, output)["profile_pass"]
    broken = tmp_path / "broken.str"
    text = source.read_text()
    broken.write_text(text.replace("FIXTURE_SHIFTS 3", "FIXTURE_SHIFTS 2", 1))
    assert not compare(broken, output)["profile_pass"]


class RepeatObservation(TypedDict):
    environment: dict[str, str]
    execution_status: str
    validation_status: str
    validation_warnings: int
    validation_errors: int
    diagnostics: dict[str, str | None]
    stage_events: list[dict[str, str]]
    input_bundle: dict[str, list[dict[str, str]]]
    artifacts: dict[str, list[dict[str, str]]]


class RepeatRun(TypedDict):
    attempt_id: str
    observations: dict[str, RepeatObservation]


@pytest.mark.parametrize(
    "fault",
    [
        "none",
        "single",
        "same_attempt",
        "different_image",
        "different_input",
        "tampered_output",
        "internal_error",
        "warning",
    ],
)
def test_repeatability_requires_matching_independent_evidence(tmp_path: Path, fault: str):
    import hashlib
    import json

    from bmrb_extract_evaluation.shift_core import repeated_attempts

    build(ROOT, tmp_path)
    packet = tmp_path / "shift-core-star"
    manifest = json.loads((packet / "packet.json").read_text())
    evidence = tmp_path / "evidence/shift-core-star"
    records: list[RepeatRun] = []
    for identifier in ("first", "second"):
        output = evidence / "attempts" / identifier / "local-profiles/bmrb_local/output/C_8000001_nmr-data.str"
        output.parent.mkdir(parents=True)
        output.write_bytes((ROOT / "tests/data/shift-core-star-seed-expected.str").read_bytes())
        observation: RepeatObservation = {
            "environment": {"image": "fixed"},
            "execution_status": "completed",
            "validation_status": "ok",
            "validation_warnings": 0,
            "validation_errors": 0,
            "diagnostics": {"error": None, "analysis_error": None},
            "stage_events": [],
            "input_bundle": {"files": manifest["files"]},
            "artifacts": {
                "files": [
                    {
                        "path": "local-profiles/bmrb_local/output/C_8000001_nmr-data.str",
                        "sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
                    }
                ]
            },
        }
        records.append({"attempt_id": identifier, "observations": {"bmrb_local": observation}})
    last = records[-1]["observations"]["bmrb_local"]
    if fault == "single":
        records = records[:1]
    elif fault == "same_attempt":
        records[-1]["attempt_id"] = "first"
    elif fault == "different_image":
        last["environment"]["image"] = "other"
    elif fault == "different_input":
        last["input_bundle"] = {"files": [{"purpose": "chemical_shifts", "sha256": "wrong"}]}
    elif fault == "tampered_output":
        output.write_text("data_corrupted\n")
    elif fault == "internal_error":
        last["stage_events"] = [{"stage": "driver.diagnostic", "detail": "Error - hidden failure"}]
    elif fault == "warning":
        last["validation_warnings"] = 1
    (evidence / "runs.jsonl").write_text("".join(json.dumps(row) + "\n" for row in records))
    report = repeated_attempts(packet, evidence)
    assert bool(report["errors"]) == (fault != "none")


def test_nef_generated_row_ids_may_be_renumbered_without_changing_facts(tmp_path: Path):
    text = (ROOT / "tests/data/shift-core-nef-expected.str").read_text()
    output = tmp_path / "renumbered.str"
    output.write_text(change_shift(text, "id", "9"))
    assert compare(SOURCES["nef"], output)["profile_pass"]


def test_build_never_overwrites_existing_packets_or_evidence(tmp_path: Path):
    build(ROOT, tmp_path)
    manifest = (tmp_path / "shift-core-star/packet.json").read_bytes()
    with pytest.raises(ShiftProfileError, match="fresh output"):
        build(ROOT, tmp_path)
    assert (tmp_path / "shift-core-star/packet.json").read_bytes() == manifest


def test_unknown_output_unit_declarations_do_not_escape_the_closed_profile(tmp_path: Path):
    text = (ROOT / "tests/data/shift-core-star-expected.str").read_text()
    output = tmp_path / "unsupported.str"
    output.write_text(
        text.replace(
            "save_assigned_chemical_shifts\n",
            "save_assigned_chemical_shifts\n_Assigned_chem_shift_list.Chem_shift_units Hz\n",
        )
    )
    assert not compare(SOURCES["star"], output)["profile_pass"]


def test_an_extra_output_molecule_is_invention_even_without_extra_shifts(tmp_path: Path):
    text = (ROOT / "tests/data/shift-core-nef-expected.str").read_text()
    extra = (
        "\nsave_invented_entity\n_Entity.Sf_category entity\n"
        "_Entity.Sf_framecode invented_entity\n_Entity.ID 2\nsave_\n"
    )
    output = tmp_path / "invented.str"
    output.write_text(text + extra)
    assert not compare(SOURCES["nef"], output)["profile_pass"]
