"""Single-file evidence collection, path mapping and append-only ledgers."""

from __future__ import annotations

import json
from types import SimpleNamespace
from typing import TYPE_CHECKING

import pytest
from bmrb_extract import NmrConfig

from bmrb_extract_evaluation import corpus_conversion, corpus_evidence, corpus_profiles
from bmrb_extract_evaluation.corpus_conversion import Case

if TYPE_CHECKING:
    from pathlib import Path


@pytest.mark.medium
def test_resolve_evaluation_paths_and_verify_external_bytes(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    corpus = tmp_path / "corpus"
    (corpus / "scraped/restraints/cyana").mkdir(parents=True)
    (corpus / "scraped/restraints/cyana/hbond.upl").write_text("data", encoding="utf-8")
    case = SimpleNamespace(path="real/restraints/cyana/hbond.upl")
    monkeypatch.setattr(corpus_evidence, "CORPUS", corpus)
    monkeypatch.setattr(corpus_conversion, "CORPUS", corpus)
    monkeypatch.setattr(corpus_evidence, "cases", lambda: [case])
    assert corpus_evidence.resolve_case("test_files/scraped/restraints/cyana/hbond.upl") is case

    external = tmp_path / "test_files/scraped/restraints/cyana/hbond.upl"
    external.parent.mkdir(parents=True)
    external.write_text("different", encoding="utf-8")
    with pytest.raises(ValueError, match="differs"):
        corpus_evidence.resolve_case(str(external))
    external.write_text("data", encoding="utf-8")
    assert corpus_evidence.resolve_case(str(external)) is case


@pytest.mark.small
def test_negative_path_mapping(monkeypatch: pytest.MonkeyPatch) -> None:
    case = SimpleNamespace(path="negative/truncated_nef.nef")
    monkeypatch.setattr(corpus_evidence, "cases", lambda: [case])
    assert corpus_evidence.resolve_case("test_files/synthetic/negative/unified/nef/truncated_nef.nef") is case


@pytest.mark.small
def test_bundle_difference_blocks_validation_equivalence() -> None:
    a = {
        "target_depsys": "onedep",
        "files": [{"name": "x.str", "file_type": "nm-shi", "sha256": "1", "role": "primary"}],
    }
    b = {
        "target_depsys": "onedep",
        "files": [{"name": "x.str", "file_type": "nm-shi", "sha256": "2", "role": "primary"}],
    }
    observations = {
        name: {
            "collection_status": "observed",
            "status": "accepted",
            "execution_status": "completed",
            "validation_status": "OK",
            "input_bundle": a if name in {"pdbj_hosted", "pdbj_local"} else b,
        }
        for name in corpus_evidence.INSTANCES
    }
    comparisons = corpus_evidence.compare_observations(observations)
    count = len(corpus_evidence.INSTANCES)
    assert len(comparisons) == count * (count - 1) // 2
    unequal = next(row for row in comparisons if row["instances"] == ["pdbj_hosted", "bmrb_hosted"])
    assert unequal["input_bundle"]["status"] == "different"
    assert unequal["validation"]["status"] == "not_comparable"
    equal = next(row for row in comparisons if row["instances"] == ["pdbj_hosted", "pdbj_local"])
    assert equal["validation"]["status"] == "equivalent"
    assert all(row["scientific"]["status"] == "not_evaluated" for row in comparisons)


@pytest.mark.medium
def test_append_one_line_per_ledger_per_invocation(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    corpus = tmp_path / "corpus"
    fixture = corpus / "synthetic/positive/chemical_shifts/nmr_star/assigned_shifts.str"
    fixture.parent.mkdir(parents=True)
    fixture.write_text("data", encoding="utf-8")
    (corpus / "synthetic/positive/manifest.tsv").write_text(
        "path\tcategory\tformat\texpected\tprovenance\n"
        "chemical_shifts/nmr_star/assigned_shifts.str\tchemical_shifts\tNMR-STAR\tvalid-shaped\tderived-spec\n",
        encoding="utf-8",
    )
    case = Case(
        path="chemical_shifts/nmr_star/assigned_shifts.str",
        category="chemical_shifts",
        format="NMR-STAR",
        provenance="derived-spec",
        pathway="bmrbdep",
        file_type="nm-shi",
        reader_code="nmr-star",
    )
    monkeypatch.setattr(corpus_evidence, "CORPUS", corpus)
    monkeypatch.setattr(corpus_conversion, "CORPUS", corpus)
    monkeypatch.setattr(corpus_evidence, "cases", lambda: [case])
    monkeypatch.setattr(
        corpus_evidence, "version_snapshot", lambda: {name: {"status": "test"} for name in corpus_evidence.INSTANCES}
    )
    monkeypatch.setattr(
        corpus_evidence,
        "local_observation",
        lambda *_args: {"collection_status": "observed", "validation_status": "OK", "execution_status": "completed"},
    )
    out = tmp_path / "evidence"
    first = corpus_evidence.collect(case.path, out=out)
    second = corpus_evidence.collect(case.path, out=out)
    assert first["attempt_id"] != second["attempt_id"]
    ids = []
    for name in ("cases", "runs", "comparisons"):
        lines = (out / f"{name}.jsonl").read_text(encoding="utf-8").splitlines()
        assert len(lines) == 2
        payload = [json.loads(line) for line in lines]
        assert [record["attempt_id"] for record in payload] == [first["attempt_id"], second["attempt_id"]]
        assert all(record["schema_version"] == 1 for record in payload)
        ids.append([record["attempt_id"] for record in payload])
    assert ids[0] == ids[1] == ids[2]
    record = json.loads((out / "runs.jsonl").read_text(encoding="utf-8").splitlines()[0])
    assert record["observations"]["pdbj_hosted"]["collection_status"] == "not_run"
    assert record["observations"]["bmrb_hosted"]["collection_status"] == "not_run"


@pytest.mark.small
def test_remote_requires_explicit_authorization(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.delenv("BMRB_EXTRACT_ALLOW_REMOTE", raising=False)
    with pytest.raises(ValueError, match="BMRB_EXTRACT_ALLOW_REMOTE"):
        corpus_evidence.collect("any", out=tmp_path, remote=True)
    assert not list(tmp_path.glob("*.jsonl"))


@pytest.mark.medium
def test_authorized_remote_run_records_two_distinct_site_attempts(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    corpus = tmp_path / "corpus"
    fixture = corpus / "synthetic/positive/chemical_shifts/nmr_star/assigned_shifts.str"
    fixture.parent.mkdir(parents=True)
    fixture.write_bytes(b"test")
    (corpus / "synthetic/positive/manifest.tsv").write_text(
        "path\tcategory\tformat\texpected\tprovenance\n"
        "chemical_shifts/nmr_star/assigned_shifts.str\tchemical_shifts\tNMR-STAR\tvalid-shaped\tderived-spec\n",
        encoding="utf-8",
    )
    case = Case(
        path="chemical_shifts/nmr_star/assigned_shifts.str",
        category="chemical_shifts",
        format="NMR-STAR",
        provenance="derived-spec",
        pathway="bmrbdep",
        file_type="nm-shi",
        reader_code="nmr-star",
    )
    monkeypatch.setattr(corpus_evidence, "CORPUS", corpus)
    monkeypatch.setattr(corpus_conversion, "CORPUS", corpus)
    monkeypatch.setattr(corpus_evidence, "cases", lambda: [case])
    monkeypatch.setattr(
        corpus_evidence,
        "version_snapshot",
        lambda: {instance: {"status": "test"} for instance in corpus_evidence.INSTANCES},
    )
    targets = []

    def run_host(_case: Case, runner: str, _attempt: Path, _timeout: int) -> dict:
        targets.append(runner)
        return {
            "collection_status": "observed",
            "execution_status": "completed",
            "validation_status": "ok",
            "status": "accepted",
        }

    monkeypatch.setattr(corpus_evidence, "hosted_observation", run_host)
    monkeypatch.setenv("BMRB_EXTRACT_ALLOW_REMOTE", "1")
    result = corpus_evidence.collect(case.path, out=tmp_path / "output", remote=True, skip_local=True)
    assert targets == ["hosted", "dev"]
    lines = (tmp_path / "output" / "runs.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    run = json.loads(lines[0])
    assert run["attempt_id"] == result["attempt_id"]
    assert run["observations"]["pdbj_local"]["collection_status"] == "not_run"
    assert run["observations"]["bmrb_hosted"]["validation_status"] == "ok"


@pytest.mark.medium
def test_explicit_support_model_skips_maxit_bootstrap(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    model = tmp_path / "model.cif"
    model.write_text("data_model\n", encoding="utf-8")
    case = Case(
        path="chemical_shifts/nmr_star/assigned_shifts.str",
        category="chemical_shifts",
        format="NMR-STAR",
        provenance="derived-spec",
        pathway="bmrbdep",
        file_type="nm-shi",
        reader_code="nmr-star",
    )

    def bootstrap(*_args: object) -> None:
        pytest.fail("MAXIT bootstrap should not run with an explicit support model")

    def run_case(*_args: object, **kwargs: object) -> dict:
        return {"success": True, "generated_model": kwargs["generated_model"]}

    monkeypatch.setattr(corpus_conversion, "_bootstrap_model", bootstrap)
    monkeypatch.setattr(corpus_conversion, "_run_case", run_case)
    rows = corpus_conversion._execute(
        [case], tmp_path, NmrConfig(secret_key="corpus-test-" + "x" * 32), include_workflows=False, model_file=model
    )
    assert rows[0]["generated_model"] is False
    timing = rows[0]["timing"]
    assert isinstance(timing, dict)
    assert timing["shared_model_bootstrap_seconds"] == pytest.approx(0.0)


@pytest.mark.medium
def test_profile_forwards_explicit_support_file(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr(corpus_profiles, "cases", lambda: [SimpleNamespace(path="a.str")])
    monkeypatch.setattr(
        corpus_profiles, "inspect_image", lambda image: {"id": image, "reference": image, "repo_digests": []}
    )
    commands = []

    def fake_run(argv: list[str], **_kwargs: object) -> None:
        commands.append(argv)

    monkeypatch.setattr(corpus_profiles, "subprocess", SimpleNamespace(run=fake_run))
    model = tmp_path / "input.cif"
    model.write_text("data_model\n", encoding="utf-8")
    result = corpus_profiles.run("pdbj", "a.str", tmp_path / "out", support_model=model)
    assert result.parent.joinpath("image-identities.json").is_file()
    assert len(commands) == 1
    assert commands[0][commands[0].index("--model-file") + 1] == str(model)
