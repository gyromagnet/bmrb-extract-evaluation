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


@pytest.mark.small
def test_frozen_profile_uses_explicit_images_not_default_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("BMRB_EXTRACT_BMRB_UTILS_NMR_IMAGE", "bmrb-extract/utils-nmr:local-fork")
    monkeypatch.delenv("BMRB_EXTRACT_UPSTREAM_FROZEN_MAXIT_IMAGE", raising=False)
    monkeypatch.delenv("BMRB_EXTRACT_UPSTREAM_FROZEN_UTILS_NMR_IMAGE", raising=False)
    assert corpus_profiles.resolve_images("upstream-frozen") == corpus_profiles.DEFAULTS["upstream-frozen"]


@pytest.mark.small
def test_frozen_image_drift_fails_closed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(corpus_profiles, "cases", lambda: [SimpleNamespace(path="a.str")])
    monkeypatch.setattr(corpus_profiles, "inspect_image", lambda image: {"id": "sha256:wrong", "reference": image})
    with pytest.raises(RuntimeError, match="Pinned upstream-frozen maxit image changed"):
        corpus_profiles.run("upstream-frozen", "a.str", tmp_path)
    assert not list(tmp_path.iterdir())


@pytest.mark.small
def test_frozen_run_forwards_images_and_retains_provenance(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(corpus_profiles, "cases", lambda: [SimpleNamespace(path="a.str")])
    maxit, nmr = corpus_profiles.resolve_images("upstream-frozen")
    ids = corpus_profiles.FROZEN_IMAGE_IDS
    monkeypatch.setattr(
        corpus_profiles,
        "inspect_image",
        lambda image: {"id": ids["maxit" if image == maxit else "utils_nmr"], "reference": image},
    )
    executed = []

    def fake_run(argv: list[str], **_kwargs: object) -> SimpleNamespace:
        executed.append(argv)
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(corpus_profiles.subprocess, "run", fake_run)
    corpus_profiles.run("upstream-frozen", "a.str", tmp_path)
    assert len(executed) == 1
    assert executed[0][executed[0].index("--maxit-image") + 1] == maxit
    assert executed[0][executed[0].index("--utils-nmr-image") + 1] == nmr
    record = next(tmp_path.rglob("image-identities.json"))
    assert json.loads(record.read_text())["frozen_baseline"]["application_commit"].startswith("74cc6969")
    with pytest.raises(FileExistsError, match="overwrite"):
        corpus_profiles.run("upstream-frozen", "a.str", tmp_path)
    assert len(executed) == 1


@pytest.mark.medium
def test_named_pair_does_not_replace_historical_comparison(tmp_path: Path) -> None:
    import hashlib

    path = "a.str"
    key = hashlib.sha256(path.encode()).hexdigest()[:16]
    for name, status in (("bmrb", "OK"), ("pdbj", "Error"), ("upstream-frozen", "Warning")):
        dest = tmp_path / name / key
        dest.mkdir(parents=True)
        (dest / "results.json").write_text(
            json.dumps({
                "cases": [{"path": path, "status": status, "input_bundle": {"hash": "same"}}],
                "images": {"image": name},
            }),
            encoding="utf-8",
        )
    legacy = corpus_profiles.compare(path, tmp_path)
    frozen = corpus_profiles.compare(path, tmp_path, baseline="pdbj", candidate="upstream-frozen")
    assert legacy["profiles"].keys() == {"bmrb", "pdbj"}
    assert frozen["profiles"].keys() == {"pdbj", "upstream-frozen"}
    assert frozen["input_bundle_equal"] is True
    assert (tmp_path / "comparison" / f"{key}.json").is_file()
    assert (tmp_path / "comparison/pdbj-vs-upstream-frozen" / f"{key}.json").is_file()
    with pytest.raises(FileExistsError, match="overwrite"):
        corpus_profiles.compare(path, tmp_path, baseline="pdbj", candidate="upstream-frozen")


@pytest.mark.small
def test_pdbj_20261021_uses_existing_dated_local_images(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("BMRB_EXTRACT_PDBJ_20261021_MAXIT_IMAGE", raising=False)
    monkeypatch.delenv("BMRB_EXTRACT_PDBJ_20261021_UTILS_NMR_IMAGE", raising=False)
    assert corpus_profiles.resolve_images("pdbj-20261021") == (
        "bmrb-extract/maxit:pdbj-2026-10-17",
        "bmrb-extract/utils-nmr:pdbj-2026-10-21",
    )
    assert corpus_profiles.resolve_images("pdbj")[1] == "bmrb-extract/utils-nmr:pdbj-2026-10-14"


@pytest.mark.small
def test_pdbj_20261021_image_identity_must_match(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(corpus_profiles, "cases", lambda: [SimpleNamespace(path="a.str")])
    monkeypatch.setattr(corpus_profiles, "inspect_image", lambda image: {"id": "sha256:wrong", "reference": image})
    with pytest.raises(RuntimeError, match="Pinned pdbj-20261021 maxit image changed"):
        corpus_profiles.run("pdbj-20261021", "a.str", tmp_path)
    assert not list(tmp_path.iterdir())
