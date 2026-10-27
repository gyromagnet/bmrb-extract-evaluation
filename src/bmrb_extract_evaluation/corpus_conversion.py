"""Run the vendored format corpus through the extracted conversion workflows.

The file-type map follows the OneDep/DepUI appendix shipped in the
py-wwpdb_utils_nmr image. Results are observations, not success assertions:
many derived fixtures were authored for parser coverage rather than deposition.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import asdict, dataclass
from pathlib import Path

from bmrb_extract import (
    DEFAULT_MAXIT_IMAGE,
    DEFAULT_UTILS_NMR_IMAGE,
    NmrConfig,
    NmrInput,
    Workspace,
    convert_model_to_mmcif,
    convert_nmr_data,
    release_nef,
    require_docker_runtime,
)

ROOT = Path.cwd()
# The evaluation checkout owns all corpus files and provenance.
EVALUATION_ROOT = Path(os.environ.get("BMRB_EXTRACT_EVALUATION_ROOT", str(ROOT))).expanduser().resolve()
CORPUS = EVALUATION_ROOT / "test_files"
MANIFEST_GROUPS = (
    ("scraped", "scraped/manifest.tsv"),
    ("positive", "synthetic/positive/manifest.tsv"),
    ("negative", "synthetic/negative/manifest.tsv"),
)


def fixture_path(path: str) -> Path:
    """Resolve a legacy case ID in the evaluation checkout."""
    if path.startswith("real/"):
        return CORPUS / "scraped" / path.removeprefix("real/")
    if path.startswith("negative/"):
        name = Path(path).name
        directory = CORPUS / "synthetic/negative"
        candidates = [p for p in directory.rglob(name) if p.is_file()]
        if len(candidates) != 1:
            message = f"Expected one negative fixture {name} under {directory}"
            raise FileNotFoundError(message)
        return candidates[0]
    return CORPUS / "synthetic/positive" / path


BASE_SHIFTS = fixture_path("real/chemical_shifts/nmr_star/6R28_cs.str")
FORMAT_CODES = {
    "restraints": {
        "amber": "nm-res-amb",
        "aria": "nm-res-ari",
        "aria_xml": "nm-res-arx",
        "bare": "nm-res-bar",
        "biosym": "nm-res-bio",
        "charmm": "nm-res-cha",
        "cns": "nm-res-cns",
        "cyana": "nm-res-cya",
        "cyana_noa": "nm-res-noa",
        "dynamo": "nm-res-dyn",
        "pales": "nm-res-dyn",
        "talos": "nm-res-dyn",
        "gromacs": "nm-res-gro",
        "isd": "nm-res-isd",
        "rosetta": "nm-res-ros",
        "saxs": "nm-res-sax",
        "schrodinger": "nm-res-sch",
        "sybyl": "nm-res-syb",
        "xplor_nih": "nm-res-xpl",
        "other": "nm-res-oth",
    },
    "topology": {
        "amber": "nm-aux-amb",
        "charmm": "nm-aux-cha",
        "gromacs": "nm-aux-gro",
        "pdb": "nm-aux-pdb",
        "xeasy": "nm-aux-xea",
    },
    "peaks": {
        "aria": "nm-pea-ari",
        "bare": "nm-pea-bar",
        "ccpn": "nm-pea-ccp",
        "nmrpipe": "nm-pea-pip",
        "pipp": "nm-pea-pip",
        "nmrview": "nm-pea-vie",
        "olivia": "nm-pea-oli",
        "ponderosa": "nm-pea-pon",
        "sparky": "nm-pea-spa",
        "sparky_save": "nm-pea-sps",
        "topspin": "nm-pea-top",
        "vnmr": "nm-pea-vnm",
        "xeasy": "nm-pea-xea",
        "xwinnmr": "nm-pea-xwi",
    },
}


@dataclass(frozen=True)
class Case:
    path: str
    category: str
    format: str
    provenance: str
    pathway: str
    file_type: str
    reader_code: str


def _file_type(path: str, category: str) -> str:
    parts = Path(path).parts
    if parts[0] == "real":
        parts = parts[1:]
    if category == "coordinates":
        code = {"pdb": "co-pdb", "mmcif": "co-cif"}[parts[1]]
    elif category == "unified":
        code = {"nef": "nm-uni-nef", "nmr_star": "nm-uni-str"}[parts[1]]
    elif category == "chemical_shifts":
        code = "nmr-star" if parts[1] == "nmr_star" else "nm-uni-nef"
    elif category == "negative":
        name = parts[-1]
        if name.endswith(".cif"):
            code = "co-cif"
        elif name.endswith(".nef"):
            code = "nm-uni-nef"
        elif name.endswith(".xml"):
            code = "nm-pea-any"
        elif name.startswith("xplor_"):
            code = "nm-res-xpl"
        else:
            code = "nm-res-oth"
    else:
        code = FORMAT_CODES[category][parts[1]]
    return code


def _reader_code(path: str, category: str) -> str:
    if category == "peaks" and path.endswith(".save"):
        return "nm-pea-sps"
    return _file_type(path, category)


def _manifest_case(kind: str, row: dict[str, str]) -> Case:
    """Construct a backend case without relying on descriptive category labels."""
    relative = Path(row["path"])
    if not relative.parts or relative.is_absolute() or ".." in relative.parts:
        message = f"Invalid fixture manifest path: {row['path']}"
        raise ValueError(message)

    if kind == "scraped":
        path = f"real/{relative.as_posix()}"
        category = relative.parts[0]
        provenance = row.get("provenance") or row.get("source_class") or row.get("status") or "unverified"
    elif kind == "positive":
        path = relative.as_posix()
        # The manifest category is a human-readable label, e.g. "Topology";
        # the path is the stable source of operational format categories.
        category = relative.parts[0]
        provenance = row["provenance"]
    elif kind == "negative":
        path = f"negative/{relative.name}"
        category = "negative"
        provenance = row["provenance"]
    else:
        message = f"Unknown manifest group: {kind}"
        raise ValueError(message)

    reader_code = _reader_code(path, category)
    file_type = _upload_file_type(category, reader_code)
    pathway = _conversion_pathway(category, file_type)
    return Case(path, category, row["format"], provenance, pathway, file_type, reader_code)


def _upload_file_type(category: str, reader_code: str) -> str:
    """Map reader-specific codes to DepUI upload codes."""
    if category == "peaks":
        return "nm-pea-any"
    if category == "chemical_shifts" and reader_code == "nmr-star":
        return "nm-shi"
    aliases = {
        "nm-res-arx": "nm-res-ari",
        "nm-res-noa": "nm-res-cya",
        "nm-res-bar": "nm-res-oth",
        "nm-res-sax": "nm-res-oth",
    }
    return aliases.get(reader_code, reader_code)


def _conversion_pathway(category: str, file_type: str) -> str:
    """Choose conversion mode from normalized category and upload code."""
    if category == "coordinates" or (category == "negative" and file_type == "co-cif"):
        return "maxit"
    if category == "unified" or file_type == "nm-uni-nef":
        return "onedep_combined"
    if category == "chemical_shifts":
        return "bmrbdep"
    return "onedep_separated"


def cases() -> list[Case]:
    """Index the three external evaluation manifests using stable legacy case IDs."""
    if not CORPUS.is_dir():
        message = f"Evaluation corpus missing at {CORPUS}; set BMRB_EXTRACT_EVALUATION_ROOT"
        raise FileNotFoundError(message)
    result: list[Case] = []
    ids: set[str] = set()
    for kind, manifest in MANIFEST_GROUPS:
        with (CORPUS / manifest).open(newline="", encoding="utf-8") as stream:
            for row in csv.DictReader(stream, delimiter="\t"):
                case = _manifest_case(kind, row)
                if case.path in ids:
                    message = f"Duplicate corpus case ID: {case.path}"
                    raise ValueError(message)
                ids.add(case.path)
                result.append(case)
    return sorted(result, key=lambda case: case.path)


def _bootstrap_model(root: Path, maxit_image: str = DEFAULT_MAXIT_IMAGE) -> Path:
    """Build a model for NMR cases despite the MAXIT image's unreadable data dir."""
    model = root / "reference_model.cif"
    log = root / "reference_maxit.log"
    docker = shutil.which("docker")
    if docker is None:
        msg = "Docker CLI is not installed"
        raise RuntimeError(msg)
    command = [
        docker,
        "run",
        "--rm",
        "--platform",
        "linux/amd64",
        "--user",
        "0:0",
        "-v",
        f"{CORPUS.resolve()}:/corpus:ro",
        "-v",
        f"{root}:/results",
        maxit_image,
        "maxit",
        "-input",
        "/corpus/synthetic/positive/coordinates/pdb/multimodel_altloc.pdb",
        "-output",
        "/results/reference_model.cif",
        "-o",
        "1",
        "-log",
        "/results/reference_maxit.log",
    ]
    run = subprocess.run(command, capture_output=True, text=True, timeout=300, check=False)
    if run.returncode != 0 or not model.is_file():
        msg = f"reference MAXIT conversion failed: {run.stderr or log.read_text(errors='replace')}"
        raise RuntimeError(msg)
    return model


def _source_parse_info(log_dir: Path, entry_id: str, pathway: str, source_name: str) -> dict[str, object]:
    suffix = {
        "bmrbdep": "bmrb_only",
        "onedep_combined": "consist",
        "onedep_separated": "merge",
    }[pathway]
    report = log_dir / f"{entry_id}_nmr-data-str_{suffix}.json"
    if pathway == "onedep_combined":
        report = log_dir / f"{entry_id}_nmr-data-str_consist.json"
        if not report.exists():
            report = log_dir / f"{entry_id}_nmr-data-nef_consist.json"
    try:
        data = json.loads(report.read_text(encoding="utf-8"))
        sources = data["information"]["input_sources"]
    except (OSError, ValueError, KeyError, TypeError):
        return {"detected_file_type": None, "content_subtype": None, "parsed": False}
    for item in sources:
        if item.get("original_file_name") == source_name:
            subtype = item.get("content_subtype")
            return {
                "detected_file_type": item.get("file_type"),
                "content_subtype": subtype,
                "parsed": bool(subtype),
            }
    return {"detected_file_type": None, "content_subtype": None, "parsed": False}


def _run_case(
    case: Case,
    index: int,
    root: Path,
    model: Path,
    config: NmrConfig,
    maxit_image: str = DEFAULT_MAXIT_IMAGE,
    *,
    generated_model: bool = True,
) -> dict[str, object]:
    source = fixture_path(case.path)
    if (root / f"case-{index:03d}").exists():
        shutil.rmtree(root / f"case-{index:03d}")
    workspace = Workspace.create(root / f"case-{index:03d}")
    entry_id = f"C_{8000000 + index}"
    observation: dict[str, object] = asdict(case)
    bundle_files = [
        {
            "name": source.name,
            "file_type": case.file_type,
            "sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
            "size": source.stat().st_size,
            "role": "primary",
        }
    ]
    if case.pathway == "onedep_separated":
        bundle_files.append({
            "name": BASE_SHIFTS.name,
            "file_type": "nm-shi",
            "sha256": hashlib.sha256(BASE_SHIFTS.read_bytes()).hexdigest(),
            "size": BASE_SHIFTS.stat().st_size,
            "role": "support",
        })
    if case.pathway != "bmrbdep" and case.category != "coordinates":
        bundle_files.append({
            "name": model.name,
            "file_type": "co-cif",
            "sha256": hashlib.sha256(model.read_bytes()).hexdigest(),
            "size": model.stat().st_size,
            "role": "generated_support" if generated_model else "support",
        })
    observation["input_bundle"] = {
        "target_depsys": "bmrbdep" if case.pathway == "bmrbdep" else "onedep",
        "files": bundle_files,
    }
    if case.path == "negative/mmcif_row_width_mismatch.cif" or case.category == "coordinates":
        result = convert_model_to_mmcif(
            source, case.file_type, workspace=workspace, entry_id=entry_id, maxit_image=maxit_image
        )
        observation.update(success=result.success, error=result.error)
        return observation

    inputs = [NmrInput.from_path(source, case.file_type)]
    target = "bmrbdep" if case.pathway == "bmrbdep" else "onedep"
    if case.pathway == "onedep_separated":
        inputs.insert(0, NmrInput.from_path(BASE_SHIFTS, "nm-shi"))
    conversion = convert_nmr_data(
        inputs,
        target=target,
        workspace=workspace,
        entry_id=entry_id,
        config=config,
        model_cif=None if target == "bmrbdep" else model,
    )
    observation.update(
        success=conversion.success,
        skipped=conversion.skipped,
        status=conversion.analysis.status if conversion.analysis else None,
        report_valid=conversion.analysis.error is None if conversion.analysis else False,
        analysis_error=conversion.analysis.error if conversion.analysis else None,
        blocking=conversion.analysis.blocking if conversion.analysis else None,
        errors=conversion.analysis.error_total if conversion.analysis else None,
        warnings=conversion.analysis.warning_total if conversion.analysis else None,
        output_bytes=conversion.output_nmr_star.stat().st_size if conversion.output_nmr_star else None,
        error=conversion.error,
    )
    observation.update(_source_parse_info(workspace.log_dir, entry_id, case.pathway, source.name))
    return observation


def _run_additional_workflows(root: Path, model: Path, config: NmrConfig) -> list[dict[str, object]]:
    """Exercise workflows that cannot be represented by one uploaded fixture."""
    observations: list[dict[str, object]] = []
    source = fixture_path("real/chemical_shifts/nmr_star/6R28_cs.str")
    unified = fixture_path("unified/nmr_star/nmr_star_v3_minimal.str")
    for name in ("workflow-repl-cs", "workflow-bmrbdep-nef", "workflow-release-nef"):
        if (root / name).exists():
            shutil.rmtree(root / name)
    workspace = Workspace.create(root / "workflow-repl-cs")
    replacement = convert_nmr_data(
        [NmrInput.from_path(unified, "nm-uni-str"), NmrInput.from_path(source, "nm-shi")],
        target="repl_cs",
        workspace=workspace,
        entry_id="C_8999001",
        config=config,
        model_cif=model,
    )
    observations.append({
        "path": "workflow/repl_cs",
        "pathway": "repl_cs",
        "success": replacement.success,
        "status": replacement.analysis.status if replacement.analysis else None,
        "report_valid": replacement.analysis.error is None if replacement.analysis else False,
        "analysis_error": replacement.analysis.error if replacement.analysis else None,
        "error": replacement.error,
    })

    nef = fixture_path("real/unified/nef/cis-citral.nef")
    workspace = Workspace.create(root / "workflow-bmrbdep-nef")
    bmrb_nef = convert_nmr_data(
        [NmrInput.from_path(nef, "nm-uni-nef")],
        target="bmrbdep",
        workspace=workspace,
        entry_id="C_8999002",
        config=config,
    )
    observations.append({
        "path": "workflow/bmrbdep_nef",
        "pathway": "bmrbdep",
        "success": bmrb_nef.success,
        "status": bmrb_nef.analysis.status if bmrb_nef.analysis else None,
        "report_valid": bmrb_nef.analysis.error is None if bmrb_nef.analysis else False,
        "analysis_error": bmrb_nef.analysis.error if bmrb_nef.analysis else None,
        "error": bmrb_nef.error,
    })

    workspace = Workspace.create(root / "workflow-release-nef")
    release = release_nef(
        source,
        model,
        workspace=workspace,
        entry_id="C_8999003",
        config=config,
    )
    observations.append({
        "path": "workflow/release_nef",
        "pathway": "release_nef",
        "success": release.success,
        "output_bytes": release.output_nef.stat().st_size if release.output_nef else None,
        "error": release.error,
    })
    return observations


def _image_digests(
    maxit_image: str = DEFAULT_MAXIT_IMAGE, utils_nmr_image: str = DEFAULT_UTILS_NMR_IMAGE
) -> dict[str, str]:
    digests: dict[str, str] = {}
    docker = shutil.which("docker")
    if docker is None:
        msg = "Docker CLI is not installed"
        raise RuntimeError(msg)
    for image in (maxit_image, utils_nmr_image):
        run = subprocess.run(
            [docker, "image", "inspect", image, "--format", "{{.Id}}"],
            capture_output=True,
            text=True,
            timeout=30,
            check=True,
        )
        digests[image] = run.stdout.strip()
    return digests


def _execute(
    selected: list[Case],
    root: Path,
    config: NmrConfig,
    *,
    include_workflows: bool,
    config_maxit_image: str = DEFAULT_MAXIT_IMAGE,
    model_file: Path | None = None,
) -> list[dict[str, object]]:
    if model_file is None:
        bootstrap_start = time.monotonic()
        model = _bootstrap_model(root, config_maxit_image)
        bootstrap_seconds = round(time.monotonic() - bootstrap_start, 3)
    else:
        model = model_file.expanduser().resolve()
        if not model.is_file():
            raise FileNotFoundError(model)
        bootstrap_seconds = 0.0
    observations: list[dict[str, object]] = []
    for index, case in enumerate(selected, 1):
        print(f"[{index}/{len(selected)}] {case.path}", file=sys.stderr, flush=True)
        case_start = time.monotonic()
        try:
            item = _run_case(case, index, root, model, config, config_maxit_image, generated_model=model_file is None)
            item["timing"] = {
                "conversion_wall_seconds": round(time.monotonic() - case_start, 3),
                "shared_model_bootstrap_seconds": bootstrap_seconds,
            }
            observations.append(item)
        except Exception as exc:  # ruff: ignore[blind-except] - one bad fixture must not abort the full audit.
            observations.append({
                **asdict(case),
                "success": False,
                "error": f"{type(exc).__name__}: {exc}",
                "timing": {
                    "conversion_wall_seconds": round(time.monotonic() - case_start, 3),
                    "shared_model_bootstrap_seconds": bootstrap_seconds,
                },
            })
    if include_workflows:
        observations.extend(_run_additional_workflows(root, model, config))
    return observations


def _summary(observations: list[dict[str, object]]) -> dict[str, int]:
    return {
        "total": len(observations),
        "output_produced": sum(row["success"] is True for row in observations),
        "conversion_failed": sum(row["success"] is False for row in observations),
        "reports_valid": sum(row.get("report_valid") is True for row in observations),
        "source_parsed": sum(row.get("parsed") is True for row in observations),
        "expected_reader_detected": sum(
            row.get("parsed") is True and row.get("detected_file_type") == row.get("reader_code")
            for row in observations
        ),
    }


def _print_case_table(selected: list[Case], *, include_workflows: bool) -> None:
    rows = [(case.path, case.pathway, case.file_type) for case in selected]
    if include_workflows:
        rows.extend((f"workflow/{name}", name, "-") for name in ("repl_cs", "bmrbdep_nef", "release_nef"))
    headers = ("PATH", "PATHWAY", "FILE TYPE")
    widths = tuple(max(len(row[index]) for row in [headers, *rows]) for index in range(3))
    print("  ".join(value.ljust(width) for value, width in zip(headers, widths, strict=True)).rstrip())
    for row in rows:
        print("  ".join(value.ljust(width) for value, width in zip(row, widths, strict=True)).rstrip())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--maxit-image", default=DEFAULT_MAXIT_IMAGE)
    parser.add_argument("--utils-nmr-image", default=DEFAULT_UTILS_NMR_IMAGE)
    parser.add_argument("--list", action="store_true", help="List the complete case matrix without Docker")
    parser.add_argument("--path", help="Run only corpus paths containing this string")
    parser.add_argument("--limit", type=int, help="Limit selected cases for a smoke run")
    parser.add_argument("--output", type=Path, help="Write observations as JSON; default is stdout")
    parser.add_argument("--workdir", type=Path, help="Preserve per-case output and logs here")
    parser.add_argument("--model-file", type=Path, help="Use existing mmCIF support rather than generating a model")
    args = parser.parse_args()
    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be positive")
    selected = [case for case in cases() if args.path is None or args.path in case.path]
    if not selected:
        parser.error("no corpus paths match --path")
    if args.limit is not None:
        selected = selected[: args.limit]
    if args.list:
        _print_case_table(selected, include_workflows=args.path is None and args.limit is None)
        return
    require_docker_runtime((args.maxit_image, args.utils_nmr_image))
    config = NmrConfig(secret_key="corpus-test-" + "x" * 32, utils_nmr_image=args.utils_nmr_image)

    include_workflows = args.path is None and args.limit is None
    if args.workdir:
        root = args.workdir.expanduser().resolve()
        root.mkdir(parents=True, exist_ok=True)
        observations = _execute(
            selected,
            root,
            config,
            include_workflows=include_workflows,
            config_maxit_image=args.maxit_image,
            model_file=args.model_file,
        )
    else:
        with tempfile.TemporaryDirectory(prefix="bmrb-corpus-") as directory:
            observations = _execute(
                selected,
                Path(directory).resolve(),
                config,
                include_workflows=include_workflows,
                config_maxit_image=args.maxit_image,
                model_file=args.model_file,
            )
    payload = {
        "images": _image_digests(args.maxit_image, args.utils_nmr_image),
        "cases": observations,
        "summary": _summary(observations),
    }
    rendered = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")


if __name__ == "__main__":
    main()
