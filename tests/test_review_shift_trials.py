"""Offline verification for the pre-review assigned-shift trial builder."""

from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

import pytest

from bmrb_extract_evaluation.review_shift_trials import (
    CAMPAIGN,
    SHIFT_CASES,
    command_for_case,
    prepare_case,
    verify_nmrview_triplets,
)

REPO = Path(__file__).resolve().parents[1]


@pytest.mark.medium
def test_nmrview_derivative_preserves_every_shift_triple() -> None:
    assert verify_nmrview_triplets(REPO / CAMPAIGN) == 158


@pytest.mark.medium
@pytest.mark.parametrize("label", sorted(SHIFT_CASES))
def test_all_five_cases_stage_hash_verified_inputs(tmp_path: Path, label: str) -> None:
    case = prepare_case(REPO / CAMPAIGN, tmp_path, label)
    assert case["instance"] == "bmrb_local"
    assert case["status"] == "preflight_only"
    assert case["scientific_verdict"] == "not_reviewed"
    assert len(case["inputs"]) == 3

    for row in case["inputs"]:
        staged = Path(row["staged"])
        assert staged.is_file()
        assert hashlib.sha256(staged.read_bytes()).hexdigest() == row["staged_sha256"]

    if label == "nmrview":
        assert [row["file_type"] for row in case["inputs"] if row["derived"]] == ["nm-shi-vie"]
    else:
        assert all(not row["derived"] for row in case["inputs"])


@pytest.mark.medium
def test_conversion_command_cannot_submit_to_hosted_instances(tmp_path: Path) -> None:
    case = prepare_case(REPO / CAMPAIGN, tmp_path, "aria")
    argv = command_for_case(case, tmp_path)
    assert argv.count("--instances") == 1
    assert argv[argv.index("--instances") + 1] == "bmrb_local"
    assert "--remote" not in argv
    assert "--skip-local" not in argv
    assert "--target" in argv
    assert argv.count("--file") == 3


@pytest.mark.medium
def test_source_mutation_fails_closed(tmp_path: Path) -> None:
    source = REPO / CAMPAIGN / "blocked-attempts/6nom-aria-shifts"
    clone = tmp_path / "campaign/blocked-attempts/6nom-aria-shifts"
    (clone / "work").mkdir(parents=True)
    (clone / "inputs").mkdir()
    shutil.copyfile(source / "work/manifest.json", clone / "work/manifest.json")
    manifest = json.loads((clone / "work/manifest.json").read_text(encoding="utf-8"))
    for row in manifest["submission"]["files"]:
        shutil.copyfile(source / "inputs" / row["name"], clone / "inputs" / row["name"])

    shift = clone / "inputs/6nom-shifts-aria.xml"
    shift.write_bytes(shift.read_bytes() + b"\n#modified\n")
    with pytest.raises(ValueError, match="hash/size mismatch"):
        prepare_case(tmp_path / "campaign", tmp_path / "out", "aria")
