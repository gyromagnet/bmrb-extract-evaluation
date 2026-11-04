"""Staged, offline qualification of individual sources, joins, and generated outputs.

Never calls the hosted web service or the NMR converter. Reuses the independent
source and output checkers, and never treats partial scientific coverage as
a complete deposition qualification.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from dataclasses import asdict
from pathlib import Path
from typing import Any

from bmrb_extract_evaluation.corpus_shift_preservation import compare_shifts as compare_shift_records
from bmrb_extract_evaluation.packet_semantics import (
    _get,
    _source_rows,
    _tables,
    verify,
    verify_integrity,
)
from bmrb_extract_evaluation.packet_source_audit import audit_packet


def _coordinate_atoms(paths: list[Path]) -> tuple[dict[tuple[str, str, str, str], list[str]], int]:
    """Require explicit CIF label identities; do not infer an auth-to-label map."""
    by_identity: dict[tuple[str, str, str, str], list[str]] = defaultdict(list)
    incomplete = 0
    for table in _tables(paths):
        if table.category != "atom_site":
            continue
        for row in table.rows:
            entity = _get(row, "label_entity_id")
            seq = _get(row, "label_seq_id")
            comp = _get(row, "label_comp_id")
            atom = _get(row, "label_atom_id")
            asym = _get(row, "label_asym_id")
            if None in (entity, seq, comp, atom, asym):
                incomplete += 1
                continue
            by_identity[(str(entity), str(seq), str(comp).upper(), str(atom).upper())].append(str(asym))
    return dict(by_identity), incomplete


def _shift_atoms(paths: list[Path]) -> tuple[Counter[tuple[str, str, str, str]], int]:
    """Only compare explicitly identified shift rows; implicit joins are unsafe."""
    rows: Counter[tuple[str, str, str, str]] = Counter()
    incomplete = 0
    for table in _tables(paths):
        if table.category != "atom_chem_shift":
            continue
        for row in table.rows:
            entity = _get(row, "entity_id")
            seq = _get(row, "seq_id")
            comp = _get(row, "comp_id")
            atom = _get(row, "atom_id")
            if None in (entity, seq, comp, atom):
                incomplete += 1
                continue
            rows[(str(entity), str(seq), str(comp).upper(), str(atom).upper())] += 1
    return rows, incomplete


def correlate_shifts_to_coordinates(packet: Path, manifest: dict[str, Any]) -> dict[str, Any]:
    """Match explicit entity/sequence/residue/atom keys without guessing chain IDs.

    Missing hydrogens and incomplete entity mappings are *unverified* in real
    packets, not necessarily invalid science. Synthetic generated references
    have a stricter declared atom-inventory contract.
    """
    model_paths = _source_rows(packet, manifest, "coordinates")
    shift_paths = _source_rows(packet, manifest, "chemical_shifts")
    if not model_paths or not shift_paths:
        return {
            "status": "not_applicable",
            "checked": False,
            "reason": "Requires separate coordinates and chemical shifts",
        }
    if len(model_paths) != 1:
        return {"status": "unverified", "checked": False, "reason": "Multiple coordinate models"}

    coordinates, unlabeled_coords = _coordinate_atoms(model_paths)
    shifts, unlabeled_shifts = _shift_atoms(shift_paths)
    unique = sum(count for key, count in shifts.items() if len(coordinates.get(key, ())) == 1)
    ambiguous = sum(count for key, count in shifts.items() if len(coordinates.get(key, ())) > 1)
    absent = sum(count for key, count in shifts.items() if key not in coordinates)
    examples = [key for key in shifts if key not in coordinates][:5]
    strict = manifest.get("generated_reference") is True

    errors: list[str] = []
    unverified: list[str] = []
    if not coordinates or not shifts:
        unverified.append("Missing labeled coordinate atoms or explicit shift identities")
    if unlabeled_coords or unlabeled_shifts:
        unverified.append("Some atom identities lack the required label/entity/sequence fields")
    if ambiguous:
        unverified.append("Entity/sequence/atom keys have multiple coordinate occurrences or chains")
    if absent:
        issue = f"{absent} shift assignments lack a matching explicit coordinate atom identity"
        if strict:
            errors.append(issue)
        else:
            unverified.append(issue + "; hydrogens or numbering differences may be legitimate")
    return {
        "status": "failed" if errors else "unverified" if unverified else "bounded_pass",
        "checked": bool(coordinates and shifts),
        "source_coordinate_identities": len(coordinates),
        "source_shift_records": sum(shifts.values()) + unlabeled_shifts,
        "uniquely_matched_shift_records": unique,
        "ambiguous_shift_records": ambiguous,
        "unmatched_shift_records": absent,
        "incomplete_coordinate_records": unlabeled_coords,
        "incomplete_shift_records": unlabeled_shifts,
        "unmatched_examples": examples,
        "errors": errors,
        "unverified": unverified,
        "limitations": [
            "No inferred entity-assembly to chain or auth-to-label mapping",
            "No peak-to-shift assignment correspondence",
            "No isotope, uncertainty, multiplicity or ambiguity-code qualification",
        ],
    }


def _source_report(packet: Path) -> dict[str, Any]:
    review = audit_packet(packet)
    files = []
    for source in review.sources:
        files.append({
            **asdict(source),
            "status": "failed" if source.errors else "unverified" if source.unverified else "bounded_pass",
        })
    return {
        "status": "failed" if (
            review.integrity_errors or review.consistency_errors or any(f["errors"] for f in files)
        ) else "unverified" if (review.unverified or any(f["unverified"] for f in files)) else "bounded_pass",
        "per_file": files,
        "coordinate_restraint_consistency": {
            "errors": list(review.consistency_errors),
            "unverified": list(review.unverified),
        },
        "integrity_errors": list(review.integrity_errors),
        "manifest_sha256": review.manifest_sha256,
    }


def _correlation_report(packet: Path, manifest: dict[str, Any], source: dict[str, Any]) -> dict[str, Any]:
    """Only report joins for source categories actually present in the packet."""
        purposes = {entry.get("purpose") for entry in manifest["files"] if entry.get("path")}
        has_model = "coordinates" in purposes
        if "restraints" not in purposes:
            restraint_correlation = {"status": "not_applicable", "reason": "No restraint input in packet"}
        elif not has_model:
            restraint_correlation = {"status": "not_applicable", "reason": "No coordinate input in packet"}
        else:
            findings = source["coordinate_restraint_consistency"]
            restraint_correlation = {
                **findings,
                "status": "failed" if findings["errors"] else "unverified" if findings["unverified"] else "bounded_pass",
                "limitations": "Packet-level geometry and scientific caveats are not complete restraint semantics",
            }
        peak_correlation = (
            {"status": "unverified", "reason": "Peak-to-shift assignment oracle is not implemented"}
            if "peaks" in purposes
            else {"status": "not_applicable", "reason": "No spectral peak input in packet"}
        )
        return {
            "shift_to_coordinate": correlate_shifts_to_coordinates(packet, manifest),
            "restraint_to_coordinate": restraint_correlation,
            "peak_to_shift": peak_correlation,
        }

def assess_stages(
    packet: Path,
    *,
    converted: list[Path] | None = None,
    coordinates: list[Path] | None = None,
    evidence: Path | None = None,
    baseline: Path | None = None,
) -> dict[str, Any]:
    """Keep parsing, source correlations, and output synthesis independent."""
    manifest_bytes = (packet / "packet.json").read_bytes()
    manifest = json.loads(manifest_bytes)
    integrity = verify_integrity(packet, manifest)
    result: dict[str, Any] = {
        "packet": manifest.get("packet_id", packet.name),
        "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
        "scientifically_qualified": False,
    }
    if integrity:
        result["status"] = "failed"
        result["source"] = {"status": "failed", "integrity_errors": integrity}
        result["correlations"] = {"status": "blocked", "reason": "Unverified input bytes"}
        result["synthesis"] = {"status": "blocked", "reason": "Unverified input bytes"}
        return result

    result["source"] = _source_report(packet)
    result["correlations"] = _correlation_report(packet, manifest, result["source"])
    if converted:
        # Provenance is mandatory for a scientific claim. The underlying
        # verifier can check semantic subsets, not the entire deposition.
        if any(
            path.resolve().is_relative_to(packet.resolve())
            for path in [*converted, *(coordinates or [])]
        ):
            result["synthesis"] = {
                "status": "failed",
                "errors": ["Source packet files must not be supplied as generated NMR or coordinate outputs"],
            }
        else:
            generated = verify(packet, converted, evidence, coordinates)
            result["synthesis"] = {
                "status": "failed" if not generated["pass"] and any(
                    section.get("errors") for section in generated.values() if isinstance(section, dict)
                ) else "unverified" if not generated["pass"] or evidence is None else "bounded_pass",
                "checked_subset": generated,
                "provenance_verified": evidence is not None and not generated.get("evidence", {}).get("errors"),
            }
    else:
        result["synthesis"] = {
            "status": "not_run",
            "reason": "Actual generated NMR-STAR/NEF outputs were not provided",
        }

    if baseline is None:
        result["additive_shift_preservation"] = {"status": "not_run"}
    elif not converted or len(converted) != 1:
        result["additive_shift_preservation"] = {
            "status": "unverified",
            "reason": "Specify exactly one actual generated NMR-STAR output for additive comparison",
        }
    else:
        baseline_bytes = baseline.read_bytes()
        augmented_bytes = converted[0].read_bytes()
        result["additive_shift_preservation"] = {
            "baseline_sha256": hashlib.sha256(baseline_bytes).hexdigest(),
            "augmented_sha256": hashlib.sha256(augmented_bytes).hexdigest(),
            "comparison": compare_shift_records(
                baseline_bytes.decode("utf-8"),
                augmented_bytes.decode("utf-8"),
            ),
            "provenance": "Paths only; verify both outputs independently against attempt artifact ledgers",
        }

    phases = (result["source"]["status"], result["synthesis"]["status"])
    correlation_failed = result["correlations"]["shift_to_coordinate"]["status"] == "failed"
    result["status"] = "failed" if "failed" in phases or correlation_failed else "unverified"
    result["interpretation"] = "No full scientific qualification; only explicitly checked properties count."
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--packet", required=True, type=Path)
    parser.add_argument("--converted", type=Path, action="append", default=[])
    parser.add_argument("--coordinates", type=Path, action="append", default=[])
    parser.add_argument("--evidence", type=Path)
    parser.add_argument("--baseline", type=Path, help="Actual NMR-STAR output from the parent experiment")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    try:
        report = assess_stages(
            args.packet,
            converted=args.converted,
            coordinates=args.coordinates,
            evidence=args.evidence,
            baseline=args.baseline,
        )
    except (OSError, ValueError, KeyError) as exc:
        report = {"status": "failed", "errors": [f"{type(exc).__name__}: {exc}"]}
    body = json.dumps(report, indent=2, sort_keys=True, default=str) + "\n"
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(body, encoding="utf-8")
    print(body, end="")
    return 1 if report["status"] == "failed" else 2 if report["status"] == "unverified" else 0


if __name__ == "__main__":
    raise SystemExit(main())
