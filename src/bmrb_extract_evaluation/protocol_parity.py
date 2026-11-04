"""Redacted HTTP protocol evidence and semantic browser/CLI comparison.

Never persist authorization headers, cookies, session tokens or raw request bodies.
HAR files are sensitive and should be kept private.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections.abc import Callable
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

VOLATILE = {"token", "session", "session_id", "conversion_id", "csrf", "csrf_token",
            "cookie", "authorization", "set-cookie", "timestamp", "created_at", "updated_at", "secret", "secret_key", "password", "api_key", "access_key", "refresh_token"}
IGNORED_ENDPOINTS = {"/api/progress", "/api/download", "/api/versions"}
PROCESS_ENDPOINTS = {"/api/new_consent", "/api/session", "/api/upload", "/api/upload_files", "/api/process"}
HEX = re.compile(r"^[a-fA-F0-9]{64}$")


def clean(value: object) -> object:
    """Keep semantic fields only, recursively stripping secrets and volatile IDs."""
    if isinstance(value, dict):
        return {str(k): clean(v) for k, v in sorted(value.items())
                if str(k).lower() not in VOLATILE and not str(k).lower().endswith(("_token", "_secret", "_password"))}
    if isinstance(value, list):
        return [clean(v) for v in value]
    if isinstance(value, str):
        if HEX.fullmatch(value):
            return value.lower()
        return value
    return value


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
            uploads.append({"field": key, "name": Path(filename.group(1).replace("\\", "/")).name,
                            "size": len(payload), "sha256": hashlib.sha256(payload).hexdigest()})
        else:
            fields[key] = payload.decode("utf-8", errors="replace")
    if uploads:
        fields["uploads"] = uploads
    return fields


def _form_values(body: bytes, content_type: str) -> dict:
    if "application/x-www-form-urlencoded" in content_type:
        return dict(parse_qsl(body.decode("utf-8", errors="replace"), keep_blank_values=True))
    if "application/json" in content_type:
        try:
            value = json.loads(body)
            return value if isinstance(value, dict) else {"json": value}
        except ValueError:
            return {"body_sha256": hashlib.sha256(body).hexdigest()}
    if "multipart/form-data" in content_type:
        return _multipart_values(body, content_type)
    return {"body_sha256": hashlib.sha256(body).hexdigest()} if body else {}


def normalize(method: str, url: str, content_type: str = "", body: bytes = b"") -> dict:
    parsed = urlsplit(url)
    path = parsed.path.rstrip("/")
    query = dict(parse_qsl(parsed.query, keep_blank_values=True))
    fields = _form_values(body, content_type)
    return {"method": method.upper(), "path": path,
            "query": clean(query), "payload": clean(fields)}


def httpx_hooks(output: Path) -> dict[str, list[Callable[..., None]]]:
    """Return HTTPX request/response hooks. No raw credentials are written."""
    output.parent.mkdir(parents=True, exist_ok=True)
    def request_hook(request):
        # read() buffers the body so HTTPX can still send it afterward.
        body = request.read()
        record = normalize(request.method, str(request.url),
                           request.headers.get("content-type", ""), body)
        with output.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({"kind": "request", **record}, sort_keys=True) + "\n")
    def response_hook(response):
        with output.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({"kind": "response", "method": response.request.method,
                                     "path": response.request.url.path,
                                     "status": response.status_code}, sort_keys=True) + "\n")
    return {"request": [request_hook], "response": [response_hook]}


def read_har(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    rows = []
    for entry in data["log"]["entries"]:
        request = entry["request"]
        url = request["url"]
        if not urlsplit(url).path.startswith("/api/"):
            continue
        post = request.get("postData") or {}
        mime = post.get("mimeType", "")
        if "text" in post:
            body = post["text"].encode("utf-8")
            record = normalize(request["method"], url, mime, body)
        elif "params" in post:
            fields = {}
            uploads = []
            for p in post["params"]:
                if "fileName" in p:
                    uploads.append({"field": p["name"], "name": Path(p["fileName"]).name})
                else:
                    fields[p["name"]] = p.get("value", "")
            if uploads:
                fields["uploads"] = uploads
            record = {"method": request["method"].upper(), "path": urlsplit(url).path,
                      "query": clean(dict(parse_qsl(urlsplit(url).query))),
                      "payload": clean(fields)}
        else:
            record = normalize(request["method"], url)
        rows.append(record)
    return rows


def read_trace(path: Path) -> list[dict]:
    return [row for line in path.read_text(encoding="utf-8").splitlines()
            if (row := json.loads(line)).get("kind") == "request"]


def significant(rows: list[dict]) -> list[dict]:
    """Exclude repeated progress/download polling, retaining workflow requests."""
    return [row for row in rows if row["path"] in PROCESS_ENDPOINTS]


def compare(browser: list[dict], cli: list[dict]) -> dict:
    a, b = significant(browser), significant(cli)
    differences = []
    for i in range(max(len(a), len(b))):
        left = a[i] if i < len(a) else None
        right = b[i] if i < len(b) else None
        if left != right:
            differences.append({"index": i, "browser": left, "cli": right})
    return {"equivalent": not differences, "browser_requests": len(a),
            "cli_requests": len(b), "differences": differences}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--har", type=Path, required=True)
    parser.add_argument("--trace", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = compare(read_har(args.har), read_trace(args.trace))
    rendered = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0 if report["equivalent"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
