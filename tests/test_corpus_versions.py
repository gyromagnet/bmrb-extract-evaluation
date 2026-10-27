"""Read-only three-environment version inventory tests."""

from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from bmrb_extract_evaluation import corpus_versions


@pytest.mark.small
def test_uniform_local_version_mapping(monkeypatch: pytest.MonkeyPatch) -> None:
    calls = []

    def fake_run(argv: list[str], **_kwargs: object) -> SimpleNamespace:
        calls.append(argv)
        if "inspect" in argv:
            return SimpleNamespace(stdout=json.dumps({"Id": "sha256:abc", "RepoDigests": ["repo@sha256:abc"]}))
        name = argv[-2]
        output = (
            "MAXIT_VER=1\nDIC_VER=2\nCCD_REL=3\nSECRET=ignore\n"
            if "maxit" in name
            else "UTILS_NMR_VER=4\nCCD_REL=5\nCS_STAT_REL=6\n"
        )
        return SimpleNamespace(stdout=output)

    monkeypatch.setattr(corpus_versions, "subprocess", SimpleNamespace(run=fake_run))
    result = corpus_versions.local_versions()
    assert result["software"] == {"maxit": "1", "utils_nmr": "4"}
    assert result["resource"] == {"pdbx_dict": "2", "ccd_co": "3", "ccd_nmr": "5", "cs_stat": "6"}
    assert len(calls) == 4
    assert all("--pull=never" in argv for argv in calls if "run" in argv)
    assert "SECRET" not in json.dumps(result)


@pytest.mark.small
def test_render_missing_version_explicitly(capsys: pytest.CaptureFixture[str]) -> None:
    result = {site: {"data": {"software": {}, "resource": {}}, "error": None} for site in ("Local", "PDBj", "BMRB")}
    corpus_versions.render(result)
    output = capsys.readouterr().out
    assert "resource.cs_stat" in output
    assert "—" in output
