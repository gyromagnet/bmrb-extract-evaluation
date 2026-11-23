"""Deterministic, offline exporter of the curated scientific-review dossier.

The captured bytes are immutable; supporting-records owns their interpretation.
Export cannot submit jobs, approve downloads, or reconstruct unavailable data.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import shutil
import stat
import tempfile
from pathlib import Path, PurePosixPath
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing import Any


class ReviewEvidenceError(ValueError):
    """The review snapshot or its canonical metadata is inconsistent."""


CASE_ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
HEX40 = re.compile(r"[0-9a-f]{40}\Z")
HEX64 = re.compile(r"[0-9a-f]{64}\Z")
SERVICES = ("pdbj", "bmrb")
SUMMARY_COLUMNS = (
    "case",
    "pdbj_conversion",
    "pdbj_execution",
    "pdbj_retrieval",
    "bmrb_conversion",
    "bmrb_execution",
    "bmrb_retrieval",
)
INDEX_COLUMNS = ("case", "format", "study", "evidence_class", "limitation")
COVERAGE_COLUMNS = ("category", "format_or_obligation", "selector", "cases")
GENERATED_ROOT = ("review-index.csv", "coverage-matrix.csv", "hosted-results.csv")
MIN_ATTEMPT_MANIFEST_PARTS = 4
INPUT_PATH_PARTS = 2


def _require(condition: object, message: str) -> None:
    if not condition:
        raise ReviewEvidenceError(message)


def _relative(raw: object) -> Path:
    """Reject traversal, alternate separators and normalization of evidence paths."""
    if not isinstance(raw, str) or not raw:
        message = "Empty or non-string evidence path"
        raise ReviewEvidenceError(message)
    _require("\\" not in raw and "\x00" not in raw, f"Unsafe evidence path: {raw!r}")
    posix = PurePosixPath(raw)
    _require(not posix.is_absolute(), f"Absolute evidence path: {raw!r}")
    _require(all(part not in {"", ".", ".."} for part in raw.split("/")), f"Unsafe evidence path: {raw!r}")
    return Path(*posix.parts)


def _json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        message = f"Cannot read JSON {path}: {exc}"
        raise ReviewEvidenceError(message) from exc
    _require(isinstance(value, dict), f"Expected JSON object: {path}")
    return value


def _regular(path: Path) -> None:
    try:
        mode = path.lstat().st_mode
    except OSError as exc:
        message = f"Missing evidence file: {path}"
        raise ReviewEvidenceError(message) from exc
    _require(stat.S_ISREG(mode), f"Not a regular evidence file: {path}")


def _digest(path: Path, *, git_blob: bool = False) -> tuple[int, str]:
    _regular(path)
    size = path.stat().st_size
    hasher = hashlib.sha1(usedforsecurity=False) if git_blob else hashlib.sha256()
    if git_blob:
        hasher.update(f"blob {size}\0".encode("ascii"))
    count = 0
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(chunk)
            count += len(chunk)
    _require(size == count, f"File changed during hashing: {path}")
    return size, hasher.hexdigest()


def _csv(columns: tuple[str, ...] | list[str], rows: list[list[str]]) -> bytes:
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(columns)
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


def _load_records(records: Path) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    catalog = _json(records / "review-catalog.json")
    coverage = _json(records / "review-coverage.json")
    inventory = _json(records / "review-inventory.json")
    for name, obj in (("catalog", catalog), ("coverage", coverage), ("inventory", inventory)):
        _require(obj.get("schema_version") == 1, f"Unsupported {name} schema version")
    _require(coverage.get("columns") == list(COVERAGE_COLUMNS), "Coverage schema mismatch")
    _require(inventory.get("hash_algorithm") == "git-blob-sha1", "Unexpected inventory hash algorithm")
    return catalog, coverage, inventory


def _cases(catalog: dict[str, Any]) -> dict[str, dict[str, Any]]:
    rows = catalog.get("cases")
    order = catalog.get("case_order")
    if not isinstance(rows, list) or not isinstance(order, list):
        message = "Invalid case catalog"
        raise ReviewEvidenceError(message)
    _require(all(isinstance(c, dict) for c in rows), "Invalid case entry")
    by_id = {c.get("case"): c for c in rows}
    _require(len(by_id) == len(rows) == len(order) and len(rows) > 0, "Duplicate or empty case catalog")
    _require(set(by_id) == set(order), "Case order disagrees with catalog")
    for case in order:
        _require(isinstance(case, str) and CASE_ID.fullmatch(case) is not None, f"Invalid case id: {case}")
        record = by_id[case]
        for field in ("title", "summary", "evidence_limits"):
            value = record.get(field)
            _require(isinstance(value, str) and bool(value) and "\n" not in value, f"Invalid {case}.{field}")
        _require(
            record.get("review_status") in {"not_reviewed", "under_review", "reviewed"},
            f"Invalid review status: {case}",
        )
        _require(
            record.get("scientific_verdict") in {"not_evaluated", "pass", "fail", "inconclusive"},
            f"Invalid scientific verdict: {case}",
        )
        _require(
            record.get("review_status") != "not_reviewed" or record["scientific_verdict"] == "not_evaluated",
            f"Unreviewed case has verdict: {case}",
        )
        index = record.get("index")
        _require(isinstance(index, dict), f"Missing review index: {case}")
        for field in INDEX_COLUMNS[1:]:
            _require(isinstance(index.get(field), str), f"Missing {case}.index.{field}")
    return by_id


def _inventory(inventory: dict[str, Any]) -> dict[str, tuple[int, str]]:
    rows = inventory.get("files")
    if not isinstance(rows, list) or not rows:
        message = "Missing evidence inventory"
        raise ReviewEvidenceError(message)
    result: dict[str, tuple[int, str]] = {}
    for row in rows:
        _require(isinstance(row, dict), "Invalid evidence inventory entry")
        path = row.get("path")
        _relative(path)
        _require(path not in result, f"Duplicate inventory path: {path}")
        _require(isinstance(row.get("size"), int) and row["size"] >= 0, f"Invalid file size: {path}")
        sha = row.get("blob_sha1")
        _require(isinstance(sha, str) and HEX40.fullmatch(sha) is not None, f"Invalid blob digest: {path}")
        _require(
            path not in GENERATED_ROOT and not re.fullmatch(r"cases/[^/]+/README\.md", path),
            f"Generated file in inventory: {path}",
        )
        result[path] = (row["size"], sha)
    return result


def _case_metadata(records: Path, case: str) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    provenance = _json(records / case / "provenance.json")
    submission = _json(records / case / "submission.json")
    feedback = _json(records / case / "feedback.json")
    _require(provenance.get("case") == case, f"Provenance case mismatch: {case}")
    _require(isinstance(submission.get("upload_plan"), list), f"Missing upload plan: {case}")
    _require(isinstance(feedback.get("services"), dict), f"Missing feedback services: {case}")
    return provenance, submission, feedback


def _service_result(feedback: dict[str, Any], case: str, service: str) -> dict[str, Any]:
    record = feedback["services"].get(service)
    _require(isinstance(record, dict), f"Missing {service} feedback: {case}")
    for key in ("conversion_id", "status", "retrieval_status"):
        _require(isinstance(record.get(key), str) and bool(record[key]), f"Missing {case}.{service}.{key}")
    return record


def _render_case(case: str, record: dict[str, Any], submission: dict[str, Any], feedback: dict[str, Any]) -> bytes:
    lines = [
        f"# {record['title']}",
        "",
        record["summary"],
        "",
        f"**Evidence limits:** {record['evidence_limits']}",
        "",
        "## Submitted inputs",
        "",
        "| Input | Selector | Role |",
        "| --- | --- | --- |",
    ]
    for item in submission["upload_plan"]:
        _require(isinstance(item, dict), f"Invalid upload plan: {case}")
        path = item.get("path")
        relative = _relative(path)
        _require(
            relative.parts[0] == "inputs" and len(relative.parts) == INPUT_PATH_PARTS,
            f"Unexpected upload path: {case}/{path}",
        )
        selector, role = item.get("selector"), item.get("role")
        _require(isinstance(selector, str) and isinstance(role, str), f"Missing selector/role: {case}/{path}")
        _require("|" not in selector and "|" not in role and "|" not in path, f"Markdown-unsafe upload: {case}/{path}")
        lines.append(f"| [\x60{relative.name}\x60]({path}) | \x60{selector}\x60 | {role} |")
    lines.extend((
        "",
        "## Hosted results",
        "",
        "| Service | Conversion ID | Execution | Retrieval | Record |",
        "| --- | --- | --- | --- | --- |",
    ))
    for service, label in (("pdbj", "PDBj"), ("bmrb", "BMRB")):
        outcome = _service_result(feedback, case, service)
        lines.append(
            f"| {label} | {outcome['conversion_id']} | {outcome['status']} | "
            f"{outcome['retrieval_status']} | [log]({service}-conversion.jsonl) |"
        )
    # Supporting records are stored at the repository root.
    lines.append("")
    footer = (
        f"[Source provenance](../../../supporting-records/{case}/provenance.json) · "
        f"[Captured service feedback](../../../supporting-records/{case}/feedback.json) · "
        "[Hosted artifacts](outputs/)"
    )
    lines.append(footer)
    return ("\n".join(lines) + "\n").encode("utf-8")


def _attempt_events(log: Path) -> list[dict[str, Any]]:
    """Read unmodified JSONL attempt records."""
    rows: list[dict[str, Any]] = []
    for number, line in enumerate(log.read_text(encoding="utf-8").splitlines(), 1):
        try:
            event = json.loads(line)
        except ValueError as exc:
            message = f"Invalid {log}:{number}: {exc}"
            raise ReviewEvidenceError(message) from exc
        _require(isinstance(event, dict), f"Non-object log entry: {log}:{number}")
        rows.append(event)
    return rows


def _one_event(rows: list[dict[str, Any]], kind: str, log: Path) -> dict[str, Any]:
    matching = [event for event in rows if event.get("kind") == kind]
    _require(len(matching) == 1, f"Expected one {kind} record: {log}")
    return matching[0]


def _validate_artifact(manifest_path: Path, entry: dict[str, Any], case: str, service: str) -> None:
    local = entry.get("path")
    artifact = _relative(local)
    digest, size = entry.get("sha256"), entry.get("bytes")
    _require(
        isinstance(digest, str) and HEX64.fullmatch(digest) is not None,
        f"Invalid artifact digest: {manifest_path}/{local}",
    )
    _require(isinstance(size, int) and size >= 0, f"Invalid artifact size: {manifest_path}/{local}")
    actual_size, actual_sha = _digest(manifest_path.parent / artifact)
    _require(
        (actual_size, actual_sha) == (size, digest),
        f"Artifact hash mismatch: {case}/{service}/{local}",
    )


def _validate_artifact_manifest(manifest_path: Path, case: str, service: str, conversion_id: str) -> None:
    """Validate a selected manifest and all recorded artifact bytes."""
    manifest = _json(manifest_path)
    _require(
        manifest.get("case") == case and str(manifest.get("conversion_id")) == conversion_id,
        f"Attempt manifest mismatch: {manifest_path}",
    )
    _require(manifest.get("service") == service, f"Attempt service mismatch: {manifest_path}")
    items = manifest.get("files")
    if not isinstance(items, list):
        message = f"Missing artifact file list: {manifest_path}"
        raise ReviewEvidenceError(message)
    seen: set[str] = set()
    for item in items:
        _require(isinstance(item, dict), f"Invalid artifact record: {manifest_path}")
        local = item.get("path")
        _require(local not in seen, f"Duplicate artifact path: {manifest_path}/{local}")
        seen.add(local)
        _validate_artifact(manifest_path, item, case, service)


def _validate_attempt(
    source: Path,
    case: str,
    service: str,
    feedback: dict[str, Any],
    plan: list[dict[str, Any]],
    target: str,
) -> None:
    log = source / "cases" / case / f"{service}-conversion.jsonl"
    rows = _attempt_events(log)
    scope = _one_event(rows, "scope", log)
    result = _one_event(rows, "service_result", log)
    manifest_ref = _one_event(rows, "attempt_manifest", log)
    _require(scope.get("case") == case and scope.get("service") == service, f"Scope mismatch: {log}")
    submissions = [event for event in rows if event.get("kind") == "submission"]
    _require(bool(submissions), f"Missing submission record: {log}")
    for submission in submissions:
        _require(submission.get("target") == target, f"Workflow target mismatch: {log}")
        _require(submission.get("upload_plan") == plan, f"Upload plan mismatch: {log}")
    for key, other in (
        ("conversion_id", "conversion_id"),
        ("execution", "status"),
        ("retrieval", "retrieval_status"),
    ):
        _require(str(result.get(key)) == str(feedback.get(other)), f"Service outcome mismatch: {log}:{key}")
    raw_ref = manifest_ref.get("path")
    relative = _relative(raw_ref)
    _require(
        len(relative.parts) >= MIN_ATTEMPT_MANIFEST_PARTS and relative.parts[:2] == ("outputs", service),
        f"Invalid attempt manifest reference: {raw_ref}",
    )
    _require(raw_ref == feedback.get("attempt_manifest"), f"Manifest path mismatch: {log}")
    _validate_artifact_manifest(source / "cases" / case / relative, case, service, feedback["conversion_id"])
    for raw in feedback.get("raw_response_refs", []):
        _require(_relative(raw).parts[:2] == ("outputs", service), f"Cross-service feedback path: {case}/{raw}")
        _regular(source / "cases" / case / _relative(raw))


def _validate_packet_inputs(
    source: Path,
    case: str,
    provenance: dict[str, Any],
    submission: dict[str, Any],
) -> None:
    plan = submission["upload_plan"]
    source_inputs = provenance.get("inputs")
    if not isinstance(source_inputs, list) or len(source_inputs) != len(plan):
        message = f"Source/packet file count mismatch: {case}"
        raise ReviewEvidenceError(message)
    mapped = {row.get("path"): row for row in source_inputs}
    _require(len(mapped) == len(plan), f"Duplicated source path: {case}")
    for item in plan:
        path = item["path"]
        _require(path in mapped, f"Source missing from packet: {case}/{path}")
        source_record = mapped[path]
        for key in ("role", "selector", "sha256"):
            _require(item.get(key) == source_record.get(key), f"Source/packet {key} mismatch: {case}/{path}")
        size, digest = _digest(source / "cases" / case / _relative(path))
        _require(
            digest == item.get("sha256") and size == source_record.get("bytes"),
            f"Input hash mismatch: {case}/{path}",
        )


def _render_review_case(
    source: Path,
    records: Path,
    case: str,
    record: dict[str, Any],
) -> tuple[bytes, list[str], list[str]]:
    provenance, submission, feedback = _case_metadata(records, case)
    _validate_packet_inputs(source, case, provenance, submission)
    for service in SERVICES:
        outcome = _service_result(feedback, case, service)
        _validate_attempt(source, case, service, outcome, submission["upload_plan"], submission["target"])
    review_index = record["index"]
    index_row = [case, *(review_index[field] for field in INDEX_COLUMNS[1:])]
    result_row = [case]
    for service in SERVICES:
        outcome = feedback["services"][service]
        status = outcome["status"]
        _require(status.startswith("conversion_"), f"Unexpected execution status: {case}/{service}")
        result_row.extend((outcome["conversion_id"], status.removeprefix("conversion_"), outcome["retrieval_status"]))
    return _render_case(case, record, submission, feedback), index_row, result_row


def _validate_coverage(coverage: dict[str, Any], cases: dict[str, dict[str, Any]]) -> list[list[str]]:
    rows = coverage.get("rows")
    if not isinstance(rows, list):
        message = "Invalid coverage rows"
        raise ReviewEvidenceError(message)
    for row in rows:
        _require(
            isinstance(row, list)
            and len(row) == len(COVERAGE_COLUMNS)
            and all(isinstance(cell, str) for cell in row),
            "Malformed coverage row",
        )
        for listed_case in filter(None, row[3].split(";")):
            _require(listed_case in cases, f"Unknown case in coverage: {listed_case}")
    return rows


def _verify_inventory(source: Path, immutable: dict[str, tuple[int, str]], generated: dict[str, bytes]) -> None:
    expected = set(immutable) | set(generated)
    actual: set[str] = set()
    for path in source.rglob("*"):
        if path.is_dir() and not path.is_symlink():
            continue
        if path.name == ".DS_Store" and path.is_file() and not path.is_symlink():
            continue
        actual.add(path.relative_to(source).as_posix())
    _require(
        actual == expected,
        f"Review inventory disagrees with tree: missing={sorted(expected - actual)[:8]}, "
        f"extra={sorted(actual - expected)[:8]}",
    )
    for relative, (size, sha) in immutable.items():
        _require(
            _digest(source / _relative(relative), git_blob=True) == (size, sha),
            f"Immutable file drift: {relative}",
        )


def _render(source: Path, records: Path) -> tuple[dict[str, bytes], dict[str, tuple[int, str]]]:
    catalog, coverage, inventory_data = _load_records(records)
    cases = _cases(catalog)
    immutable = _inventory(inventory_data)
    generated: dict[str, bytes] = {}
    index_rows: list[list[str]] = []
    result_rows: list[list[str]] = []
    for case in catalog["case_order"]:
        readme, index_row, result_row = _render_review_case(source, records, case, cases[case])
        generated[f"cases/{case}/README.md"] = readme
        index_rows.append(index_row)
        result_rows.append(result_row)
    generated["review-index.csv"] = _csv(INDEX_COLUMNS, index_rows)
    generated["hosted-results.csv"] = _csv(SUMMARY_COLUMNS, result_rows)
    generated["coverage-matrix.csv"] = _csv(COVERAGE_COLUMNS, _validate_coverage(coverage, cases))
    _verify_inventory(source, immutable, generated)
    return generated, immutable


def verify(source: Path, records: Path) -> dict[str, int | str]:
    """Verify an existing dossier against canonical metadata without changing it."""
    generated, immutable = _render(source, records)
    for path, expected in generated.items():
        actual = source / _relative(path)
        _regular(actual)
        _require(actual.read_bytes() == expected, f"Generated view drift: {path}")
    return {
        "status": "verified",
        "cases": len(generated) - len(GENERATED_ROOT),
        "immutable_files": len(immutable),
        "generated_files": len(generated),
    }


def build(source: Path, records: Path, destination: Path) -> dict[str, int | str]:
    """Write a complete dossier only after verifying all original evidence."""
    verify(source, records)
    _require(not destination.exists() and not destination.is_symlink(), f"Output already exists: {destination}")
    _require(destination.resolve() != source.resolve(), "Cannot overwrite the source dossier")
    _require(not source.resolve().is_relative_to(destination.resolve()), "Destination contains source dossier")
    _require(not destination.resolve().is_relative_to(source.resolve()), "Output cannot be inside the source dossier")
    generated, immutable = _render(source, records)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".review-export-", dir=destination.parent) as temporary:
        stage = Path(temporary) / "review"
        stage.mkdir()
        for relative in sorted(immutable):
            origin = source / _relative(relative)
            target = stage / _relative(relative)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(origin, target, follow_symlinks=False)
        for relative, content in sorted(generated.items()):
            target = stage / _relative(relative)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        verify(stage, records)
        stage.rename(destination)
    return {
        "status": "built",
        "cases": len(generated) - len(GENERATED_ROOT),
        "immutable_files": len(immutable),
        "generated_files": len(generated),
    }


def _run_command(args: argparse.Namespace) -> dict[str, int | str]:
    root = args.root.resolve()
    source = (args.source or root / "scientific-review").resolve()
    records = (args.records or root / "supporting-records").resolve()
    if args.action == "build":
        _require(args.out is not None, "build requires --out")
        return build(source, records, args.out)
    _require(args.out is None, "verify does not accept --out; use --source")
    return verify(source, records)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("build", "verify"))
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="Evaluation repository root")
    parser.add_argument("--source", type=Path, help="Existing curated dossier (default: ROOT/scientific-review)")
    parser.add_argument("--records", type=Path, help="Canonical metadata (default: ROOT/supporting-records)")
    parser.add_argument("--out", type=Path, help="New build destination; never replaces an existing directory")
    args = parser.parse_args()
    try:
        summary = _run_command(args)
    except (OSError, ReviewEvidenceError) as exc:
        parser.exit(1, f"review {args.action}: {exc}\n")
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
