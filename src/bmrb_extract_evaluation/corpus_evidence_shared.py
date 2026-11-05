"""Shared evidence primitives for legacy and explicit NMR corpus runners.

No dependency on CLI parsing or execution orchestrators: both runners can
import this module without creating a cycle or initializing a second CLI.
"""

from __future__ import annotations

import fcntl
import hashlib
import itertools
import json
import os
import subprocess
from datetime import UTC, datetime
from typing import TYPE_CHECKING

from bmrb_extract_evaluation import corpus_profiles, corpus_versions

if TYPE_CHECKING:
    from pathlib import Path

INSTANCES = ("pdbj_hosted", "bmrb_hosted", "bmrb_development", "bmrb_production", "pdbj_local", "bmrb_local")
# bmrb_hosted is a historical development alias; never reinterpret it as production.
HOST_RUNNERS = {
    "pdbj_hosted": "hosted",
    "bmrb_hosted": "dev",
    "bmrb_development": "dev",
    "bmrb_production": "production",
}
LOCAL_PROFILES = {"pdbj_local": "pdbj", "bmrb_local": "bmrb"}


def version_snapshot(instances: set[str] | None = None) -> dict:
    """Probe only selected environment identities; None probes all."""
    result = {}
    for instance, endpoint in (
        ("pdbj_hosted", corpus_versions.ENDPOINTS["PDBj"]),
        ("bmrb_hosted", corpus_versions.ENDPOINTS["BMRB"]),
        ("bmrb_development", corpus_versions.ENDPOINTS["BMRB"]),
        ("bmrb_production", "https://extract.bmrb.io/api/versions"),
    ):
        if instances is not None and instance not in instances:
            result[instance] = {"status": "not_inspected"}
            continue
        try:
            result[instance] = {
                "status": "reported",
                "data": corpus_versions.remote_versions(endpoint),
                "endpoint": endpoint,
                "observed_at": datetime.now(UTC).isoformat(),
            }
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
            result[instance] = {"status": "unavailable", "reason": type(exc).__name__, "endpoint": endpoint}
    for instance, profile in LOCAL_PROFILES.items():
        if instances is not None and instance not in instances:
            result[instance] = {"status": "not_inspected"}
            continue
        try:
            maxit_ref, nmr_ref = corpus_profiles.resolve_images(profile)
            maxit = corpus_versions.local_image(maxit_ref)
            nmr = corpus_versions.local_image(nmr_ref)
            result[instance] = {
                "status": "inspected",
                "images": {"maxit": maxit["metadata"], "utils_nmr": nmr["metadata"]},
                "software": {"maxit": maxit["env"].get("MAXIT_VER"), "utils_nmr": nmr["env"].get("UTILS_NMR_VER")},
                "resource": {
                    "pdbx_dict": maxit["env"].get("DIC_VER"),
                    "ccd_co": maxit["env"].get("CCD_REL"),
                    "ccd_nmr": nmr["env"].get("CCD_REL"),
                    "cs_stat": nmr["env"].get("CS_STAT_REL"),
                },
                "platform": "linux/amd64 (Docker corpus runner)",
            }
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
            result[instance] = {"status": "unavailable", "reason": type(exc).__name__, "profile": profile}
    return result


def artifact_index(directory: Path, attempt: Path) -> list[dict]:
    """Record hashes of local reports and outputs without embedding huge artifacts."""
    files = []
    for path in sorted(directory.rglob("*")):
        if path.is_file() and path.name != "session-tokens.json":
            payload = path.read_bytes()
            files.append({
                "path": path.relative_to(attempt).as_posix(),
                "sha256": hashlib.sha256(payload).hexdigest(),
                "size": len(payload),
            })
    return files


def bundle_identity(observation: dict) -> tuple | None:
    """Require the same declared workflow and uploaded bytes for comparability."""
    bundle = observation.get("input_bundle")
    if not isinstance(bundle, dict) or not isinstance(bundle.get("files"), list):
        return None
    try:
        return (
            bundle["target_depsys"],
            tuple(
                sorted(
                    (
                        f["name"],
                        f["file_type"],
                        f["sha256"],
                        "support" if f["role"] == "generated_support" else f["role"],
                    )
                    for f in bundle["files"]
                )
            ),
        )
    except (KeyError, TypeError):
        return None


def status_pair(left: object, right: object, *, comparable: bool) -> dict:
    if not comparable:
        return {"status": "not_comparable", "reason": "Input bundles/workflows differ or are unknown"}
    if left is None or right is None or str(left).lower() == "unknown" or str(right).lower() == "unknown":
        return {"status": "inconclusive", "reason": "Missing observed status"}
    return {
        "status": "equivalent" if str(left).lower() == str(right).lower() else "different",
        "left": left,
        "right": right,
    }


def compare_observations(observations: dict[str, dict]) -> list[dict]:
    """Pairwise observations, not a certification of scientific equivalence."""
    comparisons = []
    for first, second in itertools.combinations([name for name in INSTANCES if name in observations], 2):
        a, b = observations[first], observations[second]
        identity_a, identity_b = bundle_identity(a), bundle_identity(b)
        comparable = (
            identity_a is not None
            and identity_a == identity_b
            and a.get("collection_status") == b.get("collection_status") == "observed"
            and a.get("status") != "unsupported"
            and b.get("status") != "unsupported"
        )
        if comparable:
            bundle = {"status": "equivalent"}
        elif identity_a is None or identity_b is None:
            bundle = {"status": "inconclusive", "reason": "Input bundle unavailable"}
        else:
            bundle = {"status": "different", "reason": "Different uploaded files or workflow"}
        comparisons.append({
            "instances": [first, second],
            "input_bundle": bundle,
            "execution": status_pair(a.get("execution_status"), b.get("execution_status"), comparable=comparable),
            "validation": status_pair(a.get("validation_status"), b.get("validation_status"), comparable=comparable),
            "scientific": {
                "status": "not_evaluated",
                "reason": "Independent field-level source/output comparison not implemented",
            },
            "diagnostic_quality": {
                "status": "not_evaluated",
                "reason": "Requires independent review of diagnostic usefulness",
            },
        })
    return comparisons


def append_ledgers(folder: Path, records: dict[str, dict]) -> None:
    """Append one compact JSON object to each ledger under a common POSIX lock.

    Shared attempt IDs enable detection/reconciliation of an interrupted
    multi-file append; no cross-file atomic transaction is claimed.
    """
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / ".jsonl.lock").open("a+", encoding="utf-8") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            for name in ("cases", "runs", "comparisons"):
                line = json.dumps(records[name], sort_keys=True, separators=(",", ":"), allow_nan=False)
                with (folder / f"{name}.jsonl").open("a", encoding="utf-8") as output:
                    output.write(line + "\n")
                    output.flush()
                    os.fsync(output.fileno())
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)
