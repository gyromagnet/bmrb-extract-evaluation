#!/usr/bin/env python3
"""Acquire original BMRB PIPP source parents; does not upload to BMRB-Extract."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen

CASES = {
    "30091": {"pdb": "5jyt", "expected": "c13noesy_v25.PCK", "min_frames": 2},
    "30093": {"pdb": "5jyv", "expected": "n15noesy_v8.PCK", "min_frames": 8},
}

def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def get(url: str) -> bytes:
    req = Request(url, headers={"User-Agent": "bmrb-extract-source-corpus/1.0"})
    with urlopen(req, timeout=60) as response:
        return response.read()

def extract_pipp(star: bytes):
    """Yield (saveframe, producer name, exact text span, offset, dimensions)."""
    frames = list(re.finditer(rb"(?m)^save_spectral_peak_list_(\d+)[ \t]*\r?$", star))
    for index, frame in enumerate(frames):
        end = frames[index + 1].start() if index + 1 < len(frames) else len(star)
        segment = star[frame.end():end]
        match = re.search(
            rb"(?ms)^[ \t]*_Spectral_peak_list\.Text_data[ \t]*\r?\n[ \t]*;[ \t]*\r?\n(.*?)[ \t]*\r?\n[ \t]*;[ \t]*(?:\r?\n|$)",
            segment,
        )
        if not match:
            continue
        raw = match.group(1)
        if b"Peak Pick Table" not in raw or b"VARS" not in raw or b"FORMAT" not in raw:
            continue
        original = re.search(rb"File:[ \t]*([\w.\-]+\.PCK)", raw, re.I)
        name = original.group(1).decode("ascii") if original else "unidentified.PCK"
        dimension = re.search(rb"\bDATA\s+DIMCOUNT\s+(\d+)\b", raw)
        if not dimension or int(dimension.group(1)) not in (3, 4):
            raise ValueError(f"Unexpected peak dimension at saveframe {frame.group(1)!r}")
        yield int(frame.group(1)), name, raw, frame.end() + match.start(1), int(dimension.group(1))

def acquire(accession: str, root: Path) -> dict:
    case = CASES[accession]
    pdb = case["pdb"]
    directory = root / f"pipp-{accession}" / "inputs"
    directory.mkdir(parents=True, exist_ok=True)
    urls = {
        f"bmr{accession}_3.str": f"https://bmrb.io/ftp/pub/bmrb/entry_directories/bmr{accession}/bmr{accession}_3.str",
        f"{pdb.upper()}.cif": f"https://files.rcsb.org/download/{pdb.upper()}.cif",
        f"{pdb}.mr.gz": f"https://files.wwpdb.org/pub/pdb/data/structures/divided/nmr_restraints/{pdb[1:3]}/{pdb}.mr.gz",
    }
    parents = []
    for filename, url in urls.items():
        raw = get(url)
        (directory / filename).write_bytes(raw)
        parents.append({"name": filename, "direct_url": url, "size": len(raw), "sha256": sha256(raw), "role": "unchanged_original"})
    star = (directory / f"bmr{accession}_3.str").read_bytes()
    peaks = []
    for sid, original, text, offset, dim in extract_pipp(star):
        filename = f"spectral_peak_list_{sid}--{original}"
        (directory / filename).write_bytes(text)
        peaks.append({
            "filename": filename, "producer_filename": original,
            "saveframe": f"spectral_peak_list_{sid}", "field": "_Spectral_peak_list.Text_data",
            "source_parent": f"bmr{accession}_3.str", "byte_range_half_open": [offset, offset + len(text)],
            "dimensions": dim, "sha256": sha256(text), "size": len(text),
            "warning": "Extracted exact STAR field span; not proven identical to original depositor filesystem bytes",
        })
    if len(peaks) < case["min_frames"] or not any(p["producer_filename"] == case["expected"] for p in peaks):
        raise ValueError(f"Incomplete PIPP extraction for BMRB {accession}: {len(peaks)} saveframes")
    manifest = {
        "accession": accession, "pdb": pdb.upper(), "parents": parents,
        "peak_lists": peaks, "status": "acquired / study correspondence not yet validated",
        "duplicate_warning": "Full parent STAR also contains these peaks. Do not upload parent and extracted peak redundantly without controlled intention.",
        "known_numbering_offset": {"CikA": 612, "KaiB": 200} if accession == "30093" else {},
    }
    (directory.parent / "acquisition-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=Path("source-packets/2026-11-19"))
    parser.add_argument("--accessions", choices=sorted(CASES), nargs="+", default=sorted(CASES))
    args = parser.parse_args()
    for accession in args.accessions:
        result = acquire(accession, args.out)
        print(f"{accession}: {len(result['parents'])} original parents, {len(result['peak_lists'])} PIPP peak tables")
