"""Minimal CYANA probe provenance and direction controls."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

import pytest

from bmrb_extract_evaluation import cyana_6svc as experiment
from bmrb_extract_evaluation import cyana_6svc_probe as probe
from bmrb_extract_evaluation.wwpdb_restraint_witness import as_upper, cyana_native, digest


@pytest.mark.medium
def test_four_factorial_probes(tmp_path: Path) -> None:
    manifest = probe.prepare_probes(Path(__file__).resolve().parents[1], tmp_path)
    rows = manifest["probes"]
    assert set(rows) == {"lol-annotated", "lol-clean", "upl-annotated", "upl-clean"}
    payloads = {name: (tmp_path / row["path"]).read_bytes() for name, row in rows.items()}
    assert payloads["lol-annotated"] == payloads["upl-annotated"]
    assert payloads["lol-clean"] == payloads["upl-clean"]
    assert payloads["lol-annotated"].count(probe.ANNOTATION) == 1
    assert probe.ANNOTATION not in payloads["lol-clean"]
    assert all(digest(payloads[name]) == row["sha256"] for name, row in rows.items())
    lower = cyana_native(payloads["lol-annotated"], lower=True)
    assert lower.total() == 4
    assert lower == cyana_native(payloads["lol-clean"], lower=True)
    assert as_upper(lower) == cyana_native(payloads["upl-annotated"], lower=False)
    assert as_upper(lower) == cyana_native(payloads["upl-clean"], lower=False)


@pytest.mark.small
def test_fact_details_distinguish_missing_and_reversed() -> None:
    native = b"6 LYS HA 6 LYS HD2 4.34\n"
    lower = cyana_native(native, lower=True)
    upper = cyana_native(native, lower=False)
    rows = experiment.fact_details(lower, upper)
    assert len(rows) == 2
    assert {(row["lower"], row["upper"], row["expected"], row["observed"]) for row in rows} == {
        ("4.34", None, 1, 0),
        (None, "4.34", 0, 1),
    }
    assert experiment.fact_details(lower, Counter()) == [row for row in rows if row["expected"]]
