"""Read-only version comparison for local, PDBj, and BMRB converters."""

from __future__ import annotations

import argparse
import json
import subprocess
import urllib.error
import urllib.request

from bmrb_extract.runtime import DEFAULT_MAXIT_IMAGE, DEFAULT_UTILS_NMR_IMAGE

ENDPOINTS = {
    "PDBj": "https://bmrb-extract.pdbj.org/api/versions",
    "BMRB": "https://dev.extract.bmrb.io/api/versions",
}
FIELDS = (
    ("software", "maxit"),
    ("software", "utils_nmr"),
    ("resource", "pdbx_dict"),
    ("resource", "ccd_co"),
    ("resource", "ccd_nmr"),
    ("resource", "cs_stat"),
)


def local_image(image: str) -> dict:
    """Inspect the installed image, then run its entrypoint to obtain version variables."""
    inspected = subprocess.run(
        ["docker", "image", "inspect", image, "--format", "{{json .}}"],
        text=True,
        capture_output=True,
        check=True,
        timeout=30,
    )
    metadata = json.loads(inspected.stdout)
    proc = subprocess.run(
        ["docker", "run", "--rm", "--pull=never", image, "env"],
        text=True,
        capture_output=True,
        check=True,
        timeout=120,
    )
    # Whitelist version variables; never expose the rest of the environment.
    allowed = {"MAXIT_VER", "UTILS_NMR_VER", "DIC_VER", "CCD_REL", "CS_STAT_REL"}
    env = dict(
        line.split("=", 1) for line in proc.stdout.splitlines() if "=" in line and line.split("=", 1)[0] in allowed
    )
    return {
        "metadata": {"image": image, "id": metadata.get("Id"), "digests": metadata.get("RepoDigests") or []},
        "env": env,
    }


def local_versions() -> dict:
    maxit = local_image(DEFAULT_MAXIT_IMAGE)
    nmr = local_image(DEFAULT_UTILS_NMR_IMAGE)
    return {
        "software": {"maxit": maxit["env"].get("MAXIT_VER"), "utils_nmr": nmr["env"].get("UTILS_NMR_VER")},
        "resource": {
            "pdbx_dict": maxit["env"].get("DIC_VER"),
            "ccd_co": maxit["env"].get("CCD_REL"),
            "ccd_nmr": nmr["env"].get("CCD_REL"),
            "cs_stat": nmr["env"].get("CS_STAT_REL"),
        },
        "images": {"maxit": maxit["metadata"], "utils_nmr": nmr["metadata"]},
    }


def remote_versions(url: str) -> dict:
    request = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=15) as response:
        payload = json.load(response)
    if not isinstance(payload, dict):
        msg = "Version endpoint returned a non-object"
        raise ValueError(msg)
    return payload


def collect() -> dict:
    result = {}
    try:
        result["Local"] = {"data": local_versions(), "error": None}
    except (OSError, subprocess.SubprocessError, json.JSONDecodeError, ValueError) as exc:
        result["Local"] = {"data": {}, "error": type(exc).__name__}
    for site, url in ENDPOINTS.items():
        try:
            result[site] = {"data": remote_versions(url), "error": None}
        except (OSError, urllib.error.URLError, ValueError, json.JSONDecodeError) as exc:
            result[site] = {"data": {}, "error": type(exc).__name__}
    return result


def render(result: dict) -> None:
    print(f"{'Version':<22} {'Local':<24} {'PDBj':<24} {'BMRB':<24}")
    print("-" * 94)
    for section, name in FIELDS:
        values = []
        for site in ("Local", "PDBj", "BMRB"):
            data = result[site]["data"].get(section) or {}
            value = data.get(name) if isinstance(data, dict) else None
            values.append(str(value) if value is not None else "—")
        print(f"{section + '.' + name:<22} {values[0]:<24} {values[1]:<24} {values[2]:<24}")
    for site, item in result.items():
        if item["error"]:
            print(f"{site}: unavailable ({item['error']})")
    for name, meta in result["Local"]["data"].get("images", {}).items():
        print(f"Local {name} image: {meta['image']}")
        print(f"  ID: {meta['id']}")
        print("  RepoDigests:")
        if meta["digests"]:
            for e in meta["digests"]:
                print(f"    {e}")
        else:
            print("    unavailable")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Emit machine-readable uniform comparison")
    args = parser.parse_args()
    result = collect()
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        render(result)


if __name__ == "__main__":
    main()
