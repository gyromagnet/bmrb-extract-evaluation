"""Shared multipart request parser for HTTP traces and browser upload evidence."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path


def _multipart_values(body: bytes, content_type: str) -> dict:
    # Do not retain raw multipart bytes or filenames containing private paths.
    boundary = re.search(r"boundary=(?:\"([^\"]+)\"|([^; ]+))", content_type)
    if not boundary:
        return {"multipart_sha256": hashlib.sha256(body).hexdigest()}
    marker = ("--" + (boundary.group(1) or boundary.group(2))).encode()
    fields: dict[str, object] = {}
    uploads = []
    for raw_chunk in body.split(marker)[1:]:
        chunk = raw_chunk.lstrip(b"\r\n")
        if chunk.startswith(b"--") or b"\r\n\r\n" not in chunk:
            continue
        headers, payload = chunk.split(b"\r\n\r\n", 1)
        payload = payload.removesuffix(b"\r\n")
        h = headers.decode("latin-1")
        name = re.search(r'name="([^"]+)"', h)
        if not name:
            continue
        key = name.group(1)
        filename = re.search(r'filename="([^"]*)"', h)
        if filename:
            uploads.append({
                "field": key,
                "name": Path(filename.group(1).replace("\\", "/")).name,
                "size": len(payload),
                "sha256": hashlib.sha256(payload).hexdigest(),
            })
        else:
            fields[key] = payload.decode("utf-8", errors="replace")
    if uploads:
        fields["uploads"] = uploads
    return fields


