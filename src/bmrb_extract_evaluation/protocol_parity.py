"""Redacted HTTP protocol evidence and semantic browser/CLI comparison.

Never persist authorization headers, cookies, session tokens or raw request bodies.
HAR files are sensitive and should be kept private.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import TYPE_CHECKING
from urllib.parse import parse_qsl, urlsplit

from bmrb_extract_evaluation.protocol_effective import compare_effective

if TYPE_CHECKING:
    from collections.abc import Callable

VOLATILE = {
    "token",
    "session",
    "session_id",
    "conversion_id",
    "csrf",
    "csrf_token",
    "cookie",
    "authorization",
    "set-cookie",
    "timestamp",
    "created_at",
    "updated_at",
    "secret",
    "secret_key",
    "password",
    "api_key",
    "access_key",
    "refresh_token",
}
IGNORED_ENDPOINTS = {"/api/progress", "/api/download", "/api/versions"}
PROCESS_ENDPOINTS = {"/api/new_consent", "/api/session", "/api/upload", "/api/upload_files", "/api/process"}
HEX = re.compile(r"^[a-fA-F0-9]{64}$")


def clean(value: object) -> object:
    """Keep semantic fields only, recursively stripping secrets and volatile IDs."""
    if isinstance(value, dict):
        return {
            str(k): clean(v)
            for k, v in sorted(value.items())
            if str(k).lower() not in VOLATILE and not str(k).lower().endswith(("_token", "_secret", "_password"))
        }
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
    return {"method": method.upper(), "path": path, "query": clean(query), "payload": clean(fields)}


def httpx_hooks(output: Path) -> dict[str, list[Callable[..., None]]]:
    """Return HTTPX request/response hooks. No raw credentials are written."""
    output.parent.mkdir(parents=True, exist_ok=True)

    def request_hook(request):
        # read() buffers the body so HTTPX can still send it afterward.
        body = request.read()
        record = normalize(request.method, str(request.url), request.headers.get("content-type", ""), body)
        with output.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps({"kind": "request", **record}, sort_keys=True) + "\n")

    def response_hook(response):
        with output.open("a", encoding="utf-8") as stream:
            stream.write(
                json.dumps(
                    {
                        "kind": "response",
                        "method": response.request.method,
                        "path": response.request.url.path,
                        "status": response.status_code,
                    },
                    sort_keys=True,
                )
                + "\n"
            )

    return {"request": [request_hook], "response": [response_hook]}


def _attached_bytes(har_path: Path, reference: object) -> bytes | None:
    """Read a Playwright HAR attachment without permitting path traversal."""
    if not isinstance(reference, str) or not reference:
        return None
    root = har_path.resolve().parent
    candidate = (root / reference).resolve()
    if not candidate.is_relative_to(root) or not candidate.is_file():
        return None
    return candidate.read_bytes()


def _safe_json(body: bytes | None) -> object:
    if body is None:
        return None
    try:
        return json.loads(body)
    except (UnicodeDecodeError, ValueError):
        return None


def _har_body(path: Path, data: dict) -> bytes | None:
    attachment = _attached_bytes(path, data.get("_file"))
    if attachment is not None:
        return attachment
    text = data.get("text")
    return text.encode("utf-8") if isinstance(text, str) and text else None


def _inventory(raw: object) -> list[dict] | None:
    if not isinstance(raw, dict) or not isinstance(raw.get("files"), list):
        return None
    entries = []
    for item in raw["files"]:
        if not isinstance(item, dict):
            continue
        entries.append({key: item[key] for key in ("ordinal", "file_type", "name", "size", "sha256") if key in item})
    return entries


def read_har(path: Path) -> list[dict]:
    """Read HAR and content attachments; only project safe field subsets."""
    data = json.loads(path.read_text(encoding="utf-8"))
    rows = []
    for entry in data["log"]["entries"]:
        request = entry["request"]
        url = request["url"]
        endpoint = urlsplit(url).path
        if not endpoint.startswith("/api/"):
            continue
        method = request["method"]
        post = request.get("postData") or {}
        mime = post.get("mimeType", "")
        body = _har_body(path, post)
        if body is not None:
            record = normalize(method, url, mime, body)
        elif isinstance(post.get("params"), list):
            # HAR form metadata is partial evidence, not captured file bytes.
            fields: dict[str, object] = {}
            uploads: list[dict[str, object]] = []
            for param in post["params"]:
                if not isinstance(param, dict) or not isinstance(param.get("name"), str):
                    continue
                name = param["name"]
                if "fileName" in param:
                    filename = param["fileName"]
                    if isinstance(filename, str):
                        uploads.append({"field": name, "name": Path(filename.replace("\\", "/")).name})
                elif isinstance(param.get("value"), str):
                    fields[name] = param["value"]
            if uploads:
                fields["uploads"] = uploads
            record = normalize(method, url)
            record["payload"] = clean(fields)
            if method.upper() in {"POST", "PATCH", "PUT"}:
                record["body_unavailable"] = True
        else:
            record = normalize(method, url)
            # An absent POST/PATCH body cannot establish semantic equality.
            if method.upper() in {"POST", "PATCH", "PUT"}:
                record["body_unavailable"] = True
        response = entry.get("response") or {}
        record["status"] = response.get("status")
        if method == "GET" and endpoint in {"/api/upload_files", "/api/session"}:
            raw = _safe_json(_har_body(path, response.get("content") or {}))
            if endpoint == "/api/upload_files":
                inventory = _inventory(raw)
                if inventory is not None:
                    record["inventory"] = inventory
            elif isinstance(raw, dict):
                target = raw.get("target_depsys")
                if isinstance(target, str):
                    record["session_target"] = target
        rows.append(record)
    return rows


def read_trace(path: Path) -> list[dict]:
    """Join response statuses to requests without retaining arbitrary fields."""
    rows: list[dict] = []
    pending: list[dict] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        raw = json.loads(line)
        if raw.get("kind") == "request":
            item = {
                "method": raw["method"],
                "path": raw["path"],
                "query": clean(raw.get("query") or {}),
                "payload": clean(raw.get("payload") or {}),
            }
            rows.append(item)
            pending.append(item)
        elif raw.get("kind") == "response":
            match = next(
                (item for item in pending if item["method"] == raw.get("method") and item["path"] == raw.get("path")),
                None,
            )
            if match is not None:
                match["status"] = raw.get("status")
                pending.remove(match)
    return rows


def compare(browser: list[dict], cli: list[dict]) -> dict:
    """Compare effective upload state; mark missing evidence inconclusive."""
    return compare_effective(browser, cli)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--har", type=Path, required=True)
    parser.add_argument("--trace", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not args.har.is_file() or not args.trace.is_file():
        parser.error("Both --har and --trace must refer to existing files")
    report = compare(read_har(args.har), read_trace(args.trace))
    rendered = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return {"equivalent": 0, "inconclusive": 2, "mismatch": 1}[report["status"]]


if __name__ == "__main__":
    raise SystemExit(main())
