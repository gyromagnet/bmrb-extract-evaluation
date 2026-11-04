"""A bounded local-only experimental matrix: exact sources, valid target, no implicit runs."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import pytest

from bmrb_extract_evaluation.corpus_submission import Submission
from bmrb_extract_evaluation.staged_matrix import (
    build_matrix,
    main,
    materialize_case_packets,
    run_local_case,
)

pytestmark = pytest.mark.medium


@pytest.fixture
def synthetic_packet(tmp_path: Path) -> Path:
    packet = tmp_path / "packet"
    packet.mkdir()
    entries = [
        ("coordinates", "co-cif", "model.cif"),
        ("chemical_shifts", "nm-shi", "shifts.str"),
        ("restraints", "nm-res-cns", "distance.tbl"),
        ("peaks", "nm-pea-any", "peaks.tab"),
    ]
    files = []
    for index, (purpose, code, name) in enumerate(entries):
        payload = f"source-record-{index}\n".encode()
        (packet / name).write_bytes(payload)
        files.append({
            "path": name,
            "purpose": purpose,
            "upload_code": code,
            "sha256": hashlib.sha256(payload).hexdigest(),
            "size": len(payload),
        })
    (packet / "packet.json").write_text(
        json.dumps({
            "packet_id": "matrix-test",
            "target_depsys": "onedep",
            "files": files,
        }), encoding="utf-8",
    )
    return packet


def test_linear_stages_isolate_each_added_file(synthetic_packet: Path) -> None:
    rows = build_matrix(synthetic_packet)["experiments"]
    assert [row["phase"] for row in rows] == [
        "individual", "individual", "correlation", "addition", "addition", "synthesis"
    ]
    assert [[entry["name"] for entry in row["files"]] for row in rows] == [
        ["model.cif"],
        ["shifts.str"],
        ["model.cif", "shifts.str"],
        ["model.cif", "shifts.str", "distance.tbl"],
        ["model.cif", "shifts.str", "peaks.tab"],
        ["model.cif", "shifts.str", "distance.tbl", "peaks.tab"],
    ]
    assert [row["parent"] for row in rows[3:]] == ["e03", "e03", "e03"]
    assert rows[1]["target"] == "bmrbdep"
    assert all(row["scientific_verdict"] == "not_assessed" for row in rows)


def test_matrix_does_not_infer_unknown_science_from_negative_source(synthetic_packet: Path) -> None:
    rows = build_matrix(synthetic_packet)
    assert rows["remote_submissions_permitted"] is False
    assert len(rows["experiments"]) == 6
    assert rows["unverified"]
    assert all("--remote" not in row["argv"] for row in rows["experiments"])



def test_ambiguous_coordinate_baseline_is_recorded_as_skipped(
    synthetic_packet: Path,
) -> None:
    path = synthetic_packet / "second.cif"
    payload = b"second-coordinate-model\n"
    path.write_bytes(payload)
    manifest_path = synthetic_packet / "packet.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["files"].append({
        "path": path.name,
        "purpose": "coordinates",
        "upload_code": "co-cif",
        "sha256": hashlib.sha256(payload).hexdigest(),
        "size": len(payload),
    })
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    matrix = build_matrix(synthetic_packet)
    assert any("Multiple coordinate inputs" in row["reason"] for row in matrix["skipped"])
    assert all(row["target"] == "bmrbdep" for row in matrix["experiments"])


def test_input_hash_mismatch_refuses_planning(synthetic_packet: Path) -> None:
    (synthetic_packet / "distance.tbl").write_text("tampered", encoding="utf-8")
    with pytest.raises(ValueError, match="source integrity failed"):
        build_matrix(synthetic_packet)



def test_materialized_case_manifest_is_subset_and_hash_preserved(
    synthetic_packet: Path,
    tmp_path: Path,
) -> None:
    matrix = build_matrix(synthetic_packet)
    materialize_case_packets(synthetic_packet, matrix, tmp_path)
    case_root = tmp_path / "packets" / "e05"
    manifest = json.loads((case_root / "packet.json").read_text(encoding="utf-8"))
    assert [item["purpose"] for item in manifest["files"]] == [
        "coordinates", "chemical_shifts", "peaks"
    ]
    assert manifest["parent_packet_manifest_sha256"] == matrix["manifest_sha256"]
    for item in manifest["files"]:
        assert hashlib.sha256((case_root / item["path"]).read_bytes()).hexdigest() == item["sha256"]


def test_bare_planning_cli_never_executes(
    synthetic_packet: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    out = tmp_path / "results"
    monkeypatch.setattr(sys, "argv", [
        "staged_matrix", "--packet", str(synthetic_packet), "--out", str(out)
    ])
    monkeypatch.setattr(
        "bmrb_extract_evaluation.staged_matrix.run_local_case",
        lambda *_a, **_k: pytest.fail("Planning must never run the converter"),
    )
    assert main() == 0
    matrix = json.loads((out / "matrix.json").read_text())
    assert len(matrix["experiments"]) == 6
    assert (out / "packets" / "e06" / "packet.json").is_file()


def test_execute_needs_explicit_case_and_permission(
    synthetic_packet: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(sys, "argv", [
        "staged_matrix", "--packet", str(synthetic_packet), "--out", str(tmp_path),
        "--execute",
    ])
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 2


def test_local_runner_never_selects_remote_instance(
    synthetic_packet: Path,
    tmp_path: Path,
) -> None:
    row = build_matrix(synthetic_packet)["experiments"][0]
    with pytest.raises(ValueError, match="Unknown local instance"):
        run_local_case(synthetic_packet, row, tmp_path, instance="pdbj_hosted")


def test_local_runner_retains_manifest_exactly(
    synthetic_packet: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from bmrb_extract_evaluation import corpus_explicit

    row = build_matrix(synthetic_packet)["experiments"][4]
    observed: dict[str, Any] = {}

    def fake_collect(submission: Submission, **kwargs: object) -> dict:
        observed["submission"] = submission.record()
        observed.update(kwargs)
        return {"status": "completed", "attempt_id": "controlled-test"}

    monkeypatch.setattr(corpus_explicit, "collect", fake_collect)
    outcome = run_local_case(synthetic_packet, row, tmp_path, instance="pdbj_local")
    assert outcome["status"] == "completed"
    assert observed["submission"] == row["submission"]
    assert observed["remote"] is False
    assert observed["instances"] == ("pdbj_local",)
    assert observed["skip_local"] is False
