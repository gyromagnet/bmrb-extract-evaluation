"""Offline structural checks for the archive-backed scientific review."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "scientific-review"
ARCHIVE = "3840fd7bac8489d31f57210ee8022080c179ca2f"


def _digest(path: Path) -> str:
    """Compute the Git SHA-1 of an existing ordinary file."""
    data = path.read_bytes()
    header = f"blob {len(data)}".encode("ascii") + bytes([0])
    return hashlib.sha1(header + data, usedforsecurity=False).hexdigest()


def _cases() -> list[Path]:
    return sorted((CORPUS / "cases").iterdir())


@pytest.mark.small
def test_case_indexes_and_evidence_integrity() -> None:
    """Every case has local metadata and a consistent SHA-256 evidence index."""
    with (CORPUS / "hosted-results.csv").open(newline="", encoding="utf-8") as stream:
        expected = {row["case"] for row in csv.DictReader(stream)}
    actual = {p.name for p in _cases()}
    assert len(expected) == 26
    assert actual == expected
    for case in _cases():
        manifest = json.loads((case / "manifest.json").read_text(encoding="utf-8"))
        findings = json.loads((case / "findings.json").read_text(encoding="utf-8"))
        assert manifest["case"] == findings["case"] == case.name
        assert manifest["archive"]["commit"] == ARCHIVE
        assert findings["scientific_qualification"] == "not_established"
        for record in ("provenance", "submission", "feedback"):
            assert (case / "records" / f"{record}.json").is_file()
        for service in ("pdbj", "bmrb"):
            assert (case / f"{service}-conversion.jsonl").is_file()
        assert manifest["attempts"]
        for item in manifest["inputs"]:
            assert item["path"].startswith(f"scientific-review/cases/{case.name}/inputs/")
            assert len(item["git_blob_sha1"]) == 40
            assert item["bytes"] >= 0
            raw = ROOT / item["path"]
            if item["location"] == "retained-for-issue":
                assert raw.is_file()
                assert raw.stat().st_size == item["bytes"]
                assert _digest(raw) == item["git_blob_sha1"]
            else:
                assert item["location"] == "archive"
                assert not raw.exists()
        for attempt in manifest["attempts"]:
            meta = json.loads((case / attempt["manifest"]).read_text(encoding="utf-8"))
            assert meta["case"] == case.name
            assert meta["service"] == attempt["service"]
            if meta["conversion_id"] is None:
                assert not attempt["conversion_id"].startswith("C_")
            else:
                assert str(meta["conversion_id"]) == attempt["conversion_id"].removeprefix("C_")
            by_path = {entry["path"]: entry for entry in meta["files"]}
            assert len(by_path) == len(attempt["objects"])
            prefix = attempt["original_path"].removesuffix("/manifest.json") + "/"
            for item in attempt["objects"]:
                assert item["path"].startswith(prefix)
                relative = item["path"].removeprefix(prefix)
                assert relative in by_path
                assert by_path[relative]["bytes"] == item["bytes"]
                assert len(by_path[relative]["sha256"]) == 64
                assert len(item["git_blob_sha1"]) == 40
                raw = ROOT / item["path"]
                if item["location"] == "retained-for-issue":
                    assert raw.is_file()
                    assert _digest(raw) == item["git_blob_sha1"]
                else:
                    assert item["location"] == "archive"
                    assert not raw.exists()


@pytest.mark.small
def test_issue_reproduction_inputs_remain_local() -> None:
    """Offline issue reproductions must not depend on archived raw files."""
    keys = ("input", "output", "observation", "log", "report")
    for case_path in sorted((ROOT / "issues").glob("*/case.json")):
        data = json.loads(case_path.read_text(encoding="utf-8"))
        referenced = [data[key] for key in keys if isinstance(data.get(key), str)]
        referenced.extend(data.get("inputs", []))
        for name in referenced:
            assert (ROOT / name).is_file(), (case_path, name)


@pytest.mark.small
def test_retired_legacy_runners_are_absent() -> None:
    """No P0 distribution or independent historical packet tree in active checkout."""
    for name in ("p0_suite", "run.py", "review.py", "test_run.py",
                 "p0_scientific_review_runner.zip", "source-packets", "review-packets",
                 "examples",
                 "supporting-records"):
        assert not (ROOT / name).exists(), name
