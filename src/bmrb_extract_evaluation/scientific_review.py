"""Build provenance-first manual scientific-review queues without altering evidence.

This module does not parse or validate scientific meaning and never approves a
conversion. Only explicitly bound local files/ZIP members are fingerprinted.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import stat
import zipfile
from pathlib import Path, PurePosixPath
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing import IO, Any, NoReturn

CHUNK_BYTES = 1024 * 1024
MAX_ARTIFACT_BYTES = 512 * 1024 * 1024
SHA256_HEX_LENGTH = 64
ROW_FIELDS = (
    "case_id",
    "deployment",
    "conversion_id",
    "issue_ids",
    "question_id",
    "category",
    "question",
    "source_locator",
    "output_locator",
    "historical_source_claim",
    "historical_output_claim",
    "manual_disposition",
    "scientific_verdict",
    "reviewer",
    "review_date",
    "reasoning",
    "unchecked_properties",
)
READINESS_FIELDS = (
    "case_id",
    "deployment",
    "conversion_id",
    "required_artifacts",
    "fingerprinted_artifacts",
    "missing_roles",
    "unverified_reference_hashes",
    "evidence_status",
    "scientific_verdict",
)


class EvidenceError(ValueError):
    """Evidence identity or integrity cannot be established safely."""


def _fail(message: str) -> NoReturn:
    """Signal an error without including scientific content in the message."""
    raise EvidenceError(message)


def _load_json(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        _fail(f"Expected a JSON object: {path}")
    return data


def _safe_member(member: str) -> str:
    """Reject absolute, parent-traversing, or ambiguous ZIP member paths."""
    normalized = PurePosixPath(member)
    components = member.split("/")
    if not member or member.startswith("/") or "\\" in member:
        _fail(f"Unsafe archive member path: {member!r}")
    if ":" in components[0] or any(part in {".", ".."} for part in components):
        _fail(f"Unsafe archive member path: {member!r}")
    if normalized.is_absolute():
        _fail(f"Unsafe archive member path: {member!r}")
    return str(normalized)


def _zip_info(archive: zipfile.ZipFile, member: str, limit: int) -> zipfile.ZipInfo:
    _safe_member(member)
    try:
        info = archive.getinfo(member)
    except KeyError as exc:
        msg = f"Missing ZIP member: {member!r}"
        raise EvidenceError(msg) from exc
    mode = info.external_attr >> 16
    if info.is_dir() or stat.S_ISLNK(mode):
        _fail(f"Member is not a regular file: {member!r}")
    if info.file_size > limit:
        _fail(f"ZIP member exceeds size limit: {member!r}")
    return info


def _digest_stream(reader: IO[bytes], limit: int) -> tuple[int, str]:
    digest = hashlib.sha256()
    size = 0
    while chunk := reader.read(CHUNK_BYTES):
        size += len(chunk)
        if size > limit:
            _fail(f"Evidence exceeds {limit} byte limit")
        digest.update(chunk)
    return size, digest.hexdigest()


def inspect_binding(binding: dict[str, Any], repo: Path, limit: int) -> dict[str, Any]:
    """Fingerprint explicit evidence without extracting or copying its contents."""
    if not isinstance(binding, dict):
        _fail("Artifact binding must be an object")
    has_path = isinstance(binding.get("path"), str)
    has_zip = isinstance(binding.get("archive"), str) and isinstance(binding.get("member"), str)
    if has_path == has_zip:
        _fail("Artifact needs exactly one of path or archive/member")
    if has_path:
        filename = Path(binding["path"])
        filename = filename if filename.is_absolute() else repo / filename
        if not filename.is_file():
            _fail(f"Evidence file does not exist: {filename}")
        if filename.stat().st_size > limit:
            _fail(f"Evidence exceeds size limit: {filename}")
        with filename.open("rb") as handle:
            size, actual = _digest_stream(handle, limit)
        locator = {"path": binding["path"]}
    else:
        archive_path = Path(binding["archive"])
        archive_path = archive_path if archive_path.is_absolute() else repo / archive_path
        if not archive_path.is_file():
            _fail(f"Evidence ZIP does not exist: {archive_path}")
        with zipfile.ZipFile(archive_path) as handle:
            info = _zip_info(handle, binding["member"], limit)
            with handle.open(info) as reader:
                size, actual = _digest_stream(reader, limit)
        locator = {"archive": binding["archive"], "member": binding["member"]}
    expected = binding.get("expected_sha256")
    if expected is not None:
        if (
            not isinstance(expected, str)
            or len(expected) != SHA256_HEX_LENGTH
            or any(c not in "0123456789abcdef" for c in expected.lower())
        ):
            _fail("expected_sha256 must be a 64-character hexadecimal digest")
        if actual != expected.lower():
            _fail(f"SHA-256 mismatch for {locator}: expected {expected}, observed {actual}")
    return {
        **locator,
        "sha256": actual,
        "size": size,
        "reference_hash_verified": expected is not None,
    }


def _write_csv(filename: Path, fields: tuple[str, ...], records: list[dict[str, Any]]) -> None:
    with filename.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(records)


def inventory_archive(archive: Path, out: Path, *, limit: int = MAX_ARTIFACT_BYTES) -> list[dict[str, Any]]:
    """Inventory ZIP members for explicit artifact binding; never extract bytes."""
    if out.exists() or out.with_suffix(".csv").exists():
        _fail(f"Inventory output already exists; preserve evidence: {out}")
    rows = []
    with zipfile.ZipFile(archive) as source:
        names = [info.filename for info in source.infolist() if not info.is_dir()]
        if len(names) != len(set(names)):
            _fail("ZIP contains duplicate member names; cannot establish identity")
        for info in sorted(source.infolist(), key=lambda i: i.filename):
            if info.is_dir():
                continue
            _zip_info(source, info.filename, limit)
            with source.open(info) as member:
                size, checksum = _digest_stream(member, limit)
            rows.append({"member": info.filename, "size": size, "sha256": checksum})
    with archive.open("rb") as handle:
        archive_size, archive_digest = _digest_stream(handle, max(limit, archive.stat().st_size))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        json.dumps(
            {
                "archive": str(archive),
                "archive_size": archive_size,
                "archive_sha256": archive_digest,
                "members": rows,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    _write_csv(out.with_suffix(".csv"), ("member", "size", "sha256"), rows)
    return rows


def _validate_review_plan(
    plan: dict[str, Any], bindings: dict[str, Any], out: Path
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    if plan.get("schema_version") != 1:
        _fail("Unsupported review-plan schema_version")
    cases = plan.get("cases")
    if not isinstance(cases, list):
        _fail("Review plan needs a cases array")
    bound_cases = bindings.get("cases", {})
    if not isinstance(bound_cases, dict):
        _fail("bindings.cases must be an object")
    names = [case["case_id"] for case in cases]
    if len(names) != len(set(names)):
        _fail("Review plan contains duplicate case_id values")
    unknown_bound = set(bound_cases) - set(names)
    if unknown_bound:
        _fail(f"Bindings refer to unknown cases: {sorted(unknown_bound)}")
    existing = [
        name
        for name in ("evidence_index.json", "readiness.csv", "manual_review.csv", "README.md")
        if (out / name).exists()
    ]
    if existing:
        _fail(f"Refusing to overwrite existing review work: {existing}")
    return cases, bound_cases


def _fingerprints(
    case: dict[str, Any], file_bindings: dict[str, Any], repo: Path, limit: int
) -> dict[str, dict[str, Any]]:
    roles = case["required_roles"]
    if not isinstance(roles, list) or not roles or len(roles) != len(set(roles)):
        _fail(f"Invalid required_roles for {case['case_id']}")
    if not isinstance(file_bindings, dict):
        _fail(f"Invalid bindings for {case['case_id']}")
    extra = set(file_bindings) - set(roles)
    if extra:
        _fail(f"Unknown artifact roles for {case['case_id']}: {sorted(extra)}")
    result = {}
    for role, binding in file_bindings.items():
        copy = dict(binding)
        known_digest = case.get("known_sha256", {}).get(role)
        if known_digest is not None:
            if copy.get("expected_sha256") not in {None, known_digest}:
                _fail(f"Conflicting known hash in binding for {case['case_id']}/{role}")
            copy["expected_sha256"] = known_digest
        result[role] = inspect_binding(copy, repo, limit)
    return result


def _review_questions(case: dict[str, Any]) -> list[dict[str, Any]]:
    issue_ids = ";".join(case.get("issue_ids", []))
    return [
        {
            "case_id": case["case_id"],
            "deployment": case["deployment"],
            "conversion_id": case["conversion_id"],
            "issue_ids": issue_ids,
            "question_id": question["question_id"],
            "category": question["category"],
            "question": question["question"],
            "historical_source_claim": question.get("historical_source_observation", ""),
            "historical_output_claim": question.get("historical_output_observation", ""),
            "scientific_verdict": "not_reviewed",
            # Do not prefill reviewer attribution or actual fact locations.
        }
        for question in case.get("questions", [])
    ]


def _review_case(
    case: dict[str, Any], file_bindings: dict[str, Any], repo: Path, limit: int
) -> tuple[dict[str, Any], dict[str, Any], list[dict[str, Any]]]:
    fingerprints = _fingerprints(case, file_bindings, repo, limit)
    missing = [role for role in case["required_roles"] if role not in fingerprints]
    unverified = [role for role, record in fingerprints.items() if not record["reference_hash_verified"]]
    if missing:
        evidence_status = "missing_artifacts"
    elif unverified:
        evidence_status = "all_artifacts_fingerprinted_provenance_unverified"
    else:
        evidence_status = "all_artifact_hashes_verified"
    record = {
        "case_id": case["case_id"],
        "deployment": case["deployment"],
        "conversion_id": case["conversion_id"],
        "issue_ids": case.get("issue_ids", []),
        "source_documents": case.get("source_documents", []),
        "fingerprints": fingerprints,
        "missing_roles": missing,
        "evidence_status": evidence_status,
        "scientific_verdict": "not_reviewed",
    }
    readiness = {
        "case_id": case["case_id"],
        "deployment": case["deployment"],
        "conversion_id": case["conversion_id"],
        "required_artifacts": len(case["required_roles"]),
        "fingerprinted_artifacts": len(fingerprints),
        "missing_roles": ";".join(missing),
        "unverified_reference_hashes": ";".join(unverified),
        "evidence_status": evidence_status,
        "scientific_verdict": "not_reviewed",
    }
    return record, readiness, _review_questions(case)


def _write_review_outputs(
    out: Path,
    index: dict[str, Any],
    readiness: list[dict[str, Any]],
    worksheet: list[dict[str, Any]],
) -> None:
    out.mkdir(parents=True, exist_ok=True)
    (out / "evidence_index.json").write_text(json.dumps(index, indent=2) + "\n", encoding="utf-8")
    _write_csv(out / "readiness.csv", READINESS_FIELDS, readiness)
    _write_csv(out / "manual_review.csv", ROW_FIELDS, worksheet)
    (out / "README.md").write_text(
        "# Hosted BMRB Extract scientific-review handoff\n\n"
        "This directory is an **unreviewed evidence index**. The worksheets reproduce "
        "historically documented observations for investigation; those statements "
        "have not been newly verified against source/output bytes.\n\n"
        "- `evidence_index.json` fingerprints only explicitly bound artifacts; "
        "it contains no original scientific data or session credentials.\n"
        "- `readiness.csv` lists absent files and unverified external hash references.\n"
        "- `manual_review.csv` is for a scientific reviewer to complete: source/output "
        "locations, actual observed facts, disposition, reasoning, attribution, and "
        "unchecked scientific properties. Do not treat historical observations "
        "as reviewer-verified findings.\n"
        "- Native success, report warnings, matched row counts, and file hashes "
        "are not a scientific verdict. All cases start as `not_reviewed`.\n"
        "- Keep raw session files, cookies, HAR and confidential data out of shared packets.\n",
        encoding="utf-8",
    )


def prepare_review(
    plan: dict[str, Any],
    bindings: dict[str, Any],
    repo: Path,
    out: Path,
    *,
    limit: int = MAX_ARTIFACT_BYTES,
) -> dict[str, Any]:
    """Create review worksheets while keeping every scientific verdict unreviewed."""
    cases, bound_cases = _validate_review_plan(plan, bindings, out)
    results = []
    readiness = []
    worksheet = []
    for case in cases:
        record, status, questions = _review_case(case, bound_cases.get(case["case_id"], {}), repo, limit)
        results.append(record)
        readiness.append(status)
        worksheet.extend(questions)
    index = {"campaign": plan.get("campaign"), "schema_version": 1, "cases": results}
    _write_review_outputs(out, index, readiness, worksheet)
    return index


def _execute_command(args: argparse.Namespace) -> None:
    """Dispatch a CLI command while leaving error presentation to main."""
    if args.max_artifact_bytes <= 0:
        _fail("--max-artifact-bytes must be positive")
    if args.command == "inventory":
        rows = inventory_archive(args.archive, args.out, limit=args.max_artifact_bytes)
        print(f"Fingerprint inventory: {len(rows)} members; {args.out}")
        return

    bindings = _load_json(args.bindings) if args.bindings else {"cases": {}}
    result = prepare_review(
        _load_json(args.plan),
        bindings,
        args.repo.resolve(),
        args.out,
        limit=args.max_artifact_bytes,
    )
    print(f"Manual review queue: {len(result['cases'])} cases; {args.out}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    inventory = sub.add_parser("inventory", help="Fingerprint every safe member of a review ZIP")
    inventory.add_argument("--archive", type=Path, required=True)
    inventory.add_argument("--out", type=Path, required=True)
    inventory.add_argument("--max-artifact-bytes", type=int, default=MAX_ARTIFACT_BYTES)
    prep = sub.add_parser("prepare", help="Generate manual review queue from explicit artifact bindings")
    prep.add_argument("--plan", type=Path, required=True)
    prep.add_argument("--bindings", type=Path)
    prep.add_argument("--repo", type=Path, default=Path.cwd())
    prep.add_argument("--out", type=Path, required=True)
    prep.add_argument("--max-artifact-bytes", type=int, default=MAX_ARTIFACT_BYTES)
    args = parser.parse_args(argv)
    try:
        _execute_command(args)
    except (EvidenceError, OSError, zipfile.BadZipFile, json.JSONDecodeError) as exc:
        parser.exit(2, f"Evidence preparation refused: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
