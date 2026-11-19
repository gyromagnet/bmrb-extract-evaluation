#!/usr/bin/env python3
"""Verify all archived input/parent files offline; no network or hosted submissions."""
import csv
import hashlib
from pathlib import Path
import sys

root = Path(__file__).resolve().parent
with (root / "file-detail-manifest.csv").open(newline="", encoding="utf-8") as stream:
    records = list(csv.DictReader(stream))
good = pending = errors = 0
for record in records:
    local = root / record["candidate"] / record["relative_path"]
    if not local.is_file():
        errors += 1
        print("MISSING", local)
        continue
    actual = hashlib.sha256(local.read_bytes()).hexdigest()
    expected = record["sha256"]
    if expected:
        if actual == expected:
            good += 1
        else:
            errors += 1
            print("MISMATCH", local, expected, actual)
    else:
        pending += 1
        print("SHA256-UNRECORDED", actual, local)
print(f"verified={good} unrecorded={pending} errors={errors}")
sys.exit(1 if errors else 0)
