"""Create a single-variable trial for missing STAR Sf_framecode diagnostics.

Does not mutate the official packet or its manifest. Run conversion only with
--run, using the configured local image and bmrb_local; never hosted targets.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


def make_trial(source: Path, target: Path) -> bool:
    content = source.read_text(encoding="utf-8")
    if "_Assigned_chem_shift_list.Sf_framecode" in content:
        changed = False
        result = content
    else:
        line = "_Assigned_chem_shift_list.ID 1\n"
        if content.count(line) != 1:
            msg = "Expected exactly one assigned-chemical-shift list ID declaration"
            raise ValueError(msg)
        result = content.replace(line, "_Assigned_chem_shift_list.Sf_framecode assigned_chemical_shifts\n" + line, 1)
        changed = True
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(result, encoding="utf-8")
    return changed


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, default=Path.cwd())
    p.add_argument("--packet", default="analysis/official-packets/peak-xeasy")
    p.add_argument("--out", default="analysis/sf-framecode-trial")
    p.add_argument("--run", action="store_true", help="Submit trial only to bmrb_local")
    args = p.parse_args()
    repo = args.repo.resolve()
    packet = (repo / args.packet).resolve()
    out = (repo / args.out).resolve()
    data = json.loads((packet / "packet.json").read_text())
    shifts = [x for x in data["files"] if x.get("purpose") == "chemical_shifts"]
    if len(shifts) != 1:
        msg = "Expected exactly one chemical-shift source"
        raise ValueError(msg)
    source = packet / shifts[0]["path"]
    trial = out / "shifts_with_sf_framecode.str"
    make_trial(source, trial)
    print(f"Created controlled shift variant: {trial}")
    if not args.run:
        return 0
    specs = []
    for row in data["files"]:
        if row.get("path") and row.get("purpose") in {"coordinates", "chemical_shifts", "restraints", "peaks"}:
            path = trial if row["purpose"] == "chemical_shifts" else packet / row["path"]
            specs.extend(["--file", f"{row['purpose']}:{row['upload_code']}={path}"])
    argv = [
        sys.executable,
        "-m",
        "bmrb_extract_evaluation.corpus_evidence",
        *specs,
        "--target",
        "onedep",
        "--out",
        str(out / "evidence"),
        "--instances",
        "bmrb_local",
        "--progress-json",
    ]
    return subprocess.run(argv, cwd=repo, check=False).returncode


if __name__ == "__main__":
    raise SystemExit(main())
