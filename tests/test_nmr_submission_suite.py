"""Offline regression tests for build_nmr_submission_suite.py (stdlib only)."""

from __future__ import annotations

import argparse
import json
import pathlib
import tempfile
import unittest
from unittest.mock import patch

import pytest

from bmrb_extract_evaluation import build_nmr_submission_suite as suite
from bmrb_extract_evaluation import packet_execution


@pytest.mark.medium
class PacketSuiteTests(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.addCleanup(self.td.cleanup)
        self.root = pathlib.Path(self.td.name)
        self.evaluation = self.root / "evaluation"
        self.out = self.root / "output"
        self.evaluation.mkdir()
        for f in (*suite.R, *suite.P, *suite.ALTERNATE_RESTRAINTS, *suite.ALTERNATE_PEAKS):
            p = self.evaluation / "test_files/synthetic/positive" / f.source
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("Controlled test only\n" + "\n".join(f.markers) + "\n")
        for relative in (
            "restraints/bare/headerless_ambiguous_table.txt",
            "peaks/xml/malformed_xml.xml",
        ):
            p = self.evaluation / "test_files/synthetic/negative" / relative
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("deliberately invalid\n")

    def test_all_named_categories_and_cross_product(self):
        packets = suite.synth_packets(self.evaluation, self.out, matrix=True, variants=True)
        assert len(suite.R) == 12
        assert len(suite.P) == 8
        assert sum(p["category"] == "restraint-peak-pair" for p in packets) == 96
        assert len(packets) == 139
        assert all(p["self_contained"] and p["intake_structure_checked"] for p in packets)
        assert all(p["server_validation"] == "not attempted" for p in packets)

    def test_same_reference_shifts_and_model_across_pairings(self):
        packets = suite.synth_packets(self.evaluation, self.out, matrix=True, variants=False)
        for p in packets:
            support = {r["purpose"]: r for r in p["files"] if r["purpose"] in {"coordinates", "chemical_shifts"}}
            for role in ("coordinates", "chemical_shifts"):
                observed = self.out / p["packet_id"] / support[role]["path"]
                assert suite.sha256(observed) == support[role]["sha256"]
        a = self.out / "cross-cyana--xeasy" / "files"
        b = self.out / "cross-rosetta--pipp" / "files"
        assert (a / "00_reference_model.cif").read_bytes() == (b / "00_reference_model.cif").read_bytes()
        assert (a / "01_reference_shifts.str").read_bytes() == (b / "01_reference_shifts.str").read_bytes()

    def test_shift_positions_match_peak_reference(self):
        cif, atoms = suite.make_reference_model()
        shift = suite.make_reference_shifts(atoms)
        assert "ALA A" in cif
        assert "GLY A" in cif
        assert "LEU A" in cif
        assert "VAL A" in cif
        assert "A 1" in cif
        assert "8.120" in shift
        assert "120.400" in shift
        assert "4.210" in shift
        assert "7.980" in shift
        assert "118.200" in shift

    def test_missing_or_modified_fixtures_never_claim_valid(self):
        specimen = suite.R[1]
        path = self.evaluation / "test_files/synthetic/positive" / specimen.source
        path.write_text("unrelated file")
        result = suite.synth_packets(self.evaluation, self.out, matrix=False, variants=False)
        item = next(x for x in result if x["packet_id"] == "restraint-cyana")
        assert not item["intake_structure_checked"]
        assert any("marker absent" in x for x in item["limitations"])
        path.unlink()
        result = suite.synth_packets(self.evaluation, self.out, matrix=False, variants=False)
        item = next(x for x in result if x["packet_id"] == "restraint-cyana")
        assert not item["self_contained"]
        assert not item["intake_structure_checked"]

    def test_previously_collected_provenance_hash_enforced(self):
        collected = self.root / "collected" / "6R28-original"
        collected.mkdir(parents=True)
        (collected / "model.cif").write_text("data_example\n")
        digest = suite.sha256(collected / "model.cif")
        (collected / "packet.json").write_text(
            json.dumps({
                "packet_id": "6R28-original",
                "files": [
                    {
                        "name": "model.cif",
                        "status": "present",
                        "purpose": "coordinates",
                        "upload_code": "co-cif",
                        "sha256": digest,
                    }
                ],
            })
        )
        records = suite.collected_packets(collected.parent, self.out)
        assert len(records) == 1
        assert not records[0]["intake_structure_checked"]
        (collected / "model.cif").write_text("changed")
        with pytest.raises(ValueError, match="Changed collected source"):
            suite.collected_packets(collected.parent, self.out)

    def test_duplicate_collected_filename_rejected_with_repair_instructions(self):
        collected = self.root / "collected" / "1VII"
        collected.mkdir(parents=True)
        (collected / "1VII.cif").write_text("second file overwrote first\n")
        (collected / "packet.json").write_text(
            json.dumps({
                "packet_id": "1VII",
                "files": [
                    {"name": "1VII.cif", "status": "present", "sha256": "aaa"},
                    {"name": "1VII.cif", "status": "present", "sha256": "bbb"},
                ],
            })
        )
        with pytest.raises(ValueError, match="duplicate destination filenames"):
            suite.collected_packets(collected.parent, self.out)

    def test_remote_authorization_explicit(self):
        args = argparse.Namespace(
            out=self.out,
            action="run",
            remote=True,
            only=None,
            limit=None,
            instances=None,
            stop_on_error=False,
        )
        with patch.dict("os.environ", {"BMRB_EXTRACT_ALLOW_REMOTE": ""}), pytest.raises(SystemExit):
            suite.run_packets(args)

    def test_runner_constructs_explicit_bundle_without_remote(self):
        suite.synth_packets(self.evaluation, self.out, matrix=False, variants=False)
        args = argparse.Namespace(
            out=self.out,
            action="check",
            remote=False,
            only=["restraint-cyana"],
            limit=None,
            instances=None,
            stop_on_error=False,
        )
        captured = []

        def fake_run(cmd, *, check=False):
            captured.append(cmd)
            return type("Completed", (), {"returncode": 0})()

        with patch.object(packet_execution.subprocess, "run", side_effect=fake_run):
            assert suite.run_packets(args) == 0
        assert len(captured) == 1
        cmd = captured[0]
        assert "--dry-run" in cmd
        assert "--remote" not in cmd
        assert "--file" in cmd
        assert "--target" in cmd
        assert "onedep" in cmd
        assert cmd.count("--file") == 3
        assert any("restraints:nm-res-cya=" in s for s in cmd)


if __name__ == "__main__":
    unittest.main()
