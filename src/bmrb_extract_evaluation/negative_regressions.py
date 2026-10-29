"""Run the original malformed XEASY input as a *negative* local regression.

No hosted submissions. The probe passes only if conversion reaches validation,
reports peak-data errors, and does not throw an exception.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

EXPECTED_ERRORS = 3


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--packet", default="analysis/official-packets/peak-xeasy")
    parser.add_argument("--out", default="analysis/negative-xeasy-evidence")
    args = parser.parse_args()
    repo = args.repo.resolve()
    packet = (repo / args.packet).resolve()
    negative = repo / "test_files/synthetic/negative/peaks/xeasy/noesy_missing_assignments.peaks"
    manifest = json.loads((packet / "packet.json").read_text())
    argv = [sys.executable, "-m", "bmrb_extract_evaluation.corpus_evidence"]
    selected = []
    for row in manifest["files"]:
        if row.get("purpose") == "peaks":
            continue
        if row.get("path") and row.get("purpose") in {"coordinates", "chemical_shifts", "restraints"}:
            selected.append(f"{row['purpose']}:{row['upload_code']}={packet / row['path']}")
    if not negative.is_file():
        msg = f"Missing preserved negative XEASY fixture: {negative}"
        raise SystemExit(msg)
    if len(selected) < EXPECTED_ERRORS:
        msg = "Expected coordinates, chemical shifts, and restraints in positive XEASY packet"
        raise SystemExit(msg)
    selected.append(f"peaks:nm-pea-any={negative}")
    for path in selected:
        argv.extend(["--file", path])
    evidence = (repo / args.out).resolve()
    argv.extend(["--target", "onedep", "--out", str(evidence), "--instances", "bmrb_local", "--progress-json"])
    print("Running negative test against bmrb_local only", flush=True)
    proc = subprocess.run(argv, cwd=repo, check=False)
    return _check_negative(evidence, proc.returncode)


def _check_negative(evidence: Path, returncode: int) -> int:
    ledger = evidence / "runs.jsonl"
    if not ledger.is_file():
        msg = f"FAIL: no attempt ledger; runner exit {returncode}"
        raise SystemExit(msg)
    runs = [json.loads(line) for line in ledger.read_text().splitlines() if line.strip()]
    if not runs:
        msg = "FAIL: empty attempt ledger"
        raise SystemExit(msg)
    run = runs[-1]
    observation = run["observations"]["bmrb_local"]
    attempt_root = (evidence / "attempts").resolve()
    latest = (attempt_root / run["attempt_id"] / "status.jsonl").resolve()
    if not latest.is_relative_to(attempt_root):
        msg = "FAIL: unsafe recorded attempt identity"
        raise SystemExit(msg)
    events = [json.loads(x) for x in latest.read_text().splitlines() if x.strip()]
    checks = [e for e in events if e.get("instance") == "bmrb_local" and e.get("stage") == "validation"]
    conversions = [e for e in events if e.get("instance") == "bmrb_local" and e.get("stage") == "conversion.nmr"]
    failures = [e for e in events if e.get("instance") == "bmrb_local" and e.get("state") == "failed"]
    diagnostics = [e.get("detail", "") for e in events if e.get("stage") == "driver.diagnostic"]
    expected = ("missing data", "neither peak height nor peak volume")
    good = (
        bool(checks)
        and checks[-1].get("state") == "warning"
        and observation.get("validation_status") == "warning"
        and observation.get("validation_errors") == EXPECTED_ERRORS
        and bool(conversions)
        and conversions[-1].get("state") == "completed"
        and not failures
        and sum(all(x in msg.casefold() for x in expected) for msg in diagnostics) == EXPECTED_ERRORS
    )
    # Diagnostic wording in upstream varies; retain enough context for triage.
    print(
        json.dumps(
            {
                "negative_test_passed": good,
                "runner_exit_code": returncode,
                "validation": checks[-1] if checks else None,
                "conversion": conversions[-1] if conversions else None,
                "diagnostics": diagnostics,
            },
            indent=2,
        )
    )
    return 0 if good else 1


if __name__ == "__main__":
    raise SystemExit(main())
