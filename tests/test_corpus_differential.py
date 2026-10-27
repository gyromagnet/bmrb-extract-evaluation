"""Offline checks for the differential corpus result contract."""

from __future__ import annotations

import hashlib
import json
from typing import TYPE_CHECKING

import pytest

from bmrb_extract_evaluation import corpus_differential as differential

if TYPE_CHECKING:
    from pathlib import Path

pytestmark = pytest.mark.medium


@pytest.mark.medium
def test_inventory_is_hash_bound() -> None:
    inventory = differential.inventory()
    assert inventory
    assert len({case["path"] for case in inventory}) == len(inventory)
    for case in inventory:
        assert case["sha256"] == hashlib.sha256(differential.fixture_path(case["path"]).read_bytes()).hexdigest()


def test_output_traversal_rejected(tmp_path: Path) -> None:
    (tmp_path / "good.str").write_text("data_example\n", encoding="utf-8")
    assert differential.output_hashes(tmp_path, ["good.str"])
    with pytest.raises(ValueError, match="Invalid output"):
        differential.output_hashes(tmp_path, ["../escape.str"])


def test_comparison_does_not_invent_missing_runs(tmp_path: Path) -> None:
    fixture = {"path": "a.nef", "sha256": "ab"}
    result = differential.compare(tmp_path, [fixture])
    assert result["runners"] == []
    assert result["cases"][0]["status_disagreement"] is None


def test_comparison_reports_disagreement(tmp_path: Path) -> None:
    fixture = {"path": "a.nef", "sha256": "ab"}
    (tmp_path / "local.json").write_text(
        json.dumps({"cases": [{"path": "a.nef", "sha256": "ab", "success": True, "parsed": True}]}),
        encoding="utf-8",
    )
    (tmp_path / "hosted.json").write_text(
        json.dumps({"cases": [{"path": "a.nef", "sha256": "ab", "execution_status": "failed", "status": "rejected"}]}),
        encoding="utf-8",
    )
    result = differential.compare(tmp_path, [fixture])
    assert result["summary"]["paired"] == 1
    assert result["summary"]["status_disagreements"] == 1


def test_schema_failure_does_not_imply_scientific_failure(tmp_path: Path) -> None:
    fixture = {"path": "a.nef", "sha256": "ab"}
    (tmp_path / "local.json").write_text(
        json.dumps({
            "cases": [
                {
                    "path": "a.nef",
                    "sha256": "ab",
                    "success": True,
                    "report_valid": False,
                    "analysis_error": "schema mismatch",
                    "errors": 0,
                    "warnings": 0,
                }
            ]
        }),
        encoding="utf-8",
    )
    (tmp_path / "hosted.json").write_text(
        json.dumps({
            "cases": [
                {
                    "path": "a.nef",
                    "sha256": "ab",
                    "status": "accepted",
                    "diagnostics": [
                        {
                            "task": "convert_nmr_data",
                            "status": "completed",
                            "report_status": "Error",
                            "report_summary": "Found total 7 errors in NMR data",
                        }
                    ],
                }
            ]
        }),
        encoding="utf-8",
    )
    row = differential.compare(tmp_path, [fixture])["cases"][0]
    assert row["observations"]["local"]["validation_status"] == "unknown"
    assert row["observations"]["hosted"]["validation_status"] == "error"
    assert "validation_status" not in row["disagreements"]
    assert row["observations"]["local"]["report_schema_error"] == "schema mismatch"


def test_unpaired_results_not_disagreements(tmp_path: Path) -> None:
    fixture = {"path": "a.nef", "sha256": "ab"}
    (tmp_path / "local.json").write_text(
        json.dumps({"cases": [{"path": "a.nef", "sha256": "ab", "success": True}]}),
        encoding="utf-8",
    )
    result = differential.compare(tmp_path, [fixture])
    assert result["summary"]["paired"] == 0
    assert result["summary"]["status_disagreements"] == 0


def test_comparison_rejects_wrong_input(tmp_path: Path) -> None:
    (tmp_path / "local.json").write_text(
        json.dumps({"cases": [{"path": "a.nef", "sha256": "wrong"}]}),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="missing or mismatched input SHA-256"):
        differential.compare(tmp_path, [{"path": "a.nef", "sha256": "expected"}])


def test_hosted_session_error_not_counted_as_pair(tmp_path: Path) -> None:
    """A session-reuse error is not a conversion execution."""
    fixture = {"path": "a.nef", "sha256": "ab"}
    (tmp_path / "local.json").write_text(
        json.dumps({"cases": [{"path": "a.nef", "sha256": "ab", "success": True}]}),
        encoding="utf-8",
    )
    (tmp_path / "hosted.json").write_text(
        json.dumps({
            "cases": [
                {
                    "path": "a.nef",
                    "sha256": "ab",
                    "status": "error",
                    "error": "Use a fresh unprocessed session per fixture",
                }
            ]
        }),
        encoding="utf-8",
    )
    result = differential.compare(tmp_path, [fixture])
    assert result["summary"]["paired"] == 0
    assert result["summary"]["hosted_errors"] == 1
    assert result["summary"]["status_disagreements"] == 0
    assert result["cases"][0]["disagreements"] == {}


def test_three_way_comparison_distinguishes_pairs(tmp_path: Path) -> None:
    """Three complete observations yield three independently assessed pairs."""
    fixture = {"path": "a.nef", "sha256": "ab"}
    (tmp_path / "local.json").write_text(
        json.dumps({
            "cases": [
                {"path": "a.nef", "sha256": "ab", "success": True, "report_valid": True, "errors": 0, "warnings": 0}
            ]
        }),
        encoding="utf-8",
    )
    for target, errors in (("hosted", 0), ("dev", 1)):
        (tmp_path / f"{target}.json").write_text(
            json.dumps({
                "cases": [
                    {
                        "path": "a.nef",
                        "sha256": "ab",
                        "status": "accepted",
                        "execution_status": "completed",
                        "conversion_status": "completed",
                        "validation_status": "error" if errors else "ok",
                        "validation_errors": errors,
                    }
                ]
            }),
            encoding="utf-8",
        )
    result = differential.compare(tmp_path, [fixture])
    summary = result["summary"]
    assert summary["triple"] == 1
    assert summary["pairs"]["local_vs_hosted"]["comparable"] == 1
    assert summary["pairs"]["local_vs_dev"]["measured_disagreements"]["validation_status"] == 1
    assert summary["pairs"]["hosted_vs_dev"]["measured_disagreements"]["validation_errors"] == 1


def test_development_session_error_is_not_a_triple(tmp_path: Path) -> None:
    """An API/session error cannot masquerade as a completed third backend."""
    fixture = {"path": "a.nef", "sha256": "ab"}
    for target, record in (
        ("local", {"success": True}),
        ("hosted", {"status": "accepted", "execution_status": "completed"}),
        ("dev", {"status": "error", "error": "API unavailable"}),
    ):
        (tmp_path / f"{target}.json").write_text(
            json.dumps({"cases": [{"path": "a.nef", "sha256": "ab", **record}]}),
            encoding="utf-8",
        )
    result = differential.compare(tmp_path, [fixture])
    assert result["summary"]["paired"] == 1
    assert result["summary"]["triple"] == 0
    assert result["summary"]["pairs"]["local_vs_dev"]["comparable"] == 0
