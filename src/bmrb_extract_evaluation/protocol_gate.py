"""Offline qualification gates for effective browser/CLI submission evidence.

Metadata parity is distinct from byte-level submission parity. Never treat
missing evidence as a match. No network requests or hosted submissions.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

_PROCESS_ACCEPTED = 202
_BYTE_GAP = re.compile(r"^upload_[1-9][0-9]*\.(?:sha256|size)$")


def assess(report: dict, *, tier: str = "metadata") -> dict:
    """Assess an existing protocol comparison report for one explicit tier."""
    if tier not in {"metadata", "bytes"}:
        msg = "tier must be metadata or bytes"
        raise ValueError(msg)
    differences = report.get("differences")
    unknown = report.get("unverified")
    uploads = report.get("uploads")
    process = report.get("process")
    target = report.get("target_depsys")
    if (
        not isinstance(differences, list)
        or not isinstance(unknown, list)
        or not isinstance(uploads, dict)
        or not isinstance(process, dict)
        or not isinstance(target, dict)
    ):
        return {"tier": tier, "status": "inconclusive", "reason": "incomplete_report"}

    browser = uploads.get("browser")
    cli = uploads.get("cli")
    if not isinstance(browser, list) or not isinstance(cli, list) or not browser or len(browser) != len(cli):
        return {"tier": tier, "status": "inconclusive", "reason": "upload_inventory_missing_or_unbalanced"}
    if differences:
        return {"tier": tier, "status": "failed", "reason": "semantic_differences", "count": len(differences)}
    if target.get("browser") is None or target.get("cli") is None or target["browser"] != target["cli"]:
        return {"tier": tier, "status": "inconclusive", "reason": "target_unverified"}

    for side in ("browser", "cli"):
        p = process.get(side)
        if not isinstance(p, dict) or p.get("count") != 1 or p.get("http_status") != _PROCESS_ACCEPTED:
            return {"tier": tier, "status": "inconclusive", "reason": "processing_not_confirmed"}

    for left, right in zip(browser, cli, strict=True):
        if not isinstance(left, dict) or not isinstance(right, dict):
            return {"tier": tier, "status": "inconclusive", "reason": "malformed_upload"}
        if left.get("ordinal") != right.get("ordinal") or not left.get("file_type") or left["file_type"] != right.get("file_type"):
            return {"tier": tier, "status": "inconclusive", "reason": "file_assignment_unverified"}

    unexpected = [item for item in unknown if not isinstance(item, str) or _BYTE_GAP.fullmatch(item) is None]
    if unexpected:
        return {"tier": tier, "status": "inconclusive", "reason": "unresolved_nonbyte_evidence"}
    if tier == "bytes" and unknown:
        return {"tier": tier, "status": "inconclusive", "reason": "upload_bytes_unverified"}
    if tier == "bytes":
        for left, right in zip(browser, cli, strict=True):
            for key in ("sha256", "size"):
                if left.get(key) is None or left.get(key) != right.get(key):
                    return {"tier": tier, "status": "inconclusive", "reason": "upload_bytes_unverified"}
    return {"tier": tier, "status": "passed",
            "scope": "effective_metadata" if tier == "metadata" else "effective_submission",
            "uploads_checked": len(browser)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("comparison", type=Path)
    parser.add_argument("--tier", choices=("metadata", "bytes"), default="metadata")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = assess(json.loads(args.comparison.read_text(encoding="utf-8")), tier=args.tier)
    rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return {"passed": 0, "failed": 1, "inconclusive": 2}[result["status"]]


if __name__ == "__main__":
    raise SystemExit(main())
