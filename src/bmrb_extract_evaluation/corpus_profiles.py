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
    "pdbj-20261021": ("bmrb-extract/maxit:pdbj-2026-10-17", "bmrb-extract/utils-nmr:pdbj-2026-10-21"),
    "upstream-frozen": (
        "bmrb-extract/maxit:upstream-20261117",
        "bmrb-extract/utils-nmr:upstream-20261117",
    ),
}

# These image IDs were observed on 2026-11-17. Verify before every conversion:
# a local alias may be reassigned without modifying the published digest.
FROZEN_IMAGE_IDS = {
    "maxit": "sha256:b980ee3cbe2fbac5b5aa73b484a754e8312bfbcf96282e017980779b3785c790",
    "utils_nmr": "sha256:062b2e4eb5c0e1eca84416174a75760d8dab5692f894203f0fb367420f3c8e8b",
}
PINNED_IMAGE_IDS = {
    "upstream-frozen": FROZEN_IMAGE_IDS,
    "pdbj-20261021": {
        "maxit": "sha256:9b7f5156a5f1c99ac72019585c84b48a4f6387bc40a8ae0b50b50fe7c4fd66cc",
        "utils_nmr": "sha256:3dae620a89831069fcf5e3c0d6c263559ecba7d5b3098aa465aff9894719a212",
    },
}
UPSTREAM_FROZEN_BASELINE = {
    "application_commit": "74cc6969ac966c11dcf664f666d40c6f681f0af5",
    "nmr_utilities_source_commit": "043b18983f3272d5e360b09a42b5d89e62578747",
    "maxit_ccd_source_commit": "4b8b4bda5aaaa697acc84ef141b8910cb49138ec",
    "image_ids": FROZEN_IMAGE_IDS,
    "resource_versions": {
        "maxit": "11.400",
        "utils_nmr": "5.4.7",
        "pdbx_dictionary": "5.418",
        "ddl": "2.3.3",
        "ccd_release": "2026-11-07",
        "chemical_shift_statistics_release": "2026-11-11",
        "protonation_variants_release": "2025-09-25",
    },
    "provenance_note": (
        "Image IDs were captured from GHCR :main on 2026-11-17; "
        "published image-to-source-commit and deployed-instance parity remain unverified."
    ),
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
    env_prefix = profile.upper().replace("-", "_")
    return (
        os.environ.get(f"BMRB_EXTRACT_{env_prefix}_MAXIT_IMAGE", names[0]),
        os.environ.get(f"BMRB_EXTRACT_{env_prefix}_UTILS_NMR_IMAGE", names[1]),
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
    expected_ids = PINNED_IMAGE_IDS.get(profile, {})
    for kind, expected in expected_ids.items():
        actual = images[kind]["id"]
        if actual != expected:
            msg = f"Pinned {profile} {kind} image changed: expected {expected}, found {actual}"
            raise RuntimeError(msg)
    root = output / profile / hashlib.sha256(path.encode()).hexdigest()[:16]
    if root.exists():
        msg = f"Refusing to overwrite existing profile evidence: {root}"
        raise FileExistsError(msg)
    root.mkdir(parents=True, exist_ok=False)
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
                    "frozen_baseline": UPSTREAM_FROZEN_BASELINE if profile == "upstream-frozen" else None,
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
    print(f"{profile}: {result_file}")
    return result_file


def _comparison_fields(before: dict, after: dict) -> dict:
    """Compare only observed values; missing evidence is never equality."""

    def equal_if_known(field: str) -> bool | None:
        left, right = before[field], after[field]
        if left is None or right is None:
            return None
        return left == right

    statuses_equal = equal_if_known("status")
    successes_equal = equal_if_known("success")
    return {
        "validation_disagreement": None if statuses_equal is None else not statuses_equal,
        "conversion_success_disagreement": None if successes_equal is None else not successes_equal,
        "image_identity_equal": equal_if_known("images"),
        "input_bundle_equal": equal_if_known("input_bundle"),
    }


def compare(
    path: str,
    output: Path = OUTPUT,
    *,
    baseline: str = "bmrb",
    candidate: str = "pdbj",
) -> dict:
    if baseline not in DEFAULTS or candidate not in DEFAULTS or baseline == candidate:
        msg = "Choose two distinct known comparison profiles"
        raise ValueError(msg)
    records = {}
    for profile in (baseline, candidate):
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
    comparisons = _comparison_fields(records[baseline], records[candidate])
    result = {
        "fixture": path,
        "baseline": baseline,
        "candidate": candidate,
        "profiles": records,
        **comparisons,
    }
    # Preserve the historical bmrb-vs-pdbj report path, and separate new pairs.
    dest_dir = output / "comparison"
    if (baseline, candidate) != ("bmrb", "pdbj"):
        dest_dir /= f"{baseline}-vs-{candidate}"
    dest = dest_dir / (hashlib.sha256(path.encode()).hexdigest()[:16] + ".json")
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        msg = f"Refusing to overwrite existing comparison evidence: {dest}"
        raise FileExistsError(msg)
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
    run_parser.add_argument("--output", type=Path, default=OUTPUT)
    run_parser.add_argument("--model-file", type=Path)
    compare_parser = commands.add_parser("compare")
    compare_parser.add_argument("path")
    compare_parser.add_argument("--baseline", choices=DEFAULTS, default="bmrb")
    compare_parser.add_argument("--candidate", choices=DEFAULTS, default="pdbj")
    compare_parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    if args.command == "pin-bmrb":
        install_bmrb_aliases()
    elif args.command == "run":
        run(args.profile, args.path, args.output, support_model=args.model_file)
    else:
        compare(args.path, args.output, baseline=args.baseline, candidate=args.candidate)


if __name__ == "__main__":
    main()
