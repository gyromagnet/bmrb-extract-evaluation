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


def _report_fields(report: dict) -> tuple | None:
    """Return required report components, or signal missing structure."""
    fields = (
        ("differences", list),
        ("unverified", list),
        ("uploads", dict),
        ("process", dict),
        ("target_depsys", dict),
    )
    if any(not isinstance(report.get(name), kind) for name, kind in fields):
        return None
    return tuple(report[name] for name, _kind in fields)


def _upload_reason(uploads: dict) -> str | None:
    browser = uploads.get("browser")
    cli = uploads.get("cli")
    if not isinstance(browser, list) or not isinstance(cli, list) or not browser or len(browser) != len(cli):
        return "upload_inventory_missing_or_unbalanced"
    for left, right in zip(browser, cli, strict=True):
        if not isinstance(left, dict) or not isinstance(right, dict):
            return "malformed_upload"
        if (
            left.get("ordinal") != right.get("ordinal")
            or not left.get("file_type")
            or left["file_type"] != right.get("file_type")
        ):
            return "file_assignment_unverified"
    return None


def _processing_confirmed(process: dict) -> bool:
    """Require exactly one accepted processing request on both sides."""
    return all(
        isinstance(item := process.get(side), dict)
        and item.get("submitted") is True
        and item.get("count") == 1
        and item.get("http_status") == _PROCESS_ACCEPTED
        for side in ("browser", "cli")
    )


def _byte_reason(unknown: list, uploads: dict, tier: str) -> str | None:
    if any(not isinstance(item, str) or _BYTE_GAP.fullmatch(item) is None for item in unknown):
        return "unresolved_nonbyte_evidence"
    if tier != "bytes":
        return None
    if unknown:
        return "upload_bytes_unverified"
    for left, right in zip(uploads["browser"], uploads["cli"], strict=True):
        for key in ("sha256", "size"):
            if left.get(key) is None or left[key] != right.get(key):
                return "upload_bytes_unverified"
    return None


def _qualification_reason(report: dict, tier: str) -> tuple[str, str] | None:
    fields = _report_fields(report)
    if fields is None:
        return "inconclusive", "incomplete_report"
    differences, unknown, uploads, process, target = fields
    if differences:
        return "failed", "semantic_differences"
    upload_reason = _upload_reason(uploads)
    if upload_reason is not None:
        return "inconclusive", upload_reason
    if (
        target.get("browser") is None
        or target.get("cli") is None
        or target["browser"] != target["cli"]
    ):
        return "inconclusive", "target_unverified"
    if not _processing_confirmed(process):
        return "inconclusive", "processing_not_confirmed"
    byte_reason = _byte_reason(unknown, uploads, tier)
    if byte_reason is not None:
        return "inconclusive", byte_reason
    return None


def assess(report: dict, *, tier: str = "metadata") -> dict:
    """Assess an existing protocol comparison report for one explicit tier."""
    if tier not in {"metadata", "bytes"}:
        msg = "tier must be metadata or bytes"
        raise ValueError(msg)
    issue = _qualification_reason(report, tier)
    if issue is not None:
        status, reason = issue
        result = {"tier": tier, "status": status, "reason": reason}
        if status == "failed":
            result["count"] = len(report["differences"])
        return result
    return {
        "tier": tier,
        "status": "passed",
        "scope": "effective_metadata" if tier == "metadata" else "effective_submission",
        "uploads_checked": len(report["uploads"]["browser"]),
    }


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
