"""Public wwPDB archive acquisition/triage is byte-preserving and fail-closed."""

from __future__ import annotations

import gzip
import json
from pathlib import Path

import httpx
import pytest

from bmrb_extract_evaluation import wwpdb_archive_pairs as pairs


@pytest.mark.small
def test_candidates_and_archive_urls() -> None:
    assert len(pairs.CANDIDATES) == 6
    assert pairs.source_url(pairs.CANDIDATES[0], "v2").endswith("/l9/2l9r_mr.str.gz")
    assert not next(candidate for candidate in pairs.CANDIDATES if candidate.pdb_id == "7uv4").v2_listed
    with pytest.raises(ValueError, match="Unknown archive version"):
        pairs.source_url(pairs.CANDIDATES[0], "unreviewed")


@pytest.mark.small
def test_gzip_inventory_rejects_corruption_and_extra_data() -> None:
    original = gzip.compress(b"original archival data")
    result = pairs.gzip_inventory(original)
    assert result["decompressed_sha256"] == pairs.digest(b"original archival data")
    with pytest.raises(ValueError, match="Incomplete gzip"):
        pairs.gzip_inventory(original[:-3])
    with pytest.raises(ValueError, match="trailing"):
        pairs.gzip_inventory(original + b"surplus")


@pytest.mark.medium
def test_acquire_uses_public_archive_only_and_is_idempotent(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    original = gzip.compress(b"native data")
    version2 = gzip.compress(b"data_2l9r\n")
    calls: list[str] = []

    def download(url: str) -> bytes:
        calls.append(url)
        return version2 if "nmr_restraints_v2" in url else original

    monkeypatch.setattr(pairs, "_download", download)
    choice = (pairs.CANDIDATES[0],)
    first = pairs.acquire(tmp_path, choice)
    assert first["cases"]["2l9r"]["v2"]["status"] == "present"
    assert len(calls) == 2
    second = pairs.acquire(tmp_path, choice)
    assert first == second
    assert len(calls) == 2
    (tmp_path / "2l9r" / "2l9r.mr.gz").write_bytes(gzip.compress(b"changed"))
    with pytest.raises(ValueError, match="changed since prior manifest"):
        pairs.acquire(tmp_path, choice)


@pytest.mark.medium
def test_7uv4_unlisted_v2_is_not_falsely_fetched(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    urls = []

    def download(url: str) -> bytes:
        urls.append(url)
        return gzip.compress(b"native")

    monkeypatch.setattr(pairs, "_download", download)
    result = pairs.acquire(tmp_path, (pairs.CANDIDATES[-1],))
    assert result["cases"]["7uv4"]["v2"]["status"] == "not_listed"
    assert len(urls) == 1


@pytest.mark.medium
def test_nmrstar_inventory_counts_loops_without_verdict(tmp_path: Path) -> None:
    text = """data_2l9r
save_dist
loop_
_Gen_dist_constraint.ID
_Gen_dist_constraint.Distance_val
1 2.8
2 3.2
stop_
save_
"""
    path = tmp_path / "archive.str.gz"
    path.write_bytes(gzip.compress(text.encode()))
    result = pairs.star_inventory(path)
    assert result["categories"]["_gen_dist_constraint"]["rows"] == 2
    assert result["data_blocks"] == 1


@pytest.mark.medium
def test_audit_does_not_promote_unequal_scope(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    raw = (
        b"data_2l9r\nsave_test\nloop_\n_Gen_dist_constraint.ID\n"
        b"_Gen_dist_constraint.Distance_val\n1 3.2\nstop_\nsave_\n"
    )
    monkeypatch.setattr(pairs, "_download", lambda url: gzip.compress(raw))
    pairs.acquire(tmp_path / "archive", (pairs.CANDIDATES[0],))
    out = tmp_path / "repo/scientific-review/cases/cns-2l9r/outputs/pdbj/C_8000315/download"
    out.mkdir(parents=True)
    (out / "C_8000315_nmr-data.str").write_bytes(raw)
    result = pairs.audit(tmp_path / "archive", tmp_path / "repo", (pairs.CANDIDATES[0],))
    assert result["cases"]["2l9r"]["scientific_verdict"] == "not_evaluated"
    assert result["cases"]["2l9r"]["shared_category_rows"]["_gen_dist_constraint"] == {"archive_v2": 1, "pdbj": 1}
    assert "NOT independent proof" in result["warning"]


@pytest.mark.medium
def test_manifest_schema_includes_exact_hashes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(pairs, "_download", lambda url: gzip.compress(b"archived"))
    pairs.acquire(tmp_path, (pairs.CANDIDATES[0],))
    manifest = json.loads((tmp_path / "manifest.json").read_text())
    assert manifest["schema_version"] == 1
    assert len(manifest["cases"]["2l9r"]["v1"]["compressed_sha256"]) == 64


@pytest.mark.medium
def test_mirror_fallback_retains_actual_source_url(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def download(url: str) -> bytes:
        if "files.wwpdb.org" in url:
            message = "certificate verification failed"
            raise httpx.ConnectError(message)
        return gzip.compress(b"native")

    monkeypatch.setattr(pairs, "_download", download)
    result = pairs.acquire(tmp_path, (pairs.CANDIDATES[0],))
    record = result["cases"]["2l9r"]["v1"]
    assert record["status"] == "present"
    assert "files.pdbj.org" in record["source_url"]
    assert record["attempts"][0]["status"] == "acquisition_failed"
    assert pairs.acquire(tmp_path, (pairs.CANDIDATES[0],)) == result


@pytest.mark.medium
def test_transport_failures_preserve_manifest(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def download(url: str) -> bytes:
        message = "certificate verification failed"
        raise httpx.ConnectError(message)

    monkeypatch.setattr(pairs, "_download", download)
    result = pairs.acquire(tmp_path, (pairs.CANDIDATES[0], pairs.CANDIDATES[1]))
    assert result["cases"]["2l9r"]["v1"]["status"] == "acquisition_failed"
    assert len(result["cases"]["2l9r"]["v1"]["attempts"]) == 2
    assert result["cases"]["2mtx"]["v2"]["status"] == "acquisition_failed"
    assert (tmp_path / "manifest.json").is_file()
    report = pairs.audit(tmp_path, tmp_path, (pairs.CANDIDATES[0],))
    assert report["cases"]["2l9r"]["archive_v2"] == "acquisition_failed"


@pytest.mark.medium
def test_audit_without_manifest_reports_not_acquired(tmp_path: Path) -> None:
    report = pairs.audit(tmp_path, tmp_path, (pairs.CANDIDATES[0],))
    assert report["cases"]["2l9r"]["archive_v2"] == "not_acquired"


@pytest.mark.medium
def test_inventory_saveframe_references_and_multiline_rows(tmp_path: Path) -> None:
    text = (
        "data_example\nsave_assembly\nloop_\n"
        "_Entity_assembly.ID\n_Entity_assembly.Entity_label\n_Entity_assembly.Details\n"
        "1 $entity_1 ?\n2 $entity_2\n;description\ncontinued\n;\nstop_\nsave_\n"
        "save_empty\nloop_\n_Gen_dist_constraint.ID\n_Gen_dist_constraint.Distance_val\n"
        "stop_\nsave_\n"
    )
    path = tmp_path / "archive.str.gz"
    path.write_bytes(gzip.compress(text.encode()))
    result = pairs.star_inventory(path)["categories"]
    assert result["_entity_assembly"]["rows"] == 2
    assert result["_gen_dist_constraint"]["rows"] == 0
    assert result["_gen_dist_constraint"]["column_sets"] == [
        ["_gen_dist_constraint.id", "_gen_dist_constraint.distance_val"]
    ]


@pytest.mark.medium
@pytest.mark.parametrize("body", ["1\nstop_", "1 $entity_1\nsave_"])
def test_inventory_rejects_incomplete_or_unterminated_loop(tmp_path: Path, body: str) -> None:
    path = tmp_path / "bad.str"
    path.write_text("data_x\nsave_a\nloop_\n_Entity_assembly.ID\n_Entity_assembly.Entity_label\n" + body + "\n")
    with pytest.raises(ValueError, match=r"Unaligned STAR loop|Missing STAR loop stop"):
        pairs.star_inventory(path)


@pytest.mark.medium
@pytest.mark.parametrize("candidate", pairs.CANDIDATES, ids=lambda candidate: candidate.pdb_id)
def test_retained_pdbj_star_inventory(candidate: pairs.Candidate) -> None:
    root = Path(__file__).resolve().parents[1]
    conversion = f"C_{candidate.pdbj_conversion}"
    path = (
        root
        / "scientific-review"
        / "cases"
        / candidate.review_case
        / "outputs"
        / "pdbj"
        / conversion
        / "download"
        / f"{conversion}_nmr-data.str"
    )
    inventory = pairs.star_inventory(path)
    assert inventory["data_blocks"] == 1
    assert inventory["categories"]["_entity_assembly"]["rows"] > 0
