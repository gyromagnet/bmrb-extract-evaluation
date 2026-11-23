"""Offline, checksum-anchored review export regression tests."""

from __future__ import annotations

import hashlib
import json
from typing import TYPE_CHECKING

import pytest

from bmrb_extract_evaluation.review_export import (
    COVERAGE_COLUMNS,
    INDEX_COLUMNS,
    SUMMARY_COLUMNS,
    ReviewEvidenceError,
    _csv,
    _digest,
    _relative,
    _render_case,
    build,
    verify,
)

if TYPE_CHECKING:
    from pathlib import Path
    from typing import Any


def write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")


def _write_case_service(
    source: Path,
    case: str,
    service: str,
    conversion_id: str,
    status: str,
    retrieval: str,
    upload_plan: list[dict[str, str]],
    *,
    multiple_submissions: bool,
) -> dict[str, object]:
    root = source / "cases" / case / "outputs" / service / f"C_{conversion_id}"
    diagnostic = root / "diagnostics" / "observation.json"
    diagnostic.parent.mkdir(parents=True)
    diagnostic.write_text('{"ok":true}\n', encoding="utf-8")
    manifest = {
        "case": case,
        "service": service,
        "conversion_id": conversion_id,
        "files": [
            {
                "path": "diagnostics/observation.json",
                "bytes": diagnostic.stat().st_size,
                "sha256": hashlib.sha256(diagnostic.read_bytes()).hexdigest(),
            }
        ],
    }
    write_json(root / "manifest.json", manifest)
    manifest_name = f"outputs/{service}/C_{conversion_id}/manifest.json"
    rows = [
        {"kind": "scope", "case": case, "service": service},
        {"kind": "submission", "target": "onedep", "upload_plan": upload_plan},
        {"kind": "service_result", "conversion_id": conversion_id, "execution": status, "retrieval": retrieval},
        {
            "kind": "raw_service_response",
            "path": f"outputs/{service}/C_{conversion_id}/diagnostics/observation.json",
        },
        {"kind": "attempt_manifest", "path": manifest_name},
    ]
    if service == "pdbj" and multiple_submissions:
        rows.insert(2, {**rows[1], "started_at": "2026-11-19T17:00:00Z"})
    (source / "cases" / case / f"{service}-conversion.jsonl").write_text(
        "".join(json.dumps(row) + "\n" for row in rows),
        encoding="utf-8",
    )
    return {
        "conversion_id": conversion_id,
        "status": status,
        "retrieval_status": retrieval,
        "attempt_manifest": manifest_name,
        "raw_response_refs": [f"outputs/{service}/C_{conversion_id}/diagnostics/observation.json"],
    }


def _seed_case_records(
    source: Path,
    records: Path,
    case: str,
    *,
    multiple_submissions: bool,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    input_path = source / "cases" / case / "inputs" / "test.cif"
    input_path.parent.mkdir(parents=True)
    input_path.write_bytes(b"data_foo\n")
    upload_plan = [
        {
            "path": "inputs/test.cif",
            "role": "coordinates",
            "selector": "co-cif",
            "sha256": hashlib.sha256(input_path.read_bytes()).hexdigest(),
        }
    ]
    provenance = {"case": case, "inputs": [{**upload_plan[0], "bytes": input_path.stat().st_size}]}
    submission: dict[str, Any] = {"target": "onedep", "upload_plan": upload_plan}
    feedback: dict[str, Any] = {"services": {}}
    services = (
        ("pdbj", "101", "conversion_completed", "downloaded"),
        ("bmrb", "202", "conversion_failed", "unavailable"),
    )
    for service, conversion_id, status, retrieval in services:
        feedback["services"][service] = _write_case_service(
            source,
            case,
            service,
            conversion_id,
            status,
            retrieval,
            upload_plan,
            multiple_submissions=multiple_submissions,
        )
    for name, body in (("provenance", provenance), ("submission", submission), ("feedback", feedback)):
        write_json(records / case / f"{name}.json", body)
    assessment: dict[str, Any] = {
        "case": case,
        "title": "1ABC · test",
        "summary": "A test case.",
        "evidence_limits": "Unreviewed.",
        "review_status": "not_reviewed",
        "scientific_verdict": "not_evaluated",
        "index": {
            "format": "test",
            "study": "1ABC",
            "evidence_class": "constructed",
            "limitation": "Unreviewed.",
        },
    }
    return assessment, submission, feedback


def corpus(tmp_path: Path, *, multiple_submissions: bool = False) -> tuple[Path, Path]:
    source, records = tmp_path / "scientific-review", tmp_path / "supporting-records"
    case = "test-one"
    assessment, submission, feedback = _seed_case_records(
        source,
        records,
        case,
        multiple_submissions=multiple_submissions,
    )
    write_json(records / "review-catalog.json", {"schema_version": 1, "case_order": [case], "cases": [assessment]})
    write_json(
        records / "review-coverage.json",
        {"schema_version": 1, "columns": list(COVERAGE_COLUMNS), "rows": [["coordinates", "CIF", "co-cif", case]]},
    )
    (source / "README.md").write_text("Review snapshot.\n", encoding="utf-8")
    inventory = []
    for path in sorted(source.rglob("*")):
        if path.is_file():
            size, sha = _digest(path, git_blob=True)
            inventory.append({"path": path.relative_to(source).as_posix(), "size": size, "blob_sha1": sha})
    write_json(
        records / "review-inventory.json",
        {"schema_version": 1, "hash_algorithm": "git-blob-sha1", "files": inventory},
    )
    readme = _render_case(case, assessment, submission, feedback)
    (source / "cases" / case / "README.md").write_bytes(readme)
    (source / "review-index.csv").write_bytes(
        _csv(INDEX_COLUMNS, [[case, "test", "1ABC", "constructed", "Unreviewed."]])
    )
    (source / "coverage-matrix.csv").write_bytes(_csv(COVERAGE_COLUMNS, [["coordinates", "CIF", "co-cif", case]]))
    (source / "hosted-results.csv").write_bytes(
        _csv(SUMMARY_COLUMNS, [[case, "101", "completed", "downloaded", "202", "failed", "unavailable"]])
    )
    return source, records


@pytest.mark.medium
def test_offline_roundtrip(tmp_path: Path) -> None:
    source, records = corpus(tmp_path)
    assert verify(source, records)["cases"] == 1
    out = tmp_path / "built"
    assert build(source, records, out)["status"] == "built"
    assert verify(out, records)["status"] == "verified"
    source_files = {p.relative_to(source) for p in source.rglob("*") if p.is_file()}
    output_files = {p.relative_to(out) for p in out.rglob("*") if p.is_file()}
    assert source_files == output_files
    for path in source.rglob("*"):
        if path.is_file():
            assert path.read_bytes() == (out / path.relative_to(source)).read_bytes()
    with pytest.raises(ReviewEvidenceError, match="Output already exists"):
        build(source, records, out)


@pytest.mark.medium
def test_detect_modified_evidence(tmp_path: Path) -> None:
    source, records = corpus(tmp_path)
    (source / "cases/test-one/inputs/test.cif").write_bytes(b"data_broken\n")
    with pytest.raises(ReviewEvidenceError, match="Input hash mismatch"):
        verify(source, records)


@pytest.mark.medium
def test_generated_csv_views_have_final_newline(tmp_path: Path) -> None:
    source, records = corpus(tmp_path)
    for name in ("review-index.csv", "coverage-matrix.csv", "hosted-results.csv"):
        assert (source / name).read_bytes().endswith(b"\n")
    assert verify(source, records)["status"] == "verified"


@pytest.mark.medium
def test_detect_generated_index_drift(tmp_path: Path) -> None:
    source, records = corpus(tmp_path)
    (source / "review-index.csv").write_text("invalid\n", encoding="utf-8")
    with pytest.raises(ReviewEvidenceError, match="Generated view drift"):
        verify(source, records)


@pytest.mark.medium
def test_ignore_finder_metadata_without_exporting_it(tmp_path: Path) -> None:
    source, records = corpus(tmp_path)
    directories = (
        source,
        source / "cases",
        source / "cases/test-one",
        source / "cases/test-one/outputs",
        source / "cases/test-one/outputs/pdbj/C_101/diagnostics",
    )
    for directory in directories:
        (directory / ".DS_Store").write_bytes(b"macOS Finder metadata")
    assert verify(source, records)["status"] == "verified"
    destination = tmp_path / "export"
    assert build(source, records, destination)["status"] == "built"
    assert verify(destination, records)["status"] == "verified"
    assert not any(path.name == ".DS_Store" for path in destination.rglob("*"))


@pytest.mark.medium
def test_reject_finder_named_symlink(tmp_path: Path) -> None:
    source, records = corpus(tmp_path)
    (source / ".DS_Store").symlink_to("README.md")
    with pytest.raises(ReviewEvidenceError, match="Review inventory disagrees"):
        verify(source, records)


@pytest.mark.medium
def test_detect_unexpected_artifact(tmp_path: Path) -> None:
    source, records = corpus(tmp_path)
    (source / "surprise.txt").write_text("oops", encoding="utf-8")
    with pytest.raises(ReviewEvidenceError, match="Review inventory disagrees"):
        verify(source, records)


@pytest.mark.parametrize(
    "bad",
    ["../bad", "/root/bad", "inputs/../bad", "inputs//bad", "inputs/./bad", "bad\\name", ""],
)
@pytest.mark.small
def test_reject_unsafe_paths(bad: str) -> None:
    with pytest.raises(ReviewEvidenceError):
        _relative(bad)


@pytest.mark.parametrize(
    ("filename", "field", "expected_error"),
    [
        ("review-catalog.json", "cases", "Invalid case catalog"),
        ("review-catalog.json", "case_order", "Invalid case catalog"),
        ("review-inventory.json", "files", "Missing evidence inventory"),
        ("review-coverage.json", "rows", "Invalid coverage rows"),
    ],
)
@pytest.mark.medium
def test_reject_missing_record_collections(
    tmp_path: Path,
    filename: str,
    field: str,
    expected_error: str,
) -> None:
    source, records = corpus(tmp_path)
    record_path = records / filename
    record = json.loads(record_path.read_text(encoding="utf-8"))
    record[field] = None
    write_json(record_path, record)
    with pytest.raises(ReviewEvidenceError, match=expected_error):
        verify(source, records)


@pytest.mark.medium
def test_reject_missing_provenance_inputs(tmp_path: Path) -> None:
    source, records = corpus(tmp_path)
    record_path = records / "test-one" / "provenance.json"
    record = json.loads(record_path.read_text(encoding="utf-8"))
    record["inputs"] = None
    write_json(record_path, record)
    with pytest.raises(ReviewEvidenceError, match="Source/packet file count mismatch"):
        verify(source, records)


@pytest.mark.medium
def test_reject_missing_manifest_artifact_list(tmp_path: Path) -> None:
    source, records = corpus(tmp_path)
    manifest_path = source / "cases" / "test-one" / "outputs" / "pdbj" / "C_101" / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["files"] = None
    write_json(manifest_path, manifest)
    with pytest.raises(ReviewEvidenceError, match="Missing artifact file list"):
        verify(source, records)


@pytest.mark.parametrize("bad_path", [None, 0, [], {}])
@pytest.mark.small
def test_reject_non_string_evidence_path(bad_path: object) -> None:
    with pytest.raises(ReviewEvidenceError, match="Empty or non-string evidence path"):
        _relative(bad_path)


@pytest.mark.medium
def test_detect_wrong_attempt_result(tmp_path: Path) -> None:
    source, records = corpus(tmp_path)
    feedback_path = records / "test-one/feedback.json"
    feedback = json.loads(feedback_path.read_text())
    feedback["services"]["pdbj"]["status"] = "conversion_failed"
    write_json(feedback_path, feedback)
    with pytest.raises(ReviewEvidenceError, match="Service outcome mismatch"):
        verify(source, records)


@pytest.mark.medium
def test_all_recorded_retries_are_preserved(tmp_path: Path) -> None:
    source, records = corpus(tmp_path, multiple_submissions=True)
    assert verify(source, records)["status"] == "verified"
