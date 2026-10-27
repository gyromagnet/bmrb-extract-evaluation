"""Offline collection regression tests (no network requests)."""

from __future__ import annotations

import hashlib
import json
import pathlib
import sys
import tempfile
import unittest
from unittest.mock import patch

import pytest

from bmrb_extract_evaluation import collect_bmrb_packets as collector


@pytest.mark.medium
class CollectBMRBPacketsTests(unittest.TestCase):
    def test_1vii_old_colliding_manifest_repairs_without_losing_provenance(self):
        with tempfile.TemporaryDirectory() as temp:
            root = pathlib.Path(temp)
            eval_file = root / "evaluation/test_files/scraped/coordinates/mmcif/1VII.cif"
            eval_file.parent.mkdir(parents=True)
            eval_file.write_bytes(b"evaluation coordinates\n")
            packet_dir = root / "output/1VII"
            packet_dir.mkdir(parents=True)
            (packet_dir / "1VII.cif").write_bytes(eval_file.read_bytes())
            remote = b"RCSB original coordinates\n"
            old = {
                "files": [
                    {"name": "1VII.cif", "status": "present", "sha256": hashlib.sha256(remote).hexdigest()},
                    {
                        "name": "1VII.cif",
                        "status": "present",
                        "sha256": hashlib.sha256(eval_file.read_bytes()).hexdigest(),
                    },
                ]
            }
            (packet_dir / "packet.json").write_text(json.dumps(old))
            urls = []

            def fake_download(url, dest):
                urls.append(url)
                dest.write_bytes(remote)

            with (
                patch.object(collector, "download", side_effect=fake_download),
                patch.object(
                    sys,
                    "argv",
                    [
                        "collect_bmrb_packets.py",
                        "--only",
                        "1VII",
                        "--evaluation-root",
                        str(root / "evaluation"),
                        "--out",
                        str(root / "output"),
                    ],
                ),
            ):
                collector.main()
            assert len(urls) == 1
            assert (packet_dir / "1VII.cif").read_bytes() == remote
            assert (packet_dir / "1VII_evaluation.cif").read_bytes() == eval_file.read_bytes()
            result = json.loads((packet_dir / "packet.json").read_text())
            assert len(result["files"]) == 2
            assert {x["name"] for x in result["files"]} == {"1VII.cif", "1VII_evaluation.cif"}
            for row in result["files"]:
                assert collector.sha(packet_dir / row["name"]) == row["sha256"]
            assert json.loads((root / "output/collection-errors.json").read_text()) == []

    def test_duplicate_destination_is_rejected_before_download(self):
        with tempfile.TemporaryDirectory() as temp:
            packet = {
                "target": "onedep",
                "assessment": "test",
                "files": [
                    collector.spec("duplicated.dat", url="https://example.com/a"),
                    collector.spec("duplicated.dat", url="https://example.com/b"),
                ],
            }
            with (
                patch.dict(collector.packets, {"dup-packet": packet}, clear=True),
                patch.object(
                    sys, "argv", ["collector", "--only", "dup-packet", "--out", str(pathlib.Path(temp) / "out")]
                ),
                patch.object(collector, "download") as download,
            ):
                with pytest.raises(ValueError, match="duplicate destination filenames"):
                    collector.main()
                download.assert_not_called()


if __name__ == "__main__":
    unittest.main()
