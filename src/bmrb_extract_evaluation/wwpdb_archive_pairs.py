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
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import gemmi

MAX_COMPRESSED_BYTES = 32 * 1024 * 1024
MAX_UNCOMPRESSED_BYTES = 256 * 1024 * 1024
ARCHIVE_ROOT = "https://files.pdbj.org/pub/pdb/data/structures/divided"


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
    Candidate("2l9r", "17484", "cns-2l9r", 8000315, True),
    Candidate("2mtx", "25190", "biosym-2mtx", 8000330, True),
    Candidate("6svc", "34432", "cyana-6svc", 8000316, True),
    Candidate("2n7h", "25334", "aria-restraint-xml-2n7h", 8000332, True),
    Candidate("2bug", "6696", "aria-restraints-2bug", 8000329, True),
    Candidate("7uv4", "31016", "xplor-7uv4", 8000320, False),
)


def source_url(candidate: Candidate, version: str) -> str:
    """Construct the documented divided archive URLs, not service endpoints."""
    folder = candidate.pdb_id[1:3]
    if version == "v1":
        return f"{ARCHIVE_ROOT}/nmr_restraints/{folder}/{candidate.pdb_id}.mr.gz"
    if version == "v2":
        return f"{ARCHIVE_ROOT}/nmr_restraints_v2/{folder}/{candidate.pdb_id}_mr.str.gz"
    raise ValueError(f"Unknown archive version: {version}")


def digest(data: bytes) -> str:
    """Return a SHA-256 identity of the exact supplied bytes."""
    return hashlib.sha256(data).hexdigest()


def gzip_inventory(raw: bytes) -> dict[str, int | str]:
    """Check actual gzip integrity and bound decompression memory."""
    if len(raw) > MAX_COMPRESSED_BYTES:
        raise ValueError("Compressed archive exceeds byte limit")
    decoder = zlib.decompressobj(wbits=31)
    plain = decoder.decompress(raw, MAX_UNCOMPRESSED_BYTES + 1)
    if len(plain) > MAX_UNCOMPRESSED_BYTES or decoder.unconsumed_tail:
        raise ValueError("Decompressed archive exceeds byte limit")
    plain += decoder.flush()
    if not decoder.eof or decoder.unused_data:
        raise ValueError("Incomplete gzip or unexpected trailing archive data")
    if len(plain) > MAX_UNCOMPRESSED_BYTES:
        raise ValueError("Decompressed archive exceeds byte limit")
    return {
        "compressed_bytes": len(raw),
        "compressed_sha256": digest(raw),
        "decompressed_bytes": len(plain),
        "decompressed_sha256": digest(plain),
    }


def _download(url: str) -> bytes:
    request = Request(url, headers={"User-Agent": "bmrb-extract-evaluation/0.1 (public archive research)"})
    with urlopen(request, timeout=40) as response:  # noqa: S310
        if response.url != url:
            # A changed host or redirect is not covered by the pinned source URL.
            raise ValueError(f"Unexpected archive redirect: {response.url}")
        data = response.read(MAX_COMPRESSED_BYTES + 1)
    if len(data) > MAX_COMPRESSED_BYTES:
        raise ValueError("Downloaded archive exceeds byte limit")
    return data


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
    if previous and previous.get("status") == "present":
        if previous.get("compressed_sha256") != identity["compressed_sha256"]:
            raise ValueError(f"Acquired file changed since prior manifest: {path}")
    return {
        "status": "present",
        "source_url": url,
        "file": path.name,
        "retrieved_at": previous.get("retrieved_at") if previous and previous.get("status") == "present" else datetime.now(UTC).isoformat(),
        **identity,
    }


def acquire(root: Path, selected: tuple[Candidate, ...]) -> dict:
    """Fetch only published public archives, retaining missingness explicitly."""
    root.mkdir(parents=True, exist_ok=True)
    manifest_path = root / "manifest.json"
    old = json.loads(manifest_path.read_text()) if manifest_path.is_file() else {}
    old_cases = old.get("cases", {})
    cases = dict(old_cases)
    for candidate in selected:
        folder = root / candidate.pdb_id
        previous = old_cases.get(candidate.pdb_id, {})
        items = {}
        for version in ("v1", "v2"):
            url = source_url(candidate, version)
            if version == "v2" and not candidate.v2_listed:
                items[version] = {"status": "not_listed", "source_url": url}
                continue
            path = folder / (f"{candidate.pdb_id}.mr.gz" if version == "v1" else f"{candidate.pdb_id}_mr.str.gz")
            if not path.exists():
                try:
                    data = _download(url)
                    gzip_inventory(data)
                    _write_new(path, data)
                except HTTPError as exc:
                    if exc.code != 404:
                        raise
                    items[version] = {"status": "http_404", "source_url": url}
                    continue
            if not path.is_file() or path.is_symlink():
                raise ValueError(f"Unsafe archive path: {path}")
            items[version] = _entry(path, url, previous.get(version))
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
    os.replace(tmp, manifest_path)
    return result


def _walk_items(block, tables: dict[str, dict]):
    """Collect exact STAR loop shape, retaining each saveframe separately."""
    for item in block:
        if item.frame is not None:
            _walk_items(item.frame, tables)
        elif item.loop is not None:
            loop = item.loop
            if not loop.tags:
                continue
            category = loop.tags[0].split(".", maxsplit=1)[0].lower()
            cols = [tag.lower() for tag in loop.tags]
            if any(not tag.startswith(category + ".") for tag in cols):
                raise ValueError(f"Mixed-category STAR loop: {cols}")
            rows = len(loop.values) // len(cols)
            if len(loop.values) % len(cols):
                raise ValueError(f"Incomplete STAR loop: {category}")
            entry = tables.setdefault(category, {"rows": 0, "loops": 0, "column_sets": []})
            entry["rows"] += rows
            entry["loops"] += 1
            if cols not in entry["column_sets"]:
                entry["column_sets"].append(cols)


def star_inventory(path: Path) -> dict:
    """Inventory parsed STAR loop categories; counts are not semantic matches."""
    raw = path.read_bytes()
    text = gzip.decompress(raw).decode("utf-8") if path.suffix == ".gz" else raw.decode("utf-8")
    document = gemmi.cif.read_string(text)
    tables: dict[str, dict] = {}
    for block in document:
        _walk_items(block, tables)
    return {"sha256": digest(raw), "data_blocks": len(document), "categories": dict(sorted(tables.items()))}


def audit(root: Path, repository: Path, selected: tuple[Candidate, ...]) -> dict:
    """Compare archive shapes to retained PDBj outputs without verdict promotion."""
    manifest = json.loads((root / "manifest.json").read_text())
    cases = {}
    for candidate in selected:
        stored = manifest["cases"].get(candidate.pdb_id, {})
        result = {"archive_v1": stored.get("v1", {}).get("status", "not_acquired"),
                  "archive_v2": stored.get("v2", {}).get("status", "not_acquired"),
                  "scientific_verdict": "not_evaluated", "comparability": "different_source_scope"}
        v2 = root / candidate.pdb_id / f"{candidate.pdb_id}_mr.str.gz"
        output = repository / "scientific-review" / "cases" / candidate.review_case / "outputs" / "pdbj" / f"C_{candidate.pdbj_conversion}" / "download" / f"C_{candidate.pdbj_conversion}_nmr-data.str"
        for label, path in (("archive", v2), ("pdbj", output)):
            if path.exists() and path.is_file() and not path.is_symlink():
                if label == "archive" and stored.get("v2", {}).get("compressed_sha256") != digest(path.read_bytes()):
                    raise ValueError(f"Archive modified since acquisition: {path}")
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
    return {"schema_version": 1, "warning": "Counts and common tags are descriptive, NOT independent proof of preservation. Version 2 may contain archive-conversion errors.", "cases": cases}


def main(argv: list[str] | None = None) -> int:
    """Command-line entry point for offline inventory and public retrieval."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("list", "acquire", "audit"))
    parser.add_argument("--out", type=Path, default=Path("analysis/wwpdb-archive-pairs"))
    parser.add_argument("--repository", type=Path, default=Path("."))
    parser.add_argument("--only", nargs="*", default=[])
    args = parser.parse_args(argv)
    known = {candidate.pdb_id for candidate in CANDIDATES}
    unknown = set(args.only) - known
    if unknown:
        parser.error(f"Unknown PDB IDs: {', '.join(sorted(unknown))}")
    selected = tuple(c for c in CANDIDATES if not args.only or c.pdb_id in args.only)
    if args.action == "list":
        result = [dict(asdict(c), version1_url=source_url(c, "v1"), version2_url=source_url(c, "v2")) for c in selected]
    elif args.action == "acquire":
        result = acquire(args.out, selected)
    else:
        result = audit(args.out, args.repository, selected)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
