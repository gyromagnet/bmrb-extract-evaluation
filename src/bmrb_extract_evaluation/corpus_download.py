"""Bounded ZIP retention with atomic publication and immutable retry evidence."""

from __future__ import annotations

import hashlib
import io
import stat
import tempfile
import zipfile
from pathlib import Path

MAX_FILE_BYTES = 100_000_000
MAX_TOTAL_BYTES = 250_000_000
MAX_ENTRIES = 1000


def retain_archive(content: bytes, folder: Path) -> dict:
    """Validate the entire archive before publishing a new evidence directory."""
    if folder.exists():
        return {"status": "unavailable", "reason": "EvidenceAlreadyExists"}
    folder.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".download-", dir=folder.parent) as temporary:
        staging = Path(temporary) / "evidence"
        staging.mkdir()
        files = []
        total = 0
        names: set[str] = set()
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            entries = archive.infolist()
            if len(entries) > MAX_ENTRIES:
                return {"status": "unavailable", "reason": "ArchiveEntryLimit"}
            for item in entries:
                path = Path(item.filename)
                mode = item.external_attr >> 16
                if _unsafe_path(path, item.filename, mode) or str(path) in names:
                    return {"status": "unavailable", "reason": "UnsafeArchivePath"}
                names.add(str(path))
                if item.is_dir():
                    continue
                total += item.file_size
                if item.file_size > MAX_FILE_BYTES or total > MAX_TOTAL_BYTES:
                    return {"status": "unavailable", "reason": "ArchiveSizeLimit"}
                destination = staging / path
                destination.parent.mkdir(parents=True, exist_ok=True)
                files.append(_extract_file(archive, item, destination, path))

        if not files:
            return {"status": "unavailable", "reason": "EmptyArchive"}
        (staging / "download.zip").write_bytes(content)
        # rename publishes only a fully validated extraction. Existing nonempty
        # evidence cannot be replaced, including when a competing retry wins.
        staging.rename(folder)
    return {
        "status": "downloaded",
        "files": files,
        "archive": {"path": "download.zip", "sha256": hashlib.sha256(content).hexdigest(), "size": len(content)},
    }


def _unsafe_path(path: Path, name: str, mode: int) -> bool:
    traversal = path.is_absolute() or ".." in path.parts or "\\" in name or ":" in name
    reserved = not path.parts or path.parts[0] == "download.zip"
    return traversal or reserved or stat.S_ISLNK(mode)


def _extract_file(archive: zipfile.ZipFile, item: zipfile.ZipInfo, destination: Path, path: Path) -> dict:
    digest = hashlib.sha256()
    size = 0
    with archive.open(item) as source, destination.open("xb") as output:
        while chunk := source.read(65536):
            size += len(chunk)
            if size > item.file_size or size > MAX_FILE_BYTES:
                msg = "ArchiveSizeLimit"
                raise ValueError(msg)
            output.write(chunk)
            digest.update(chunk)
    return {"path": str(path), "sha256": digest.hexdigest(), "size": size}
