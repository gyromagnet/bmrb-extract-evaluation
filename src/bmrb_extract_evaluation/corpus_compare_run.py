"""Execute and compare local and hosted BMRB extraction observations.

Remote runs create new consented sessions and consume server resources. Set
BMRB_EXTRACT_ALLOW_REMOTE=1 explicitly to authorize that action. All
completed records are checkpointed before the next case.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import httpx

from bmrb_extract_evaluation.corpus_conversion import cases, fixture_path
from bmrb_extract_evaluation.corpus_differential import compare, inventory, save
from bmrb_extract_evaluation.corpus_hosted import SITE, api, input_bundle, run_case

HOSTS = {"hosted": SITE, "dev": "https://dev.extract.bmrb.io", "production": "https://extract.bmrb.io"}


def run_local(folder: Path, *, workdir: Path, refresh: bool, only_path: str | None = None) -> None:
    """Run the Docker-backed corpus when needed and normalize the evidence."""
    target = folder / "local.json"
    existing = json.loads(target.read_text(encoding="utf-8")) if target.exists() else {"cases": []}
    if not refresh:
        previous = {item["path"]: item for item in existing["cases"]}
        selected = [only_path] if only_path else [item["path"] for item in inventory()]
        expected = {item["path"]: item["sha256"] for item in inventory()}
        if all(path in previous and previous[path].get("sha256") == expected[path] for path in selected):
            print(f"[compare] local: reusing {only_path or 'full corpus'}", flush=True)
            return
    raw = folder / "local-raw.json"
    cmd = [
        sys.executable,
        "-m",
        "bmrb_extract_evaluation.corpus_conversion",
        "--output",
        str(raw),
        "--workdir",
        str(workdir),
    ]
    if only_path:
        cmd.extend(["--path", only_path])
    print("[compare] running local Docker conversion corpus", flush=True)
    started = time.monotonic()
    subprocess.run(cmd, check=True)
    wall_seconds = round(time.monotonic() - started, 3)

    data = json.loads(raw.read_text(encoding="utf-8"))
    lookup = {item["path"]: item["sha256"] for item in inventory()}
    rows = [
        {**item, "sha256": lookup[item["path"]]}
        for item in data["cases"]
        if item["path"] in lookup and (only_path is None or item["path"] == only_path)
    ]
    if only_path and len(rows) != 1:
        msg = f"Expected one local result for {only_path}, received {len(rows)}"
        raise ValueError(msg)
    if only_path:
        kept = [item for item in existing["cases"] if item["path"] != only_path]
        rows = kept + rows
    save(
        target,
        {
            "cases": rows,
            "images": data.get("images", {}),
            "last_run_wall_seconds": wall_seconds,
            "last_run_path": only_path,
        },
    )


def retain_private_session(folder: Path, runner: str, fixture: str, token: str) -> None:
    """Atomically checkpoint a session token outside public observations."""
    private = folder / "session-tokens.json"
    old = read_private_tokens(private) if private.exists() else {}
    old.setdefault(runner, {})[fixture] = token
    temporary = private.with_name(private.name + ".tmp")
    descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            json.dump(old, stream, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        Path(temporary).replace(private)
    finally:
        temporary.unlink(missing_ok=True)


def run_hosted(
    folder: Path,
    *,
    limit: int | None,
    delay: int,
    timeout: int,
    retry_errors: bool = False,
    runner: str = "hosted",
    site: str | None = None,
    refresh_path: str | None = None,
    only_path: str | None = None,
) -> None:
    """Submit eligible, previously unobserved fixtures sequentially."""
    if runner not in HOSTS:
        msg = f"Unknown hosted target: {runner}"
        raise ValueError(msg)
    output = folder / f"{runner}.json"
    existing = json.loads(output.read_text(encoding="utf-8")) if output.exists() else {"cases": []}
    previous = {item["path"]: item for item in existing["cases"]}
    selected = cases()
    if refresh_path is not None or only_path is not None:
        wanted = refresh_path if refresh_path is not None else only_path
        selected = [case for case in selected if case.path == wanted]
    if limit is not None:
        selected = selected[:limit]
    with httpx.Client(base_url=site or HOSTS[runner], timeout=45.0, follow_redirects=False) as client:
        for number, case in enumerate(selected, 1):
            digest = hashlib.sha256(fixture_path(case.path).read_bytes()).hexdigest()
            saved = previous.get(case.path)
            if (
                refresh_path != case.path
                and saved
                and saved.get("sha256") == digest
                and (saved.get("status") != "pending" and (not retry_errors or saved.get("status") != "error"))
            ):
                continue
            bundle = input_bundle(case)
            target = bundle["target_depsys"]
            if target == "unsupported":
                result = {"status": "unsupported", "error": "No equivalent supported hosted submission bundle"}
            else:
                print(f"[compare] {runner} [{number}/{len(selected)}] {case.path}", flush=True)
                # new_consent is the frontend's session-creation endpoint.
                try:
                    session_started = time.monotonic()
                    created = api(client, "POST", "new_consent", json={})
                    session_seconds = round(time.monotonic() - session_started, 3)
                    token = created.get("token")
                    if not isinstance(token, str) or not token:
                        msg = "Hosted service did not issue a session token"
                        raise ValueError(msg)
                    retain_private_session(folder, runner, case.path, token)
                    result = run_case(client, token, case, timeout, artifact_dir=folder / "artifacts" / runner / digest)
                    result.setdefault("timing", {})["session_create_seconds"] = session_seconds
                except httpx.HTTPStatusError as exc:
                    result = {"status": "error", "error": f"HTTP {exc.response.status_code} during hosted request"}
                except httpx.HTTPError as exc:
                    result = {"status": "error", "error": type(exc).__name__}
                except (ValueError, KeyError) as exc:
                    result = {"status": "error", "error": f"{type(exc).__name__}: {exc}"}
                # No artificial pause after the last selected case.
                if delay and number < len(selected):
                    time.sleep(delay)
            previous[case.path] = {"path": case.path, "sha256": digest, "input_bundle": bundle, **result}
            save(output, {"cases": list(previous.values())})
    print(f"[compare] {runner} cases recorded: {len(previous)}", flush=True)


def backfill_hosted(
    folder: Path, *, runner: str, tokens: dict[str, str], only_path: str | None = None, approve_reviewed: bool = False
) -> dict[str, int]:
    """Fetch artifacts for existing conversions without submitting any new jobs.

    The caller supplies tokens in memory. Never serialize credentials to
    checkpoints, reports, exceptions, or logs.
    """
    if runner not in HOSTS:
        msg = f"Unknown hosted target: {runner}"
        raise ValueError(msg)
    path = folder / f"{runner}.json"
    if not path.is_file():
        return {"downloaded": 0, "unavailable": 0, "skipped": 0}
    from bmrb_extract_evaluation.corpus_hosted import download_artifacts

    payload = json.loads(path.read_text(encoding="utf-8"))
    counts = {"downloaded": 0, "unavailable": 0, "skipped": 0}
    with httpx.Client(base_url=HOSTS[runner], timeout=45.0, follow_redirects=False) as client:
        for row in payload["cases"]:
            if only_path is not None and row["path"] != only_path:
                continue
            token = tokens.get(row["path"])
            if not token or row.get("conversion_id") is None:
                counts["skipped"] += 1
                continue
            existing = row.get("artifacts")
            if isinstance(existing, dict) and existing.get("status") == "downloaded":
                counts["skipped"] += 1
                continue
            try:
                session = api(client, "GET", "session", params={"token": token})
                if session.get("expired") or not session.get("consented"):
                    result = {"status": "unavailable", "reason": "ExpiredOrUnconsented"}
                elif str(session.get("conversion_id")) != str(row["conversion_id"]):
                    result = {"status": "unavailable", "reason": "ConversionIdMismatch"}
                else:
                    artifact_dir = folder / "artifacts" / runner / row["sha256"]
                    result = (
                        download_artifacts(client, token, artifact_dir, approve_reviewed=True)
                        if approve_reviewed
                        else download_artifacts(client, token, artifact_dir)
                    )
            except (httpx.HTTPError, ValueError, KeyError):
                result = {"status": "unavailable", "reason": "SessionRequestFailed"}
            row["artifacts"] = result
            counts["downloaded" if result["status"] == "downloaded" else "unavailable"] += 1
            save(path, payload)
    return counts


def read_private_tokens(path: Path) -> dict[str, dict[str, str]]:
    """Read host-isolated session tokens without writing them to result JSON."""
    if os.name == "posix" and path.stat().st_mode & 0o077:
        msg = "Token map must have permissions 0600 (chmod 600)"
        raise ValueError(msg)
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        msg = "Token map must be a JSON object"
        raise ValueError(msg)
    allowed = {"hosted", "dev"}
    if set(payload) - allowed:
        msg = "Token map contains unknown host names"
        raise ValueError(msg)
    for host, tokens in payload.items():
        if not isinstance(tokens, dict) or not all(
            isinstance(k, str) and isinstance(v, str) and v for k, v in tokens.items()
        ):
            msg = f"Malformed token map for {host}"
            raise ValueError(msg)
    return payload


def _arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("analysis/three-way-corpus"))
    parser.add_argument("--workdir", type=Path, default=Path("/tmp/bmrb-corpus-work"))
    parser.add_argument("--offline", action="store_true", help="Compare existing evidence without execution")
    parser.add_argument(
        "--backfill", action="store_true", help="Download prior results only; never create conversion jobs"
    )
    parser.add_argument(
        "--token-map", type=Path, help="Private 0600 JSON mapping host and fixture path to prior session token"
    )
    parser.add_argument(
        "--approve-reviewed-results",
        action="store_true",
        help="Acknowledge reviewed validation issues before backfill; official download locks the session",
    )
    parser.add_argument("--path", help="Exact corpus fixture path for backfill or refresh")
    parser.add_argument(
        "--refresh-hosted",
        action="store_true",
        help="Submit fresh hosted conversions for --path; save tokens privately",
    )
    parser.add_argument(
        "--targets", nargs="+", choices=("hosted", "dev"), default=["hosted", "dev"], help="Remote services to execute"
    )
    parser.add_argument("--refresh-local", action="store_true", help="Repeat local Docker corpus")
    parser.add_argument(
        "--retry-errors", action="store_true", help="Re-submit failed hosted cases (may create duplicate jobs)"
    )
    parser.add_argument("--limit", type=int, help="Limit all instances to the first N fixtures")
    parser.add_argument("--delay", type=int, default=10, help="Minimum pause between hosted cases in seconds")
    parser.add_argument("--timeout", type=int, default=900)
    args = parser.parse_args()
    if args.approve_reviewed_results and (not args.backfill or not args.path):
        parser.error("--approve-reviewed-results requires --backfill and one explicit --path")
    if args.offline and args.backfill:
        parser.error("--offline and --backfill are mutually exclusive")
    if args.backfill and args.token_map is None and args.path is None:
        parser.error("--backfill requires --token-map or --path with host tokens in the environment")
    if args.path and not (args.backfill or args.refresh_hosted):
        parser.error("--path requires --backfill or --refresh-hosted")
    if args.refresh_hosted and (args.backfill or args.offline or not args.path):
        parser.error("--refresh-hosted requires --path and cannot be combined with --offline/--backfill")
    if args.path and args.path not in {case["path"] for case in inventory()}:
        parser.error("--path must match an exact corpus fixture")
    if args.token_map is not None and not args.backfill:
        parser.error("--token-map is only supported with --backfill")
    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be positive")
    if args.delay < 0 or args.timeout < 1:
        parser.error("--delay cannot be negative and --timeout must be positive")
    return args


def main() -> None:
    args = _arguments()
    _execute(args)


def _backfill(args: argparse.Namespace, out: Path, parser: argparse.ArgumentParser) -> None:
    if os.environ.get("BMRB_EXTRACT_ALLOW_REMOTE") != "1":
        parser.error("Set BMRB_EXTRACT_ALLOW_REMOTE=1 to authorize hosted artifact downloads")
    try:
        token_map = read_private_tokens(args.token_map) if args.token_map else {}
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        parser.error(f"Invalid private token map: {type(exc).__name__}")
    env_names = {"hosted": "BMRB_EXTRACT_PDBJ_TOKEN", "dev": "BMRB_EXTRACT_BMRB_TOKEN"}
    for target in dict.fromkeys(args.targets):
        tokens = dict(token_map.get(target, {}))
        if args.path and not tokens.get(args.path):
            value = os.environ.get(env_names[target])
            if value:
                tokens[args.path] = value
        if args.path and not tokens.get(args.path):
            parser.error(f"Missing {env_names[target]} for {target} fixture backfill")
        summary = backfill_hosted(
            out,
            runner=target,
            tokens=tokens,
            only_path=args.path,
            approve_reviewed=getattr(args, "approve_reviewed_results", False),
        )
        print(f"[backfill] {target}: {summary}", flush=True)


def _execute(args: argparse.Namespace) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    inv = inventory()
    save(out / "inventory.json", {"cases": inv})
    if args.backfill:
        _backfill(args, out, parser)
    elif not args.offline:
        if os.environ.get("BMRB_EXTRACT_ALLOW_REMOTE") != "1":
            parser.error("Set BMRB_EXTRACT_ALLOW_REMOTE=1 to authorize creating hosted sessions")
        selected = [item for item in inv if not args.path or item["path"] == args.path]
        if args.limit is not None:
            selected = selected[: args.limit]
        targets = list(dict.fromkeys(args.targets))
        for number, fixture in enumerate(selected, 1):
            path = fixture["path"]
            print(f"[compare] fixture [{number}/{len(selected)}]: {path}", flush=True)
            run_local(
                out,
                workdir=args.workdir.resolve(),
                refresh=args.refresh_local,
                only_path=path,
            )
            local_rows = json.loads((out / "local.json").read_text(encoding="utf-8"))["cases"]
            local_row = next((row for row in local_rows if row["path"] == path), {})
            print(
                f"[compare]   local: success={local_row.get('success')} "
                f"parsed={local_row.get('parsed')} report_valid={local_row.get('report_valid')}",
                flush=True,
            )
            for target in targets:
                run_hosted(
                    out,
                    limit=None,
                    delay=0,
                    timeout=args.timeout,
                    retry_errors=args.retry_errors,
                    runner=target,
                    refresh_path=path if args.refresh_hosted else None,
                    only_path=path,
                )
                records = json.loads((out / f"{target}.json").read_text(encoding="utf-8"))["cases"]
                row = next((item for item in records if item["path"] == path), {})
                print(
                    f"[compare]   {target}: status={row.get('status')} "
                    f"execution={row.get('execution_status')} "
                    f"validation={row.get('validation_status')}",
                    flush=True,
                )
            snapshot = compare(out, selected[:number])
            save(out / "comparison.json", snapshot)
            current = next(item for item in snapshot["cases"] if item["path"] == path)
            differences = {
                pair: [name for name, differs in fields.items() if differs]
                for pair, fields in current["pairwise"].items()
            }
            print(
                f"[compare]   comparison: triple={current['triple']} "
                f"bundle_equal={current['hosted_bundle_equal']} "
                f"artifact_equal={current['hosted_artifacts_identical']} "
                f"differences={json.dumps(differences, sort_keys=True)}",
                flush=True,
            )
            if args.delay and number < len(selected):
                time.sleep(args.delay)
    result = compare(out, inv if args.offline or args.backfill else selected)
    save(out / "comparison.json", result)
    print(
        f"[compare] production pairs={result['summary']['paired']} triples={result['summary']['triple']} total={result['summary']['total']} "
        f"report={out / 'comparison.json'}",
        flush=True,
    )


if __name__ == "__main__":
    main()
