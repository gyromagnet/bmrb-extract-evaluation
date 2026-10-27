"""Official selection, incomplete obligations and evidence identity contracts."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import pytest

from bmrb_extract_evaluation import build_nmr_submission_suite as builder
from bmrb_extract_evaluation import official_set, packet_execution

pytestmark = pytest.mark.medium


@pytest.fixture
def official(tmp_path, monkeypatch):
    out = tmp_path / "official"
    monkeypatch.setattr(
        "sys.argv",
        ["bmrb-packets", "build", "--out", str(out), "--evaluation-root", str(Path(__file__).resolve().parents[1])],
    )
    assert builder.main() == 0
    return out


def test_default_build_selects_interactions_and_preserves_missing_obligations(official):
    packets = {p.parent.name for p in official.glob("*/packet.json")}
    assert len(packets) == 66
    assert sum(p.startswith("cross-") for p in packets) == 17
    assert "cross-aria--aria" in packets
    assert "cross-sybyl--pipp" not in packets
    assert "multi-all-eight-peaks" not in packets
    report = official_set.audit(official)
    requirements = {r["id"]: r for r in report["requirements"]}
    assert requirements["reader/restraints/biosym"]["availability"] == "present"
    assert requirements["reader/restraints/charmm"]["readiness"] == "blocked"
    assert requirements["workflow/replacement-chemical-shifts"]["availability"] == "missing"
    assert requirements["pair/amber/xeasy"]["readiness"] == "blocked"
    assert len(requirements) == len(official_set.load_contract().requirements)
    assert not report["qualification_complete"]
    assert all(r["evidence"]["scientific-preservation"] == "not-evaluated" for r in requirements.values())


def test_stress_suite_retains_original_matrix(tmp_path, monkeypatch):
    out = tmp_path / "stress"
    monkeypatch.setattr(
        "sys.argv",
        ["bmrb-packets", "build", "--suite", "stress", "--out", str(out), "--collected", str(tmp_path / "absent")],
    )
    assert builder.main() == 0
    assert len(list(out.glob("*/packet.json"))) == 144
    assert len(list(out.glob("cross-*/packet.json"))) == 96


def test_client_evidence_requires_current_manifest_and_intact_input(official):
    manifest = official / "restraint-cyana/packet.json"
    record = {"packet": "restraint-cyana", "status": "succeeded", "packet_manifest_sha256": "stale"}
    checks = official / "check-results.json"
    checks.write_text(json.dumps([record]))

    def observed():
        return next(r for r in official_set.audit(official)["requirements"] if r["id"] == "reader/restraints/cyana")

    assert observed()["readiness"] == "not-evaluated"
    record["packet_manifest_sha256"] = hashlib.sha256(manifest.read_bytes()).hexdigest()
    checks.write_text(json.dumps([record]))
    assert observed()["readiness"] == "pass"
    assert not observed()["qualified"]
    source = manifest.parent / json.loads(manifest.read_text())["files"][0]["path"]
    source.write_bytes(b"changed after client check")
    assert observed()["readiness"] == "fail"


def test_blocked_packet_never_starts_execution(official, monkeypatch):
    def unexpected(*args, **kwargs):
        pytest.fail("Topology-blocked packet reached execution")

    monkeypatch.setattr(packet_execution.subprocess, "run", unexpected)
    args = argparse.Namespace(
        out=official,
        only=["cross-amber--xeasy"],
        action="run",
        remote=False,
        limit=None,
        instances=["bmrb_local"],
        stop_on_error=True,
    )
    assert packet_execution.run_packets(args) == 1
    assert json.loads((official / "run-results.json").read_text())[0]["status"] == "blocked"


def test_contract_and_packet_manifest_drift_fail_closed(official):
    path = official / "test-set.json"
    original = path.read_text()
    index = json.loads(original)
    index["scope_sha256"] = "old-scope"
    path.write_text(json.dumps(index))
    with pytest.raises(ValueError, match="different contract"):
        official_set.audit(official)
    path.write_text(original)
    manifest = official / "restraint-cyana/packet.json"
    manifest.write_text(manifest.read_text() + "\n")
    with pytest.raises(ValueError, match="differs from official"):
        official_set.execution_blockers(official, "restraint-cyana")


def test_strict_readiness_fails_for_missing_cases(official, monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["bmrb-corpus-audit", "--out", str(official), "--require-ready"])
    assert official_set.main() == 1
    assert not json.loads(capsys.readouterr().out)["qualification_complete"]


def test_official_build_cannot_drop_matrix_or_variants(tmp_path, monkeypatch):
    monkeypatch.setattr("sys.argv", ["bmrb-packets", "build", "--out", str(tmp_path), "--no-matrix"])
    with pytest.raises(SystemExit, match="2"):
        builder.main()


def test_rebuild_cannot_overwrite_official_evidence(official, monkeypatch):
    marker = official / "test-set.json"
    before = marker.read_bytes()
    monkeypatch.setattr("sys.argv", ["bmrb-packets", "build", "--out", str(official)])
    with pytest.raises(SystemExit, match="2"):
        builder.main()
    assert marker.read_bytes() == before
