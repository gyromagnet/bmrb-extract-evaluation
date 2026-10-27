"""Profile selection and isolated result comparison."""

from __future__ import annotations

import json
from types import SimpleNamespace
from typing import TYPE_CHECKING

import pytest

from bmrb_extract_evaluation import corpus_profiles

if TYPE_CHECKING:
    from pathlib import Path


@pytest.mark.small
def test_image_selection_never_falls_back(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("BMRB_EXTRACT_PDBJ_MAXIT_IMAGE", raising=False)
    monkeypatch.delenv("BMRB_EXTRACT_PDBJ_UTILS_NMR_IMAGE", raising=False)
    assert "pdbj" in corpus_profiles.resolve_images("pdbj")[0]
    monkeypatch.setenv("BMRB_EXTRACT_PDBJ_UTILS_NMR_IMAGE", "sha256:custom")
    assert corpus_profiles.resolve_images("pdbj")[1] == "sha256:custom"


@pytest.mark.small
def test_missing_image_stops_before_conversion(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(corpus_profiles, "cases", lambda: [SimpleNamespace(path="a.str")])

    def unavailable(_image: str) -> dict:
        msg = "image unavailable"
        raise RuntimeError(msg)

    monkeypatch.setattr(corpus_profiles, "inspect_image", unavailable)
    with pytest.raises(RuntimeError, match="image unavailable"):
        corpus_profiles.run("pdbj", "a.str", tmp_path)
    assert not list(tmp_path.rglob("results.json"))


@pytest.mark.medium
def test_profile_comparison_is_read_only(tmp_path: Path) -> None:
    path = "a.str"
    import hashlib

    key = hashlib.sha256(path.encode()).hexdigest()[:16]
    for name, status in (("bmrb", "OK"), ("pdbj", "Error")):
        target = tmp_path / name / key
        target.mkdir(parents=True)
        (target / "results.json").write_text(
            json.dumps({
                "cases": [
                    {"path": path, "status": status, "success": True, "timing": {"conversion_wall_seconds": 2.0}}
                ],
                "images": {"image": name},
            }),
            encoding="utf-8",
        )
    result = corpus_profiles.compare(path, tmp_path)
    assert result["validation_disagreement"]
    assert not result["image_identity_equal"]
