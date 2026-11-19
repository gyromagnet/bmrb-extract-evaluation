"""Verify archived BMRB-Extract evidence, using only local Git objects.

This is an explicit, potentially expensive offline check. Full archive objects
must be present in the local clone; it never downloads or submits data.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "scientific-review" / "cases"
ARCHIVE = "3840fd7bac8489d31f57210ee8022080c179ca2f"


def git(*args: str) -> bytes:
    """Run read-only Git plumbing against this checkout."""
    completed = subprocess.run(
        ["git", *args], cwd=ROOT, capture_output=True, check=True
    )
    return completed.stdout


def archive_tree() -> dict[str, str]:
    """Map archived original paths to their exact Git blob identities."""
    rows = git("ls-tree", "-r", "-z", "--full-tree", ARCHIVE).split(bytes([0]))
    index: dict[str, str] = {}
    for raw in rows:
        if not raw:
            continue
        header, path = raw.split(bytes([9]), maxsplit=1)
        mode, kind, sha = header.decode("ascii").split()
        if kind == "blob" and mode == "100644":
            index[path.decode("utf-8")] = sha
    return index


def archived_blob_hashes(sha: str) -> tuple[int, str, str]:
    """Return size, content SHA-256 and recomputed Git blob identity."""
    content = git("cat-file", "blob", sha)
    original = hashlib.sha1(
        f"blob {len(content)}".encode("ascii") + bytes([0]) + content,
        usedforsecurity=False,
    ).hexdigest()
    return len(content), hashlib.sha256(content).hexdigest(), original


def main() -> int:
    """Validate archive paths, bytes and all recorded source/output SHA-256s."""
    try:
        index = archive_tree()
    except subprocess.CalledProcessError as exc:
        print(f"Archive commit is not available locally: {exc}")
        print("Fetch the repository's archive history before running this check.")
        return 2

    errors: list[str] = []
    cache: dict[str, tuple[int, str, str]] = {}
    examined = 0
    cases = 0
    for case in sorted(CASES.iterdir()):
        if not case.is_dir():
            continue
        cases += 1
        manifest = json.loads((case / "manifest.json").read_text(encoding="utf-8"))
        if manifest["archive"]["commit"] != ARCHIVE:
            errors.append(f"{case.name}: wrong pinned archive revision")
            continue

        submission = json.loads(
            (case / "records/submission.json").read_text(encoding="utf-8")
        )
        inputs = {
            f"scientific-review/cases/{case.name}/{row['path']}": row["sha256"]
            for row in submission["upload_plan"]
        }
        expected: dict[str, str] = dict(inputs)
        for attempt in manifest["attempts"]:
            metadata = json.loads(
                (case / attempt["manifest"]).read_text(encoding="utf-8")
            )
            prefix = attempt["original_path"].removesuffix("/manifest.json") + "/"
            for row in metadata["files"]:
                path = prefix + row["path"]
                if path in expected and expected[path] != row["sha256"]:
                    errors.append(f"{path}: conflicting recorded SHA-256")
                expected[path] = row["sha256"]

        objects = [*manifest["inputs"]]
        for attempt in manifest["attempts"]:
            objects.extend(attempt["objects"])
        for item in objects:
            path = item["path"]
            examined += 1
            sha = item["git_blob_sha1"]
            if index.get(path) != sha:
                errors.append(f"{path}: archive path or blob identity differs")
                continue
            try:
                if sha not in cache:
                    cache[sha] = archived_blob_hashes(sha)
            except subprocess.CalledProcessError:
                errors.append(f"{path}: archived blob is unavailable")
                continue
            size, actual256, actual1 = cache[sha]
            if size != item["bytes"] or actual1 != sha:
                errors.append(f"{path}: archived byte count or Git hash differs")
            wanted256 = expected.get(path)
            if not wanted256:
                errors.append(f"{path}: source/output SHA-256 not recorded")
            elif actual256 != wanted256:
                errors.append(f"{path}: archived SHA-256 differs from manifest")

    for error in errors:
        print(f"ERROR {error}")
    print(f"cases={cases} artifacts={examined} unique_blobs={len(cache)} errors={len(errors)}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
