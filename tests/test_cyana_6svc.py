"""Bound-direction experiment oracle controls."""

from __future__ import annotations

from collections import Counter
from decimal import Decimal
from pathlib import Path

import pytest

from bmrb_extract_evaluation import cyana_6svc as experiment
from bmrb_extract_evaluation.wwpdb_restraint_witness import Bound, unordered

PAIR = unordered(("6", "LYS", "HA"), ("6", "LYS", "HD2"))
LOWER = Bound(PAIR, Decimal("4.34"), None)
UPPER = Bound(PAIR, None, Decimal("6.50"))
INTERVAL = Bound(PAIR, Decimal("4.34"), Decimal("6.50"))


@pytest.mark.small
def test_preserved_combined_interval() -> None:
    result = experiment.assess(Counter([LOWER, UPPER]), Counter([INTERVAL]))
    assert result["logical_records"]["preserved"] is False
    assert result["bound_facts"]["preserved"] is True


@pytest.mark.small
def test_historical_direction_loss_detected() -> None:
    lost = Bound(PAIR, None, Decimal("4.34"))
    result = experiment.assess(Counter([LOWER, UPPER]), Counter([lost, UPPER]))
    assert result["bound_facts"]["preserved"] is False
    assert result["all_upper_loss_model"]["preserved"] is True


@pytest.mark.small
def test_missing_bound_and_multiplicity() -> None:
    result = experiment.assess(Counter([LOWER, LOWER, UPPER]), Counter([INTERVAL]))
    assert result["bound_facts"]["missing"] == 1
    assert result["bound_facts"]["preserved"] is False


@pytest.mark.small
def test_unbounded_output_is_not_silently_discarded() -> None:
    result = experiment.assess(Counter([LOWER]), Counter([LOWER, Bound(PAIR, None, None)]))
    assert result["bound_facts"]["excess"] == 1


@pytest.mark.medium
def test_prepare_real_native_sources(tmp_path: Path) -> None:
    repository = Path(__file__).resolve().parents[1]
    result = experiment.prepare(repository, tmp_path)
    assert result["source_counts"] == {"lol": 690, "upl": 603}
    assert experiment.expected_facts(tmp_path / "inputs", "both").total() == 1293
    with pytest.raises(FileExistsError):
        experiment.prepare(repository, tmp_path)


@pytest.mark.medium
def test_empty_restraint_output(tmp_path: Path) -> None:
    output = tmp_path / "output.str"
    output.write_text("data_x\nsave_entry\n_Entry.ID x\nsave_\n", encoding="utf-8")
    result = experiment.assess_output(Counter([LOWER]), output)
    assert result["bound_facts"]["missing"] == 1
    assert result["member_rows"] == 0
