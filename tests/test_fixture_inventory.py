"""Guard provenance, integrity, and scientific status of the active fixtures."""

from __future__ import annotations

import csv
import hashlib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1] / "test_files"


def _entries(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def _git_blob_sha(path: Path) -> str:
    content = path.read_bytes()
    header = f"blob {len(content)}".encode("ascii") + bytes([0])
    return hashlib.sha1(header + content, usedforsecurity=False).hexdigest()


@pytest.mark.small
def test_scraped_fixture_identity_and_claims() -> None:
    """Recorded local hashes must agree; unsupported byte-equality claims fail."""
    group = ROOT / "scraped"
    rows = _entries(group / "manifest.tsv")
    assert len(rows) >= 60
    paths = set()
    drifted = set()
    for record in rows:
        name = record["path"]
        assert name not in paths
        paths.add(name)
        local = group / name
        assert local.is_file(), name
        assert _git_blob_sha(local) == record["target_sha"], name
        if record["status"] == "vendored-byte-exact":
            assert record["source_sha"] == record["target_sha"], name
        elif record["status"] == "byte-identity-drift-unresolved":
            drifted.add(name)
            assert record["source_sha"] != record["target_sha"], name
    assert drifted == {
        "peaks/topspin/coffee_peaklist.xml",
        "peaks/xwinnmr/erythromycin_peak.txt",
        "restraints/saxs/ALDH7A1SAXS.dat",
    }


@pytest.mark.small
def test_constructed_fixture_purpose_and_expected_status() -> None:
    """No constructed fixture is silently treated as a qualified positive."""
    for intent in ("positive", "negative"):
        root = ROOT / "synthetic" / intent
        seen: set[str] = set()
        rows = _entries(root / "manifest.tsv")
        assert rows
        for record in rows:
            path = record["path"]
            assert path not in seen
            seen.add(path)
            assert (root / path).is_file(), path
            assert record["format"] and record["expected"]
            assert record["provenance"] and record["reason"]


@pytest.mark.small
def test_matched_and_independent_shift_references_remain() -> None:
    """Original matched bundles and independent shift oracles stay local."""
    expected = [
        "matched/2l9r/2l9r.cif",
        "matched/2l9r/bmr17484_3.str",
        "matched/2mtx/2MTX.cif",
        "matched/2mtx/bmr25190_3.str",
        "qualification/shifts/nef-shifts-only.nef",
        "qualification/shifts/star-shifts-only.str",
    ]
    for relative in expected:
        assert (ROOT / relative).is_file(), relative
