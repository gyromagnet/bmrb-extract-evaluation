#!/usr/bin/env python3
"""Offline evidence replays for issues/. No network, Docker, or submissions."""
from __future__ import annotations

import argparse
import json
import re
import shlex
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ISSUES = ROOT / "issues"


def source(path: str) -> Path:
    candidate = (ROOT / path).resolve()
    if not candidate.is_relative_to(ROOT):
        raise ValueError(f"Outside repository: {path}")
    if not candidate.is_file():
        raise FileNotFoundError(candidate)
    return candidate


def loops(path: Path, category: str) -> list[dict[str, str]]:
    """Read simple, single-line STAR/NEF loops; not a general STAR parser."""
    lines = path.read_text(encoding="utf-8").splitlines()
    rows: list[dict[str, str]] = []
    i = 0
    while i < len(lines):
        if lines[i].strip() != "loop_":
            i += 1
            continue
        i += 1
        headers: list[str] = []
        while i < len(lines) and lines[i].strip().startswith("_"):
            headers.append(lines[i].strip().split()[0])
            i += 1
        target = any(h.startswith(f"_{category}.") for h in headers)
        while i < len(lines) and lines[i].strip() != "stop_":
            line = lines[i].strip()
            i += 1
            if not target or not line or line.startswith("#"):
                continue
            values = shlex.split(line, comments=False)
            if len(values) != len(headers):
                raise ValueError(
                    f"{path}: {category} row has {len(values)} values "
                    f"for {len(headers)} columns"
                )
            rows.append(dict(zip(headers, values, strict=True)))
        i += 1
    return rows


def assert_nef_loss(data: dict[str, object]) -> None:
    original = source(str(data["input"]))
    converted = source(str(data["output"]))
    expected = {
        "nef_sequence": 91,
        "nef_chemical_shift": 954,
        "nef_distance_restraint": 1544,
        "nef_dihedral_restraint": 178,
    }
    for category, count in expected.items():
        actual = len(loops(original, category))
        assert actual == count, (category, "input", actual, count)
        observed = len(loops(converted, category))
        wanted = 91 if category == "nef_sequence" else 0
        assert observed == wanted, (category, "output", observed, wanted)
        print(f"{category}: input={actual}, output={observed}")


def run(data: dict[str, object], output: Path | None) -> tuple[str, str]:
    mode = data["mode"]
    if mode == "nef-loss":
        assert_nef_loss(data)
        return "OBSERVED", "The retained hosted output omits all three scientific loops."
    if mode == "false-completion":
        report = json.loads(source(str(data["observation"])).read_text())
        assert report["conversion_status"] == "completed"
        assert report["execution_status"] == "completed"
        converted = source(str(data["output"]))
        for category in ("nef_chemical_shift", "nef_distance_restraint",
                         "nef_dihedral_restraint"):
            assert not loops(converted, category), category
        return "OBSERVED", "Completed status coexists with missing scientific loops."
    if mode == "maxit-dictionary":
        record = json.loads(source(str(data["log"])).read_text())
        message = record["text"]
        assert "Read chemical component dictionary failed" in message
        assert "ndb_tokens.odb" in message
        assert "space_group.odb" in message
        assert "ndb_cif.odb" in message
        return "OBSERVED", "Deployment error recorded; Dockerfile is a mechanism demo only."
    if mode == "entity-id":
        original = loops(source(str(data["input"])), "Atom_chem_shift")
        assert len(original) == 6
        assert all(row["_Atom_chem_shift.Entity_ID"] == "1" for row in original)
        if output is None:
            return "EVIDENCE ONLY", "Original hosted output is not checked in; supply --output."
        converted = loops(output, "Atom_chem_shift")
        ids = [row["_Atom_chem_shift.Entity_ID"] for row in converted]
        assert len(ids) == 6, ids
        assert all(value == "." for value in ids), ids
        return "REPRODUCED", "Six Entity_ID values changed from 1 to missing."
    if mode == "legacy-shift":
        original = source(str(data["input"]))
        assert "_Saveframe_category assigned_chemical_shifts" in original.read_text()
        assert len(loops(original, "Atom_chem_shift")) == 4
        return "EVIDENCE ONLY", "Malformed historical fixture confirmed; hosted root cause unknown."
    if mode == "cyana-unparsed":
        report = json.loads(source(str(data["report"])).read_text())
        assert report["status"] == "Error"
        descriptions = [
            row.get("description", "")
            for error in report["errors"]
            if error.get("type") == "unparsed_data"
            for row in error.get("rows", [])
        ]
        assert any("5 distance restraints" in desc for desc in descriptions)
        assert source(str(data["input"])).stat().st_size > 0
        return "OBSERVED", "Five CYANA restraints reported unparsed; exact rows not isolated."
    if mode == "xplor-wildcards":
        original = source(str(data["input"])).read_text()
        assert re.search(r"\bname\s+[A-Za-z0-9]+\*", original)
        return "SCOPE ONLY", "Native wildcard input exists; parser defect not established."
    if mode == "pipp-warnings":
        assert source(str(data["input"])).stat().st_size > 0
        report = json.loads(source(str(data["log"])).read_text())
        assert "Conflicted peak assignment" in report["text"]
        return "OBSERVED", "Hosted PIPP mapping warnings; not proof of a parser defect."
    if mode == "approval-contract":
        # Deliberately a local model of the documented API contract, not an HTTP test.
        def download(*, completed: bool, approved: bool) -> int:
            return 200 if completed and approved else 409

        assert download(completed=True, approved=False) == 409
        assert download(completed=True, approved=True) == 200
        return "MODELED", "The old client omitted approval; the service behavior is expected."
    if mode == "methyl-author-label":
        original = loops(source(str(data["input"])), "Atom_chem_shift")
        distinct = [
            row for row in original
            if row["_Atom_chem_shift.Atom_ID"] != row["_Atom_chem_shift.Auth_atom_ID"]
        ]
        assert len(original) == 806 and len(distinct) == 58
        if output is None:
            return "EVIDENCE ONLY", "58 distinct author labels in source; supply pre-fix output."
        converted = loops(output, "Atom_chem_shift")
        by_id = {row["_Atom_chem_shift.ID"]: row for row in converted}
        lost = [
            row["_Atom_chem_shift.ID"] for row in distinct
            if row["_Atom_chem_shift.ID"] in by_id
            and by_id[row["_Atom_chem_shift.ID"]].get("_Atom_chem_shift.Auth_atom_ID")
            != row["_Atom_chem_shift.Auth_atom_ID"]
        ]
        if not lost:
            return "NOT REPRODUCED", "No author-label loss at matched observation IDs."
        return "REPRODUCED", f"Changed author labels at {len(lost)} matched IDs."
    if mode == "pending":
        for path in data.get("inputs", []):
            source(str(path))
        return "BLOCKED", str(data["blocker"])
    raise ValueError(f"Unknown mode: {mode}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("issue", help="Issue directory name")
    parser.add_argument("--output", type=Path, help="Actual converter output (where supported)")
    args = parser.parse_args()
    issue = ISSUES / args.issue
    if issue.parent != ISSUES or not issue.is_dir():
        parser.error(f"Unknown issue: {args.issue}")
    data = json.loads((issue / "case.json").read_text())
    try:
        result, explanation = run(data, args.output)
    except (AssertionError, FileNotFoundError, ValueError, KeyError) as exc:
        print(f"FAILED: {args.issue}: {exc}", file=sys.stderr)
        return 1
    print(f"{result}: {args.issue}: {explanation}")
    return 2 if result == "BLOCKED" else 0


if __name__ == "__main__":
    raise SystemExit(main())
