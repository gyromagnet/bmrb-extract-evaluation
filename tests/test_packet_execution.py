"""Verify packet integrity before any conversion or hosted execution."""

from __future__ import annotations

import argparse
import hashlib
import json

import pytest

from bmrb_extract_evaluation.packet_execution import run_packets


@pytest.mark.medium
@pytest.mark.parametrize("corruption", ["bytes", "size", "escape"])
def test_modified_packet_never_starts_client(tmp_path, monkeypatch, corruption):
    packet = tmp_path / "case"
    packet.mkdir()
    source = packet / "shifts.str"
    source.write_bytes(b"data_example\n")
    row = {
        "purpose": "nmr_star",
        "upload_code": "nm-uni-str",
        "path": source.name,
        "sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "size": source.stat().st_size,
    }
    if corruption == "bytes":
        source.write_bytes(b"tampered")
    elif corruption == "size":
        row["size"] = 0
    else:
        row["path"] = "../outside.str"
    (packet / "packet.json").write_text(
        json.dumps({
            "self_contained": True,
            "intake_structure_checked": True,
            "target_depsys": "bmrbdep",
            "files": [row],
        })
    )

    def forbidden(*args, **kwargs):
        pytest.fail("Invalid packet reached the execution client")

    monkeypatch.setattr("bmrb_extract_evaluation.packet_execution.subprocess.run", forbidden)
    args = argparse.Namespace(
        out=tmp_path, action="check", remote=False, only=None, limit=None, instances=None, stop_on_error=False
    )
    with pytest.raises(ValueError, match=r"checksum|escapes"):
        run_packets(args)


@pytest.mark.medium
@pytest.mark.parametrize("action", ["check", "run"])
@pytest.mark.parametrize("failure", ["incomplete", "unchecked", "no_inputs", "no_onedep_restraints"])
def test_skipped_packet_is_an_unsuccessful_check(tmp_path, monkeypatch, action, failure):
    packet = tmp_path / "case"
    packet.mkdir()
    source = packet / "shifts.str"
    source.write_text("data_example\n")
    manifest = {
        "self_contained": failure != "incomplete",
        "intake_structure_checked": failure != "unchecked",
        "target_depsys": "onedep",
        "files": []
        if failure == "no_inputs"
        else [
            {
                "purpose": "chemical_shifts",
                "upload_code": "nm-shi",
                "path": source.name,
                "sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
                "size": source.stat().st_size,
            }
        ],
    }
    (packet / "packet.json").write_text(json.dumps(manifest))

    def forbidden(*args, **kwargs):
        pytest.fail("Incomplete submission reached the execution client")

    monkeypatch.setattr("bmrb_extract_evaluation.packet_execution.subprocess.run", forbidden)
    args = argparse.Namespace(
        out=tmp_path, action=action, remote=False, only=None, limit=None, instances=None, stop_on_error=False
    )
    assert run_packets(args) == 1
    result = json.loads((tmp_path / ("check-results.json" if action == "check" else "run-results.json")).read_text())
    assert result[0]["status"] == "skipped"


@pytest.mark.medium
def test_empty_packet_selection_is_not_success(tmp_path):
    args = argparse.Namespace(
        out=tmp_path, action="check", remote=False, only=None, limit=None, instances=None, stop_on_error=False
    )
    with pytest.raises(ValueError, match="No packet manifests"):
        run_packets(args)
