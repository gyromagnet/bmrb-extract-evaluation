"""Execute verified self-contained packets through the evaluation client."""

from __future__ import annotations

import hashlib
import json
import os
import shlex
import subprocess
import sys
from typing import TYPE_CHECKING

from bmrb_extract_evaluation.official_set import execution_blockers

if TYPE_CHECKING:
    import argparse
    from pathlib import Path


def _selected_packets(args: argparse.Namespace, out: Path) -> list[Path]:
    specs = sorted(out.glob("*/packet.json"))
    if args.only:
        chosen = set(args.only)
        specs = [f for f in specs if f.parent.name in chosen]
        absent = chosen - {f.parent.name for f in specs}
        if absent:
            raise SystemExit("Unknown packet IDs: " + ", ".join(sorted(absent)))
    if args.limit:
        specs = specs[: args.limit]
    return specs


def _packet_command(args: argparse.Namespace, out: Path, path: Path, meta: dict, items: list[dict]) -> list[str]:
    for row in items:
        source = (path.parent / row["path"]).resolve()
        if not source.is_relative_to(path.parent.resolve()):
            msg = "Packet input escapes its directory"
            raise ValueError(msg)
        payload = source.read_bytes()
        if hashlib.sha256(payload).hexdigest() != row["sha256"] or len(payload) != row["size"]:
            msg = "Packet input checksum or size mismatch"
            raise ValueError(msg)
    argv = [sys.executable, "-m", "bmrb_extract_evaluation.corpus_evidence"]
    for row in items:
        spec = f"{row['purpose']}:{row['upload_code']}={path.parent / row['path']}"
        argv.extend(["--file", spec])
    argv += ["--target", meta["target_depsys"]]
    if args.action == "check":
        argv.append("--dry-run")
    else:
        argv += ["--out", str(out / "evidence" / path.parent.name), "--progress-json"]
        if args.remote:
            argv.append("--remote")
        if args.instances:
            argv += ["--instances", *args.instances]
    return argv


def run_packets(args: argparse.Namespace) -> int:
    out = args.out.resolve()
    if args.action == "run" and args.remote and os.environ.get("BMRB_EXTRACT_ALLOW_REMOTE") != "1":
        msg = "Remote submission requires BMRB_EXTRACT_ALLOW_REMOTE=1"
        raise SystemExit(msg)
    specs = _selected_packets(args, out)
    if not specs:
        msg = "No packet manifests selected"
        raise ValueError(msg)
    code = 0
    summary = []
    for index, path in enumerate(specs, 1):
        blockers = execution_blockers(out, path.parent.name)
        if blockers and args.action == "run":
            print(f"{path.parent.name}: BLOCKED: {', '.join(blockers)}", flush=True)
            summary.append({"packet": path.parent.name, "status": "blocked", "reason": ", ".join(blockers)})
            code = 1
            continue
        meta = json.loads(path.read_text())
        if not meta["self_contained"] or not meta["intake_structure_checked"]:
            print(
                f"[{index}/{len(specs)}] {path.parent.name}: SKIP (packet incomplete or source checks failed)",
                flush=True,
            )
            summary.append({"packet": path.parent.name, "status": "skipped", "reason": "incomplete_or_unchecked"})
            code = 1
            continue
        items = [
            r
            for r in meta["files"]
            if r.get("path")
            and r["purpose"] in {"coordinates", "chemical_shifts", "restraints", "peaks", "topology", "nef", "nmr_star"}
        ]
        if not items or (
            meta["target_depsys"] == "onedep"
            and not any(x["purpose"] in {"restraints", "nmr_star", "nef"} for x in items)
        ):
            print(f"[{index}/{len(specs)}] {path.parent.name}: SKIP (no complete submission)", flush=True)
            summary.append({"packet": path.parent.name, "status": "skipped", "reason": "no_submission_pathway"})
            code = 1
            continue
        argv = _packet_command(args, out, path, meta, items)
        print(f"[{index}/{len(specs)}] {path.parent.name}: {shlex.join(argv)}", flush=True)
        completed = subprocess.run(argv, check=False)
        state = "succeeded" if completed.returncode == 0 else "failed"
        summary.append({
            "packet": path.parent.name,
            "status": state,
            "exit_code": completed.returncode,
            "packet_manifest_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        })
        print(f"  {state} (exit={completed.returncode})", flush=True)
        if completed.returncode:
            code = 1
            if args.stop_on_error:
                break
    (out / ("check-results.json" if args.action == "check" else "run-results.json")).write_text(
        json.dumps(summary, indent=2) + "\n"
    )
    return code
