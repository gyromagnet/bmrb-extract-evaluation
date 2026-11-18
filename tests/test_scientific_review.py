"""Unit tests for provenance-first scientific review preparation."""

from __future__ import annotations

import csv
import hashlib
import json
import zipfile
from typing import TYPE_CHECKING

import pytest

from bmrb_extract_evaluation.scientific_review import (
    EvidenceError,
    inspect_binding,
    inventory_archive,
    prepare_review,
)

if TYPE_CHECKING:
    from pathlib import Path


def sample_plan(*, known_hash: str | None = None) -> dict:
    case: dict[str, object] = {
        "case_id": "A01",
        "deployment": "PDBj",
        "conversion_id": "8000001",
        "issue_ids": ["YOKO-0004"],
        "required_roles": ["input", "output"],
        "questions": [
            {
                "question_id": "Q1",
                "category": "chemical_shift",
                "question": "What happened to Entity_ID?",
                "historical_source_observation": "Earlier observation: 1",
                "historical_output_observation": "Earlier observation: .",
            }
        ],
    }
    if known_hash is not None:
        case["known_sha256"] = {"input": known_hash}
    return {
        "schema_version": 1,
        "campaign": "test review",
        "cases": [case],
    }


def test_unbound_queue_never_grants_scientific_approval(tmp_path: Path) -> None:
    out = tmp_path / "review"
    result = prepare_review(sample_plan(), {}, tmp_path, out)
    assert result["cases"][0]["missing_roles"] == ["input", "output"]
    assert result["cases"][0]["scientific_verdict"] == "not_reviewed"
    with (out / "manual_review.csv").open(newline="") as f:
        row = next(csv.DictReader(f))
    assert row["scientific_verdict"] == "not_reviewed"
    assert row["historical_source_claim"] == "Earlier observation: 1"
    assert row["source_locator"] == ""
    assert row["reviewer"] == ""


def test_exact_reference_hash_and_no_artifact_copy(tmp_path: Path) -> None:
    source = b"NMR STAR source\n"
    expected = hashlib.sha256(source).hexdigest()
    (tmp_path / "source.str").write_bytes(source)
    (tmp_path / "output.str").write_bytes(b"NMR STAR output\n")
    result = prepare_review(
        sample_plan(known_hash=expected),
        {"cases": {"A01": {"input": {"path": "source.str"}, "output": {"path": "output.str"}}}},
        tmp_path,
        tmp_path / "review",
    )
    case = result["cases"][0]
    assert case["evidence_status"] == "all_artifacts_fingerprinted_provenance_unverified"
    assert case["fingerprints"]["input"]["reference_hash_verified"] is True
    assert case["fingerprints"]["input"]["sha256"] == expected
    assert list((tmp_path / "review").iterdir())
    assert all(item.suffix not in {".str", ".nef"} for item in (tmp_path / "review").iterdir())


def test_mismatched_reference_fails_closed_without_writing(tmp_path: Path) -> None:
    (tmp_path / "source.str").write_bytes(b"not the expected file")
    (tmp_path / "output.str").write_bytes(b"output")
    with pytest.raises(EvidenceError, match="SHA-256 mismatch"):
        prepare_review(
            sample_plan(known_hash="0" * 64),
            {"cases": {"A01": {"input": {"path": "source.str"}, "output": {"path": "output.str"}}}},
            tmp_path,
            tmp_path / "review",
        )
    assert not (tmp_path / "review").exists()


def test_zip_member_fingerprinted_without_extraction(tmp_path: Path) -> None:
    archive = tmp_path / "review.zip"
    with zipfile.ZipFile(archive, "w") as f:
        f.writestr("source/input.nef", b"example")
    item = inspect_binding({"archive": "review.zip", "member": "source/input.nef"}, tmp_path, 1000)
    assert item["size"] == 7
    assert item["sha256"] == hashlib.sha256(b"example").hexdigest()
    assert not (tmp_path / "source").exists()
    out = tmp_path / "zip-index.json"
    rows = inventory_archive(archive, out)
    assert len(rows) == 1
    assert json.loads(out.read_text())["members"][0]["member"] == "source/input.nef"


def test_malicious_member_refused(tmp_path: Path) -> None:
    archive = tmp_path / "review.zip"
    with zipfile.ZipFile(archive, "w") as f:
        f.writestr("../escape.txt", b"bad")
    with pytest.raises(EvidenceError, match="Unsafe archive member"):
        inventory_archive(archive, tmp_path / "index.json")
    assert not (tmp_path / "index.json").exists()


def test_unknown_roles_refused(tmp_path: Path) -> None:
    with pytest.raises(EvidenceError, match="Unknown artifact roles"):
        prepare_review(sample_plan(), {"cases": {"A01": {"foo": {"path": "bar"}}}}, tmp_path, tmp_path / "review")


def test_no_scientific_data_ever_written(tmp_path: Path) -> None:
    (tmp_path / "input.str").write_bytes(b"Private observational contents should not be reproduced")
    prepare_review(sample_plan(), {"cases": {"A01": {"input": {"path": "input.str"}}}}, tmp_path, tmp_path / "review")
    for path in (tmp_path / "review").iterdir():
        assert b"Private observational contents" not in path.read_bytes()


def test_refuse_to_overwrite_review_annotations(tmp_path: Path) -> None:
    out = tmp_path / "review"
    prepare_review(sample_plan(), {}, tmp_path, out)
    with pytest.raises(EvidenceError, match="Refusing to overwrite"):
        prepare_review(sample_plan(), {}, tmp_path, out)


def test_reject_duplicate_zip_names(tmp_path: Path) -> None:
    archive = tmp_path / "duplicates.zip"
    import warnings

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        with zipfile.ZipFile(archive, "w") as f:
            f.writestr("same.str", b"a")
            f.writestr("same.str", b"b")
    with pytest.raises(EvidenceError, match="duplicate"):
        inventory_archive(archive, tmp_path / "dup-index.json")


def test_unknown_case_binding_rejected(tmp_path: Path) -> None:
    with pytest.raises(EvidenceError, match="unknown cases"):
        prepare_review(sample_plan(), {"cases": {"WRONG": {}}}, tmp_path, tmp_path / "review")
