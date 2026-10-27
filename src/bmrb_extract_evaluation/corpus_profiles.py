"""Run and compare named local conversion-image profiles without mutable-tag updates."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

from bmrb_extract.runtime import DEFAULT_MAXIT_IMAGE, DEFAULT_UTILS_NMR_IMAGE

from bmrb_extract_evaluation.corpus_conversion import cases

ROOT = Path.cwd()
OUTPUT = ROOT / "analysis" / "corpus-profiles"
DEFAULTS = {
    "bmrb": ("bmrb-extract/maxit:bmrb-2026-09-26", "bmrb-extract/utils-nmr:bmrb-2026-09-26"),
    "pdbj": ("bmrb-extract/maxit:pdbj-2026-10-17", "bmrb-extract/utils-nmr:pdbj-2026-10-14"),
}


def inspect_image(image: str) -> dict:
    proc = subprocess.run(
        ["docker", "image", "inspect", image, "--format", "{{json .}}"],
        check=True,
        text=True,
        capture_output=True,
        timeout=30,
    )
    value = json.loads(proc.stdout)
    return {"reference": image, "id": value["Id"], "repo_digests": value.get("RepoDigests") or []}


def resolve_images(profile: str) -> tuple[str, str]:
    if profile not in DEFAULTS:
        msg = f"Unknown profile: {profile}"
        raise ValueError(msg)
    names = DEFAULTS[profile]
    return (
        os.environ.get(f"BMRB_EXTRACT_{profile.upper()}_MAXIT_IMAGE", names[0]),
        os.environ.get(f"BMRB_EXTRACT_{profile.upper()}_UTILS_NMR_IMAGE", names[1]),
    )


def install_bmrb_aliases() -> None:
    """Pin the currently installed default images under stable profile aliases."""
    for source, destination in zip((DEFAULT_MAXIT_IMAGE, DEFAULT_UTILS_NMR_IMAGE), DEFAULTS["bmrb"], strict=True):
        inspect_image(source)
        subprocess.run(["docker", "tag", source, destination], check=True, timeout=30)
        print(f"Pinned {destination} (existing local image; no pull)")


def run(profile: str, path: str, output: Path = OUTPUT, *, support_model: Path | None = None) -> Path:
    if path not in {case.path for case in cases()}:
        msg = "Path must identify exactly one inventoried corpus fixture"
        raise ValueError(msg)
    maxit, nmr = resolve_images(profile)
    # Verify both images BEFORE running; never fall back to the mutable :main tag.
    images = {"maxit": inspect_image(maxit), "utils_nmr": inspect_image(nmr)}
    root = output / profile / hashlib.sha256(path.encode()).hexdigest()[:16]
    root.mkdir(parents=True, exist_ok=True)
    result_file = root / "results.json"
    cmd = [
        sys.executable,
        "-m",
        "bmrb_extract_evaluation.corpus_conversion",
        "--path",
        path,
        "--limit",
        "1",
        "--maxit-image",
        maxit,
        "--utils-nmr-image",
        nmr,
        "--workdir",
        str(root / "workspace"),
        "--output",
        str(result_file),
    ]
    if support_model is not None:
        cmd.extend(["--model-file", str(support_model.resolve())])
    try:
        subprocess.run(cmd, check=True, cwd=ROOT)
    finally:
        # Preserve identity even if converter process fails; avoid overwriting
        # provenance in the results file itself.
        (root / "image-identities.json").write_text(
            json.dumps(
                {
                    "profile": profile,
                    "fixture": path,
                    "images": images,
                    "support_model": str(support_model) if support_model else None,
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
    print(f"{profile}: {result_file}")
    return result_file


def compare(path: str, output: Path = OUTPUT) -> dict:
    records = {}
    for profile in DEFAULTS:
        file = output / profile / hashlib.sha256(path.encode()).hexdigest()[:16] / "results.json"
        if not file.is_file():
            msg = f"Missing {profile} observation; run corpus-run-profile {profile} first"
            raise FileNotFoundError(msg)
        data = json.loads(file.read_text(encoding="utf-8"))
        case = next((row for row in data["cases"] if row["path"] == path), None)
        if case is None:
            msg = f"No matching fixture in {file}"
            raise ValueError(msg)
        records[profile] = {
            "status": case.get("status"),
            "success": case.get("success"),
            "errors": case.get("errors"),
            "warnings": case.get("warnings"),
            "analysis_error": case.get("analysis_error"),
            "timing": case.get("timing"),
            "report_valid": case.get("report_valid"),
            "parsed": case.get("parsed"),
            "input_bundle": case.get("input_bundle"),
            "images": data.get("images"),
        }
    result = {
        "fixture": path,
        "profiles": records,
        "validation_disagreement": records["bmrb"]["status"] != records["pdbj"]["status"],
        "image_identity_equal": records["bmrb"]["images"] == records["pdbj"]["images"],
    }
    dest = output / "comparison" / (hashlib.sha256(path.encode()).hexdigest()[:16] + ".json")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Fixture: {path}")
    for profile, record in records.items():
        print(
            f"{profile}: status={record['status']} success={record['success']} "
            f"errors={record['errors']} timing={record['timing']}"
        )
    print(f"Validation disagreement: {result['validation_disagreement']}")
    print(f"Report: {dest}")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("pin-bmrb", help="Alias currently installed images; does not pull")
    run_parser = commands.add_parser("run")
    run_parser.add_argument("profile", choices=DEFAULTS)
    run_parser.add_argument("path")
    compare_parser = commands.add_parser("compare")
    compare_parser.add_argument("path")
    args = parser.parse_args()
    if args.command == "pin-bmrb":
        install_bmrb_aliases()
    elif args.command == "run":
        run(args.profile, args.path)
    else:
        compare(args.path)


if __name__ == "__main__":
    main()
