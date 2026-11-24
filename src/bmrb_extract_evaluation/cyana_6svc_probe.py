"""Run the minimal 6SVC filename-by-comment causal probes locally."""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path

from bmrb_extract_evaluation.cyana_6svc import (
    INPUT_HASHES,
    LOCAL_INSTANCES,
    LOL,
    prepare,
    run_bundle,
)
from bmrb_extract_evaluation.wwpdb_restraint_witness import (
    LOL_START,
    checked_bytes,
    cyana_native,
    digest,
    require,
)

SOURCE_LINES = (33, 315, 317, 333)
ANNOTATION = b" UPL SET TO 8A"
RAW_HASH = "03eb8ff11f904bdca5efb1ca0da96c1d7f2db037260df3a145451fc5cab463e2"
CLEAN_HASH = "89d17b18cb57a1aec311ebd88773a80fded0cca221b94f13ba1c645968a3354f"


@dataclass(frozen=True)
class Probe:
    name: str
    suffix: str
    annotated: bool

    @property
    def filename(self) -> str:
        return f"probe.{self.suffix}"

    @property
    def sha256(self) -> str:
        return RAW_HASH if self.annotated else CLEAN_HASH


PROBES = (
    Probe("lol-annotated", "lol", annotated=True),
    Probe("lol-clean", "lol", annotated=False),
    Probe("upl-annotated", "upl", annotated=True),
    Probe("upl-clean", "upl", annotated=False),
)


def probe_payloads(native: bytes) -> tuple[bytes, bytes]:
    """Select four unchanged records and remove exactly one annotation."""
    lines = native.splitlines(keepends=True)
    raw = b"".join(lines[line - LOL_START] for line in SOURCE_LINES)
    require(condition=digest(raw) == RAW_HASH, message="Probe source rows changed")
    require(condition=raw.count(ANNOTATION) == 1, message="Expected one annotation")
    clean = raw.replace(ANNOTATION, b"")
    require(condition=digest(clean) == CLEAN_HASH, message="Probe transformation changed")
    require(
        condition=cyana_native(raw, lower=True) == cyana_native(clean, lower=True),
        message="Comment removal changed native facts",
    )
    return raw, clean


def prepare_probes(repository: Path, out: Path) -> dict:
    sources = prepare(repository, out)
    inputs = out / "inputs"
    raw, clean = probe_payloads(checked_bytes(inputs / LOL, INPUT_HASHES[LOL]))
    manifest = {}
    for probe in PROBES:
        path = inputs / probe.name / probe.filename
        path.parent.mkdir()
        path.write_bytes(raw if probe.annotated else clean)
        manifest[probe.name] = {
            "path": path.relative_to(out).as_posix(),
            "sha256": probe.sha256,
            "expected_direction": "lower" if probe.suffix == "lol" else "upper",
            "expected_count": len(SOURCE_LINES),
            "annotation": probe.annotated,
        }
    result = {"sources": sources, "native_archive_lines": SOURCE_LINES, "probes": manifest}
    (out / "probes.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def run_probe(out: Path, probe: Probe, instance: str) -> dict:
    inputs = out / "inputs"
    path = inputs / probe.name / probe.filename
    expected = cyana_native(checked_bytes(path, probe.sha256), lower=probe.suffix == "lol")
    require(condition=expected.total() == len(SOURCE_LINES), message="Unexpected probe fact count")
    return run_bundle(
        inputs,
        out / probe.name,
        instance,
        (path,),
        {**INPUT_HASHES, probe.filename: probe.sha256},
        expected,
        detail=True,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, default=Path())
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--instance", choices=LOCAL_INSTANCES, default="bmrb_local")
    parser.add_argument("--prepare-only", action="store_true")
    args = parser.parse_args()
    out = args.out.resolve()
    manifest = prepare_probes(args.repository.resolve(), out)
    if args.prepare_only:
        print(json.dumps(manifest, indent=2))
        return 0
    cases = {probe.name: run_probe(out, probe, args.instance) for probe in PROBES}
    passed = all(
        case["summary"]["status"] == "completed"
        and case["scientific"] is not None
        and case["scientific"]["bound_facts"]["preserved"]
        for case in cases.values()
    )
    report = {"manifest": manifest, "instance": args.instance, "cases": cases, "all_preserved": passed}
    (out / "result.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
