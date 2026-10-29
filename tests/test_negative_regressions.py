"""Negative probes must use the current attempt and exact native error count."""

from __future__ import annotations

import json
import os
from typing import TYPE_CHECKING

import pytest

from bmrb_extract_evaluation.negative_regressions import _check_negative

if TYPE_CHECKING:
    from pathlib import Path


def _attempt(root: Path, attempt: str, errors: int) -> dict:
    path = root / "attempts" / attempt / "status.jsonl"
    path.parent.mkdir(parents=True)
    events = [
        {"instance": "bmrb_local", "stage": "validation", "state": "warning", "detail": f"errors={errors}"},
        {"instance": "bmrb_local", "stage": "conversion.nmr", "state": "completed"},
        *[
            {
                "instance": "bmrb_local",
                "stage": "driver.diagnostic",
                "detail": "Missing data: neither peak height nor peak volume",
            }
            for _ in range(3)
        ],
    ]
    path.write_text("".join(json.dumps(event) + "\n" for event in events))
    return {
        "attempt_id": attempt,
        "observations": {"bmrb_local": {"validation_status": "warning", "validation_errors": errors}},
    }


@pytest.mark.small
@pytest.mark.parametrize(("current_errors", "expected"), [(3, 0), (30, 1)])
def test_negative_uses_ledger_order_and_exact_count(tmp_path: Path, current_errors: int, expected: int) -> None:
    old = _attempt(tmp_path, "old", 3)
    current = _attempt(tmp_path, "current", current_errors)
    os.utime(tmp_path / "attempts/old/status.jsonl", (2000000000, 2000000000))
    (tmp_path / "runs.jsonl").write_text(json.dumps(old) + "\n" + json.dumps(current) + "\n")
    assert _check_negative(tmp_path, 0) == expected
