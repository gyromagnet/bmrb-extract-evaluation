"""Offline regression tests for issue evidence replays (no network or Docker)."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
REPRODUCE = ROOT / "issues" / "reproduce.py"


@pytest.mark.medium
@pytest.mark.parametrize(
    ("slug", "expected"),
    [
        ("nef-content-loss", "OBSERVED"),
        ("completion-without-preservation", "OBSERVED"),
        ("maxit-dictionary-access", "OBSERVED"),
        ("shift-entity-id-loss", "EVIDENCE ONLY"),
        ("legacy-missing-shift-loop", "EVIDENCE ONLY"),
        ("cyana-unparsed-restraints", "OBSERVED"),
        ("xplor-wildcard-dialect", "SCOPE ONLY"),
        ("pipp-peak-mapping", "OBSERVED"),
        ("approval-required-http-409", "MODELED"),
        ("methyl-author-label-loss", "EVIDENCE ONLY"),
    ],
)
def test_offline_replay(slug: str, expected: str) -> None:
    """Each retained observation has a runnable, non-network evidence check."""
    result = subprocess.run(
        [sys.executable, str(REPRODUCE), slug],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines()[-1].startswith(expected), result.stdout


@pytest.mark.medium
def test_unavailable_historical_runtime_is_not_claimed_reproduced() -> None:
    """A missing pre-fix image is reported as blocked rather than simulated."""
    result = subprocess.run(
        [sys.executable, str(REPRODUCE), "experiment-method-uninitialized"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 2, result.stderr
    assert "BLOCKED" in result.stdout
