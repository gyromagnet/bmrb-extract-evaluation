"""Offline tiered qualification tests; no hosted endpoint calls."""

import json

import pytest

from bmrb_extract_evaluation.protocol_gate import assess

pytestmark = pytest.mark.small


@pytest.fixture
def matching_report():
    browser = [
        {"ordinal": i, "file_type": file_type} for i, file_type in enumerate(("co-cif", "nm-shi", "nm-res-cya"), 1)
    ]
    cli = [{**item, "sha256": str(i) * 64, "size": i * 100} for i, item in enumerate(browser, 1)]
    return {
        "status": "inconclusive",
        "equivalent": False,
        "differences": [],
        "unverified": [f"upload_{i}.{field}" for i in range(1, 4) for field in ("sha256", "size")],
        "uploads": {"browser": browser, "cli": cli},
        "process": {
            "browser": {"submitted": True, "count": 1, "http_status": 202},
            "cli": {"submitted": True, "count": 1, "http_status": 202},
        },
        "target_depsys": {"browser": "onedep", "cli": "onedep"},
    }


def test_existing_a01_shape_passes_metadata_only(matching_report):
    result = assess(matching_report)
    assert result == {
        "tier": "metadata",
        "status": "passed",
        "scope": "effective_metadata",
        "uploads_checked": 3,
    }
    assert assess(matching_report, tier="bytes")["status"] == "inconclusive"


def test_proven_byte_equivalence(matching_report):
    for browser, cli in zip(
        matching_report["uploads"]["browser"],
        matching_report["uploads"]["cli"],
        strict=True,
    ):
        browser["sha256"] = cli["sha256"]
        browser["size"] = cli["size"]
    matching_report["unverified"] = []
    assert assess(matching_report, tier="bytes")["status"] == "passed"


def test_mismatch_fails_gate(matching_report):
    matching_report["differences"] = [
        {
            "ordinal": 2,
            "field": "file_type",
            "browser": "nm-shi",
            "cli": "nm-res-cns",
        }
    ]
    assert assess(matching_report)["status"] == "failed"


def test_unverified_target_is_not_waived(matching_report):
    matching_report["target_depsys"]["browser"] = None
    assert assess(matching_report)["status"] == "inconclusive"


def test_unknown_nonbyte_evidence_is_not_waived(matching_report):
    matching_report["unverified"].append("upload_1.file_type")
    assert assess(matching_report)["status"] == "inconclusive"


def test_unconfirmed_processing_is_not_waived(matching_report):
    matching_report["process"]["browser"]["http_status"] = 409
    assert assess(matching_report)["status"] == "inconclusive"


def test_no_uploads_cannot_pass(matching_report):
    matching_report["uploads"] = {"browser": [], "cli": []}
    assert assess(matching_report)["status"] == "inconclusive"


def test_incomplete_report_cannot_pass():
    assert assess({})["status"] == "inconclusive"


def test_report_does_not_depend_on_client_request_counts(matching_report):
    matching_report["browser_requests"] = 61
    matching_report["cli_requests"] = 15
    assert assess(json.loads(json.dumps(matching_report)))["status"] == "passed"
