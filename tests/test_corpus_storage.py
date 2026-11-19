"""Synthetic, offline regression checks for the deduplicated corpus layout."""

from __future__ import annotations

import csv
from pathlib import Path

import pytest

from bmrb_extract_evaluation.corpus_storage import _git_blob_sha1, verify_repository


def _make_linked_corpus(root: Path) -> tuple[Path, Path]:
    source = root / "source-packets/2026-11-19/sample/inputs/sample.dat"
    target = root / "scientific-review/cases/sample/inputs/sample.dat"
    source.parent.mkdir(parents=True)
    target.parent.mkdir(parents=True)
    original = b"original experimental evidence"
    target.write_bytes(original)
    relative = "../../../../scientific-review/cases/sample/inputs/sample.dat"
    source.symlink_to(relative)
    index = root / "docs/corpus-storage-map.csv"
    index.parent.mkdir(parents=True)
    with index.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["path", "target_path", "relative_target", "original_git_blob_sha1", "original_bytes"])
        writer.writerow([
            "source-packets/2026-11-19/sample/inputs/sample.dat",
            "scientific-review/cases/sample/inputs/sample.dat",
            relative,
            _git_blob_sha1(original),
            len(original),
        ])
    return source, target


@pytest.mark.small
def test_linked_original_passes(tmp_path: Path) -> None:
    _make_linked_corpus(tmp_path)
    assert verify_repository(tmp_path) == []


@pytest.mark.small
def test_canonical_content_mutation_fails(tmp_path: Path) -> None:
    _, target = _make_linked_corpus(tmp_path)
    target.write_bytes(b"tampered original")
    assert any("does not match" in message for message in verify_repository(tmp_path))


@pytest.mark.small
def test_retargeted_link_fails(tmp_path: Path) -> None:
    source, _ = _make_linked_corpus(tmp_path)
    source.unlink()
    source.symlink_to("../../../../scientific-review/cases/not-sample/inputs/sample.dat")
    assert any("target differs" in message for message in verify_repository(tmp_path))


@pytest.mark.small
def test_missing_canonical_file_fails(tmp_path: Path) -> None:
    _, target = _make_linked_corpus(tmp_path)
    target.unlink()
    assert verify_repository(tmp_path)
