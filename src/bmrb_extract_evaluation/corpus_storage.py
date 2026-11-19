"""Offline integrity check for path-preserving historical corpus links."""

from __future__ import annotations

import argparse
import csv
import hashlib
import sys
from pathlib import Path

_FIELDS = ("path", "target_path", "relative_target", "original_git_blob_sha1", "original_bytes")


def _repo_path(value: str, *, allow_parent: bool = False) -> Path:
    """Require a repository-relative POSIX path with no ambiguous components."""
    parts = value.split("/")
    if not value or value.startswith("/") or "\\" in value or any(part in ("", ".") for part in parts):
        message = f"invalid relative path: {value!r}"
        raise ValueError(message)
    if not allow_parent and ".." in parts:
        message = f"parent traversal in manifest path: {value!r}"
        raise ValueError(message)
    return Path(value)


def _git_blob_sha1(data: bytes) -> str:
    header = f"blob {len(data)}".encode("ascii") + bytes([0])
    return hashlib.sha1(header + data, usedforsecurity=False).hexdigest()


def _check_link(root: Path, row: dict[str, str], cache: dict[Path, tuple[int, str]]) -> str | None:
    """Check link target, repository confinement, original size and Git content hash."""
    label = row["path"]
    try:
        source = root / _repo_path(label)
        target = root / _repo_path(row["target_path"])
        relative = row["relative_target"]
        _repo_path(relative, allow_parent=True)
        if not source.is_symlink():
            return f"{label}: expected a symbolic link"
        if source.readlink().as_posix() != relative:
            return f"{label}: symbolic link target differs from inventory"
        if target.is_symlink():
            return f"{label}: canonical target must be a regular file, not another link"
        resolved_target = target.resolve(strict=True)
        resolved_source = (source.parent / relative).resolve(strict=True)
        if not resolved_target.is_relative_to(root) or resolved_source != resolved_target:
            return f"{label}: link escapes repository or targets the wrong artifact"
        if not resolved_target.is_file():
            return f"{label}: canonical target is not a regular file"
        if resolved_target not in cache:
            data = resolved_target.read_bytes()
            cache[resolved_target] = len(data), _git_blob_sha1(data)
        size, blob_sha = cache[resolved_target]
        if size != int(row["original_bytes"]) or blob_sha != row["original_git_blob_sha1"]:
            return f"{label}: canonical content does not match the original Git blob"
    except (OSError, ValueError) as exc:
        return f"{label}: {exc}"
    return None


def verify_repository(root: Path) -> list[str]:
    """Return all corpus link integrity errors without modifying evidence."""
    root = root.resolve(strict=True)
    index = root / "docs" / "corpus-storage-map.csv"
    with index.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    cache: dict[Path, tuple[int, str]] = {}
    errors: list[str] = []
    seen: set[str] = set()
    for number, raw_row in enumerate(rows, start=2):
        row = {key: raw_row.get(key) or "" for key in _FIELDS}
        if not all(row.values()):
            errors.append(f"corpus-storage-map.csv:{number}: missing required field")
            continue
        key = row["path"]
        if key in seen:
            errors.append(f"{key}: duplicate link inventory entry")
        seen.add(key)
        error = _check_link(root, row, cache)
        if error is not None:
            errors.append(error)
    return errors


def main() -> int:
    """Verify the checked-out corpus in place, without network access."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    errors = verify_repository(args.root)
    for error in errors:
        print(f"ERROR {error}", file=sys.stderr)
    if errors:
        print(f"corpus storage verification failed: {len(errors)} errors", file=sys.stderr)
        return 1
    print("corpus storage verified: all recorded symlinks and original bytes match")
    return 0


if __name__ == "__main__":
    sys.exit(main())
