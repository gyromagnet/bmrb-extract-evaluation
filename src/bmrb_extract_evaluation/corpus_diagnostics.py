"""Read-only PDBj/BMRB report diagnostics for an existing conversion session.

Uses the private token map; never approves results, downloads official ZIPs,
submits conversion jobs, or emits session tokens.
"""

from __future__ import annotations

import argparse
import html
import json
import re
from pathlib import Path

import httpx

from bmrb_extract_evaluation.corpus_compare_run import HOSTS, read_private_tokens

DEFAULT_ROOT = Path("analysis/three-way-corpus")


def strip_html(value: object) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", str(value or "")))).strip()


def redact(value: object) -> object:
    """Remove credential-shaped fields from nested API responses."""
    if isinstance(value, dict):
        return {
            key: redact(item)
            for key, item in value.items()
            if key.lower() not in {"token", "session_token", "auth_token", "authorization", "email", "secret_key"}
        }
    if isinstance(value, list):
        return [redact(item) for item in value]
    return value


def diagnostic(client: httpx.Client, token: str, expected_id: object) -> dict:
    results: dict = {"conversion_id": expected_id, "requests": {}}
    for endpoint in ("session", "progress", "nmr_preview", "output_statistics", "output_files"):
        try:
            response = client.get("/api/" + endpoint, params={"token": token})
            response.raise_for_status()
            payload = response.json()
            if not isinstance(payload, dict):
                msg = "Non-object API response"
                raise ValueError(msg)
            if endpoint == "session":
                conversion_id = payload.get("conversion_id")
                results["requests"][endpoint] = {
                    "conversion_id": conversion_id,
                    "status": payload.get("status"),
                    "expired": payload.get("expired"),
                }
                if str(conversion_id) != str(expected_id):
                    results["error"] = "ConversionIdMismatch"
                    return results
            elif endpoint == "progress":
                results["requests"][endpoint] = {
                    "done": payload.get("done"),
                    "tasks": [
                        {
                            "task": task.get("task"),
                            "status": task.get("status"),
                            "report_status": task.get("report_status"),
                            "report_summary": strip_html(task.get("report_summary")),
                        }
                        for task in payload.get("tasks", [])
                        if isinstance(task, dict)
                    ],
                }
            elif endpoint == "output_files":
                results["requests"][endpoint] = {
                    "files": [
                        {"name": item.get("name"), "file_type": item.get("file_type"), "size": item.get("file_size")}
                        for item in payload.get("files", [])
                        if isinstance(item, dict)
                    ]
                }
            else:
                # Retain response data: may include report-derived diagnostic detail.
                # No token or raw session objects included in public output.
                results["requests"][endpoint] = redact(payload)
        except (httpx.HTTPError, ValueError, json.JSONDecodeError) as exc:
            status = exc.response.status_code if isinstance(exc, httpx.HTTPStatusError) else None
            results["requests"][endpoint] = {"error": type(exc).__name__, "http_status": status}
    return results


def collect(root: Path, fixture: str, runner: str) -> dict:
    checkpoint = json.loads((root / f"{runner}.json").read_text(encoding="utf-8"))
    observed = next((row for row in checkpoint["cases"] if row["path"] == fixture), None)
    if observed is None or observed.get("conversion_id") is None:
        msg = "No conversion ID recorded for requested fixture"
        raise ValueError(msg)
    tokens = read_private_tokens(root / "session-tokens.json")
    token = tokens.get(runner, {}).get(fixture)
    if not token:
        msg = "No private token for requested fixture"
        raise ValueError(msg)
    with httpx.Client(base_url=HOSTS[runner], timeout=45, follow_redirects=False) as client:
        result = diagnostic(client, token, observed["conversion_id"])
    return {
        "site": "PDBj" if runner == "hosted" else "BMRB",
        "fixture": fixture,
        "recorded_validation_status": observed.get("validation_status"),
        **result,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--path", required=True, help="Exact corpus fixture")
    parser.add_argument("--site", choices=("pdbj", "bmrb"), default="pdbj")
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--output", type=Path, help="Optional JSON report destination")
    args = parser.parse_args()
    result = collect(args.root, args.path, "hosted" if args.site == "pdbj" else "dev")
    rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
        print(args.output)
    else:
        print(rendered, end="")


if __name__ == "__main__":
    main()
