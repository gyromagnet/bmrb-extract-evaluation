"""Repair the known 3D XEASY fixture; preserve the pre-fix negative case.

Run from the bmrb-extract-evaluation checkout; no network/Docker needed.
The conversion is intentionally narrow: unrecognized fixture shapes are rejected.
"""

from __future__ import annotations

import argparse
import hashlib
import math
from pathlib import Path

SOURCE = Path("test_files/synthetic/positive/peaks/xeasy/noesy.peaks")
NEGATIVE = Path("test_files/synthetic/negative/peaks/xeasy/noesy_missing_assignments.peaks")
XEASY_COLUMNS = 13
MALFORMED_COLUMNS = 11
EXPECTED_PEAKS = ((1, 8000.0), (2, 4000.0), (3, 2000.0))


def lines_and_format(content: str) -> tuple[list[str], int]:
    rows = [line for line in content.splitlines() if line.strip() and not line.lstrip().startswith("#")]
    if len(rows) != len(EXPECTED_PEAKS):
        msg = f"Expected exactly three source XEASY peaks, found {len(rows)}"
        raise ValueError(msg)
    widths = {len(row.split()) for row in rows}
    if widths not in ({11}, {13}):
        msg = f"Unexpected XEASY row widths: {sorted(widths)} (expected 11 or 13)"
        raise ValueError(msg)
    width = widths.pop()
    for row, (number, volume) in zip(rows, EXPECTED_PEAKS, strict=False):
        fields = row.split()
        if int(fields[0]) != number or not math.isclose(float(fields[6]), volume):
            msg = f"Unexpected row ID/intensity; refusing to rewrite: {row}"
            raise ValueError(msg)
        if width == XEASY_COLUMNS and fields[-2:] != ["0", "0"]:
            msg = f"Already 13 columns but last two are not the expected placeholders: {row}"
            raise ValueError(msg)
    return rows, width


def repair_fixture(root: Path) -> dict[str, str | bool]:
    positive = root / SOURCE
    negative = root / NEGATIVE
    original = positive.read_bytes()
    text = original.decode("utf-8")
    _, width = lines_and_format(text)
    has_header = "# Number of dimensions 3" in text.splitlines()
    if width == XEASY_COLUMNS and has_header:
        if negative.exists():
            _, nw = lines_and_format(negative.read_text(encoding="utf-8"))
            if nw != MALFORMED_COLUMNS:
                msg = "Negative XEASY regression fixture is not the original 11-column shape"
                raise ValueError(msg)
        return {"changed": False, "sha256": hashlib.sha256(original).hexdigest()}
    if width == MALFORMED_COLUMNS and negative.exists() and negative.read_bytes() != original:
        msg = f"{negative} already exists and differs from current malformed source"
        raise FileExistsError(msg)
    # Guard destination before modifying source.
    negative.parent.mkdir(parents=True, exist_ok=True)
    if width == MALFORMED_COLUMNS and not negative.exists():
        negative.write_bytes(original)
    repaired = "\n".join(
        line + " 0 0" if width == MALFORMED_COLUMNS and line.strip() and not line.lstrip().startswith("#") else line
        for line in text.splitlines()
    ) + ("\n" if text.endswith("\n") else "")
    if not has_header:
        repaired = "# Number of dimensions 3\n" + repaired
    rows, new_width = lines_and_format(repaired)
    if new_width != XEASY_COLUMNS or len(rows) != len(EXPECTED_PEAKS):
        msg = "Fixture repair did not produce the declared shape"
        raise ValueError(msg)
    positive.write_bytes(repaired.encode("utf-8"))
    return {"changed": True, "sha256": hashlib.sha256(repaired.encode()).hexdigest()}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", type=Path, default=Path.cwd())
    args = ap.parse_args()
    result = repair_fixture(args.repo)
    print(("Updated" if result["changed"] else "Already fixed") + f": {args.repo / SOURCE}")
    print(f"SHA-256: {result['sha256']}")
    print(f"Negative regression fixture: {args.repo / NEGATIVE}")
    print("Rebuild the official packet manifests before rerunning conversion.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
