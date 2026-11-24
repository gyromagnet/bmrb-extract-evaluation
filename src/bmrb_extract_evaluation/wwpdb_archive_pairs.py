"""Acquire public wwPDB original-format and harmonized restraint pairs.

This is archival evidence triage, not a scientific preservation certificate.
No BMRB-Extract service is contacted, and existing files are not overwritten.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import tempfile
import zlib
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from http import HTTPStatus
from pathlib import Path

import httpx

from bmrb_extract_evaluation.corpus_shift_preservation import Token, _Lexer
from bmrb_extract_evaluation.packet_semantics import _star_loop

MAX_COMPRESSED_BYTES = 32 * 1024 * 1024
MAX_UNCOMPRESSED_BYTES = 256 * 1024 * 1024
ARCHIVE_ROOT = "https://files.wwpdb.org/pub/pdb/data/structures/divided"
MIRROR_ROOT = "https://files.pdbj.org/pub/pdb/data/structures/divided"
DOWNLOAD_TIMEOUT = 40


@dataclass(frozen=True)
class Candidate:
    pdb_id: str
    bmrb_id: str
    review_case: str
    pdbj_conversion: int
    v2_listed: bool


# v2_listed reflects the publicly browsable divided/nmr_restraints_v2 index
# checked 2026-11-23, not an assertion about any particular deposited packet.
CANDIDATES = (
    Candidate("2l9r", "17484", "cns-2l9r", 8000315, v2_listed=True),
    Candidate("2mtx", "25190", "biosym-2mtx", 8000330, v2_listed=True),
    Candidate("6svc", "34432", "cyana-6svc", 8000316, v2_listed=True),
    Candidate("2n7h", "25334", "aria-restraint-xml-2n7h", 8000332, v2_listed=True),
    Candidate("2bug", "6696", "aria-restraints-2bug", 8000329, v2_listed=True),
    Candidate("7uv4", "31016", "xplor-7uv4", 8000320, v2_listed=False),
)


def source_url(candidate: Candidate, version: str) -> str:
    """Construct the documented divided archive URLs, not service endpoints."""
    folder = candidate.pdb_id[1:3]
    if version == "v1":
        return f"{ARCHIVE_ROOT}/nmr_restraints/{folder}/{candidate.pdb_id}.mr.gz"
    if version == "v2":
        return f"{ARCHIVE_ROOT}/nmr_restraints_v2/{folder}/{candidate.pdb_id}_mr.str.gz"
    message = f"Unknown archive version: {version}"
    raise ValueError(message)


def digest(data: bytes) -> str:
    """Return a SHA-256 identity of the exact supplied bytes."""
    return hashlib.sha256(data).hexdigest()


def gzip_inventory(raw: bytes) -> dict[str, int | str]:
    """Check actual gzip integrity and bound decompression memory."""
    if len(raw) > MAX_COMPRESSED_BYTES:
        message = "Compressed archive exceeds byte limit"
        raise ValueError(message)
    decoder = zlib.decompressobj(wbits=31)
    plain = decoder.decompress(raw, MAX_UNCOMPRESSED_BYTES + 1)
    if len(plain) > MAX_UNCOMPRESSED_BYTES or decoder.unconsumed_tail:
        message = "Decompressed archive exceeds byte limit"
        raise ValueError(message)
    plain += decoder.flush()
    if not decoder.eof or decoder.unused_data:
        message = "Incomplete gzip or unexpected trailing archive data"
        raise ValueError(message)
    if len(plain) > MAX_UNCOMPRESSED_BYTES:
        message = "Decompressed archive exceeds byte limit"
        raise ValueError(message)
    return {
        "compressed_bytes": len(raw),
        "compressed_sha256": digest(raw),
        "decompressed_bytes": len(plain),
        "decompressed_sha256": digest(plain),
    }


def _download(url: str) -> bytes:
    """Use a bounded HTTPS request with the client's normal certificate verification."""
    if not url.startswith((ARCHIVE_ROOT + "/", MIRROR_ROOT + "/")):
        message = f"Unapproved archive URL: {url}"
        raise ValueError(message)
    data = bytearray()
    with httpx.stream(
        "GET",
        url,
        headers={"User-Agent": "bmrb-extract-evaluation/0.1 (public archive research)"},
        timeout=DOWNLOAD_TIMEOUT,
        follow_redirects=False,
    ) as response:
        response.raise_for_status()
        for chunk in response.iter_bytes():
            data.extend(chunk)
            if len(data) > MAX_COMPRESSED_BYTES:
                message = "Downloaded archive exceeds byte limit"
                raise ValueError(message)
    return bytes(data)


def _download_from_mirrors(url: str) -> tuple[bytes | None, str, list[dict[str, str]]]:
    """Record each failed HTTPS attempt; never bypass certificate verification."""
    attempts: list[dict[str, str]] = []
    mirror = url.replace(ARCHIVE_ROOT, MIRROR_ROOT, 1)
    for candidate_url in (url, mirror):
        try:
            data = _download(candidate_url)
            gzip_inventory(data)
        except httpx.HTTPStatusError as exc:
            status = "http_404" if exc.response.status_code == HTTPStatus.NOT_FOUND else "http_error"
            attempts.append({"url": candidate_url, "status": status, "error": str(exc)})
        except (httpx.RequestError, ValueError, zlib.error) as exc:
            attempts.append({"url": candidate_url, "status": "acquisition_failed", "error": str(exc)})
        else:
            return data, candidate_url, attempts
    return None, url, attempts


def _write_new(path: Path, data: bytes) -> None:
    """Publish only a completely validated new file; never replace evidence."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".acquire-", delete=False) as stream:
        temporary = Path(stream.name)
        stream.write(data)
    try:
        # Exclusive hard-link publishing is atomic and preserves prior evidence.
        os.link(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def _entry(path: Path, url: str, previous: dict | None) -> dict:
    raw = path.read_bytes()
    identity = gzip_inventory(raw)
    if (
        previous
        and previous.get("status") == "present"
        and previous.get("compressed_sha256") != identity["compressed_sha256"]
    ):
        message = f"Acquired file changed since prior manifest: {path}"
        raise ValueError(message)
    return {
        "status": "present",
        "source_url": url,
        "file": path.name,
        "retrieved_at": (
            previous.get("retrieved_at")
            if previous and previous.get("status") == "present"
            else datetime.now(UTC).isoformat()
        ),
        **identity,
    }


def _acquire_archive(candidate: Candidate, folder: Path, version: str, prior: dict | None) -> dict:
    """Acquire or revalidate one archive, preserving its actual source URL."""
    url = source_url(candidate, version)
    if version == "v2" and not candidate.v2_listed:
        return {"status": "not_listed", "source_url": url}
    filename = f"{candidate.pdb_id}.mr.gz" if version == "v1" else f"{candidate.pdb_id}_mr.str.gz"
    path = folder / filename
    if path.is_symlink() or (path.exists() and not path.is_file()):
        message = f"Unsafe archive path: {path}"
        raise ValueError(message)
    if path.exists():
        if not prior or prior.get("status") != "present":
            message = f"Existing archive has no acquisition provenance: {path}"
            raise ValueError(message)
        entry = _entry(path, prior["source_url"], prior)
        if "attempts" in prior:
            entry["attempts"] = prior["attempts"]
        return entry

    data, retrieved_url, attempts = _download_from_mirrors(url)
    if data is None:
        missing = all(item["status"] == "http_404" for item in attempts)
        status = "http_404" if missing else "acquisition_failed"
        return {"status": status, "source_url": url, "attempts": attempts}
    _write_new(path, data)
    entry = _entry(path, retrieved_url, prior)
    entry["attempts"] = attempts
    return entry


def acquire(root: Path, selected: tuple[Candidate, ...]) -> dict:
    """Fetch only published public archives, retaining missingness explicitly."""
    root.mkdir(parents=True, exist_ok=True)
    manifest_path = root / "manifest.json"
    old = json.loads(manifest_path.read_text()) if manifest_path.is_file() else {}
    cases = dict(old.get("cases", {}))
    for candidate in selected:
        previous = cases.get(candidate.pdb_id, {})
        items = {
            version: _acquire_archive(candidate, root / candidate.pdb_id, version, previous.get(version))
            for version in ("v1", "v2")
        }
        cases[candidate.pdb_id] = {
            "bmrb_id": candidate.bmrb_id,
            "review_case": candidate.review_case,
            "pdbj_conversion": candidate.pdbj_conversion,
            "scientific_verdict": "not_evaluated",
            **items,
        }
    result = {"schema_version": 1, "cases": cases}
    data = (json.dumps(result, indent=2, sort_keys=True) + "\n").encode()
    with tempfile.NamedTemporaryFile(dir=root, prefix=".manifest-", delete=False) as stream:
        tmp = Path(stream.name)
        stream.write(data)
    tmp.replace(manifest_path)
    return result


def _loop_columns(tokens: list[Token], start: int) -> list[str]:
    """Retain the full declared column list, even for a zero-row loop."""
    columns = []
    for token in tokens[start + 1 :]:
        if not token.bare or not token.value.startswith("_"):
            break
        columns.append(token.value.casefold())
    return columns


def star_inventory(path: Path) -> dict:
    """Inventory NMR-STAR loops, including native saveframe references."""
    raw = path.read_bytes()
    if path.suffix == ".gz":
        gzip_inventory(raw)
        raw_text = gzip.decompress(raw)
    else:
        raw_text = raw
    tokens = _Lexer(raw_text.decode("utf-8")).tokenize()
    blocks = 0
    tables: dict[str, dict] = {}
    index = 0
    while index < len(tokens):
        token = tokens[index]
        if token.bare and token.value.casefold().startswith("data_"):
            blocks += 1
        if token.bare and token.value.casefold() == "loop_":
            table, end = _star_loop(tokens, index, path)
            if end >= len(tokens) or not tokens[end].bare or tokens[end].value.casefold() != "stop_":
                message = f"Missing STAR loop stop at line {token.line}"
                raise ValueError(message)
            category = "_" + table.category
            columns = _loop_columns(tokens, index)
            entry = tables.setdefault(category, {"rows": 0, "loops": 0, "column_sets": []})
            entry["rows"] += len(table.rows)
            entry["loops"] += 1
            if columns not in entry["column_sets"]:
                entry["column_sets"].append(columns)
            index = end
        index += 1
    if not blocks:
        message = "No STAR data block found"
        raise ValueError(message)
    return {"sha256": digest(raw), "data_blocks": blocks, "categories": dict(sorted(tables.items()))}


def audit(root: Path, repository: Path, selected: tuple[Candidate, ...]) -> dict:
    """Compare archive shapes to retained PDBj outputs without verdict promotion."""
    manifest_path = root / "manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.is_file() else {"cases": {}}
    cases = {}
    for candidate in selected:
        stored = manifest["cases"].get(candidate.pdb_id, {})
        result: dict = {
            "archive_v1": stored.get("v1", {}).get("status", "not_acquired"),
            "archive_v2": stored.get("v2", {}).get("status", "not_acquired"),
            "scientific_verdict": "not_evaluated",
            "comparability": "different_source_scope",
        }
        v2 = root / candidate.pdb_id / f"{candidate.pdb_id}_mr.str.gz"
        conversion = f"C_{candidate.pdbj_conversion}"
        output = (
            repository
            / "scientific-review"
            / "cases"
            / candidate.review_case
            / "outputs"
            / "pdbj"
            / conversion
            / "download"
            / f"{conversion}_nmr-data.str"
        )
        for label, path in (("archive", v2), ("pdbj", output)):
            if path.exists() and path.is_file() and not path.is_symlink():
                if label == "archive" and stored.get("v2", {}).get("compressed_sha256") != digest(path.read_bytes()):
                    message = f"Archive modified since acquisition: {path}"
                    raise ValueError(message)
                try:
                    result[label] = star_inventory(path)
                except (ValueError, RuntimeError, UnicodeError, OSError) as exc:
                    result[label + "_parse_error"] = str(exc)
            else:
                result[label + "_status"] = "unavailable"
        if "archive" in result and "pdbj" in result:
            a = result["archive"]["categories"]
            b = result["pdbj"]["categories"]
            result["shared_category_rows"] = {
                category: {"archive_v2": a[category]["rows"], "pdbj": b[category]["rows"]}
                for category in sorted(a.keys() & b.keys())
            }
        cases[candidate.pdb_id] = result
    return {
        "schema_version": 1,
        "warning": (
            "Counts and common tags are descriptive, NOT independent proof of preservation. "
            "Version 2 may contain archive-conversion errors."
        ),
        "cases": cases,
    }


def main(argv: list[str] | None = None) -> int:
    """Command-line entry point for offline inventory and public retrieval."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("list", "acquire", "audit"))
    parser.add_argument("--out", type=Path, default=Path("analysis/wwpdb-archive-pairs"))
    parser.add_argument("--repository", type=Path, default=Path())
    parser.add_argument("--only", nargs="*", default=[])
    args = parser.parse_args(argv)
    known = {candidate.pdb_id for candidate in CANDIDATES}
    unknown = set(args.only) - known
    if unknown:
        parser.error(f"Unknown PDB IDs: {', '.join(sorted(unknown))}")
    selected = tuple(c for c in CANDIDATES if not args.only or c.pdb_id in args.only)
    exit_code = 0
    result: object
    if args.action == "list":
        result = [dict(asdict(c), version1_url=source_url(c, "v1"), version2_url=source_url(c, "v2")) for c in selected]
    elif args.action == "acquire":
        acquisition = acquire(args.out, selected)
        result = acquisition
        if any(
            acquisition["cases"][candidate.pdb_id][version]["status"] == "acquisition_failed"
            for candidate in selected
            for version in ("v1", "v2")
        ):
            exit_code = 1
    else:
        result = audit(args.out, args.repository, selected)
    print(json.dumps(result, indent=2, sort_keys=True))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
