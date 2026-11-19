"""Recompute the dossier's offline checks. Exit 1 on manifest or report drift."""

import argparse
import csv
import gzip
import hashlib
import json
import re
from collections import Counter
from decimal import Decimal, InvalidOperation
from difflib import SequenceMatcher
from pathlib import Path

import gemmi
from defusedxml import ElementTree
from indexed_controls import audit as audit_indexed
from pipp_sources import inspect as inspect_pipp
from shift_view import without_peaks

from bmrb_extract_evaluation import matched_cns
from bmrb_extract_evaluation.matched_bundle import (
    coordinate_categories,
    correspondence,
    frame_categories,
    star_categories,
)
from bmrb_extract_evaluation.packet_semantics import UnsupportedSourceSemanticsError, _tables, _xeasy_expected
from bmrb_extract_evaluation.packet_source_audit import _native_checks

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
STAR = {"nm-shi", "nm-uni-str", "nm-uni-nef"}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(value):
    return json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def load(path):
    return json.loads(path.read_text())


def body(path, comment="#"):
    return [
        (number, line.split(comment, 1)[0].split())
        for number, line in enumerate(path.read_text().splitlines(), 1)
        if line.split(comment, 1)[0].strip()
    ]


def duplicates(items):
    return [list(key) for key, count in Counter(items).items() if count > 1]


def number(value):
    result = Decimal(value)
    if not result.is_finite():
        raise ValueError(f"Nonfinite number {value}")
    return result


def lexical(path, row):
    selector = row["selector"]
    result = {"path": row["path"], "selector": selector}
    if selector in STAR:
        tables = _tables([path])
        counts = Counter()
        for table in tables:
            counts[table.category] += len(table.rows)
        result["loop_rows"] = dict(counts)
        result["saveframe_categories"] = dict(Counter(frame_categories(path.read_text())))
        shift_keys = [
            (
                table.source,
                index,
                *(
                    r.get(key, "?")
                    for key in ("entity_assembly_id", "comp_index_id", "comp_id", "atom_id", "ambiguity_code")
                ),
            )
            for index, table in enumerate(tables)
            if table.category == "atom_chem_shift"
            for r in table.rows
        ]
        result["repeated_shift_assignment_keys"] = [key[1:] for key in duplicates(shift_keys)]
        for table in tables:
            if table.category in {"atom_chem_shift", "nef_chemical_shift"}:
                for r in table.rows:
                    value = r.get("val", r.get("value"))
                    if value not in {".", "?"}:
                        number(value)
        return {**result, "checks": ["STAR lexical structure, loop arity and shift values"], "errors": []}
    if selector in {"co-cif", "co-pdb"}:
        model = gemmi.read_structure(str(path))
        if not len(model) or not any(len(chain) for chain in model[0]):
            raise ValueError("No coordinate residues")
        return {**result, "models": len(model), "checks": ["Gemmi coordinate parse"], "errors": []}

    source = row["source"]
    hints = {"nm-pea-xea": "xeasy", "nm-pea-vie": "nmrview", "nm-pea-ari": "aria", "nm-pea-pip": "nmrpipe"}
    hint = hints.get(selector, "")
    if path.name == "noes.tab":
        hint = "dynamo"
    elif path.name == "1d3z_pred.tab":
        hint = "talos"
    # The bounded CNS parser requires explicit segids, so use the dedicated
    # single-chain archival profile below for the exactly pinned excerpt.
    if path.name == "02_hbonds.tbl":
        records = matched_cns.restraints(path.read_text())
        return {**result, "observations": len(records), "checks": ["38 direct CNS selections"], "errors": []}
    try:
        checks, errors, _ = _native_checks(path, f"/{hint}/{source}", selector)
    except UnsupportedSourceSemanticsError as exc:
        checks, errors = [], []
        result["parser_limitation"] = str(exc)
    if selector == "nm-pea-xea":
        records, _ = _xeasy_expected(path)
        result["observations"] = len(records)
        result["repeated_ids"] = duplicates((r["id"],) for r in records)
    if selector == "nm-pea-pip" and path.suffix == ".tab":
        rows = [(line, values) for line, values in body(path) if values[0].isdigit()]
        result["observations"] = len(rows)
        result["duplicate_peak_ids"] = duplicates((values[0],) for _, values in rows)
    if path.suffix == ".xml" and not errors:
        document = ElementTree.parse(path).getroot()
        result["xml_elements"] = dict(Counter(node.tag for node in document.iter()))
    if path.suffix in {".txt", ".tab", ".tbl", ".list", ".upl", ".prot", ".itp", ".RST", ".cst", ".noa", ".mr"}:
        lines = body(path)
        result["noncomment_lines"] = len(lines)
        result["repeated_identical_lines"] = len(lines) - len({tuple(values) for _, values in lines})
    return {
        **result,
        "checks": checks,
        "errors": errors,
        "coverage": "bounded parser" if checks else "no automated record parser for this dialect",
    }


def cyana(directory, coordinate, rows):
    model = gemmi.read_structure(str(coordinate))[0]
    residues = {str(r.seqid.num): r for r in model[0] if r.het_flag == "A"}
    if len(model) != 1 or len(residues) != len(model[0]):
        raise ValueError("6SVC profile expects unique author residue numbers on one polymer chain")
    label_residues = {str(r.label_seq): r for r in residues.values()}
    checks = {
        "numbering": {
            "upl": "PDB author residue number",
            "prot_and_peaks": "label_seq_id from matching 6SVC/BMRB 34432",
            "label_to_author": {key: str(r.seqid) for key, r in label_residues.items()},
        }
    }
    for row in rows:
        selector = row["selector"]
        path = directory / row["path"]
        numbering = residues if selector == "nm-res-cya" else label_residues
        atoms = {(i, a.name) for i, residue in numbering.items() for a in residue}
        missing, seen, errors = [], [], []
        if selector == "nm-res-cya":
            for line, values in body(path):
                if len(values) != 7:
                    errors.append({"line": line, "reason": "Expected seven literal UPL fields"})
                    continue
                i, res_i, atom_i, j, res_j, atom_j, upper = values
                bound = number(upper)
                if bound <= 0:
                    errors.append({"line": line, "reason": "Zero/negative bound requires producer grouping semantics"})
                for index, name, atom in ((i, res_i, atom_i), (j, res_j, atom_j)):
                    if (index, atom) not in atoms or residues[index].name != name:
                        missing.append([line, index, name, atom])
                pair = sorted(((i, atom_i), (j, atom_j)))
                seen.append((*pair[0], *pair[1], str(bound.normalize())))
        elif selector == "nm-aux-xea":
            for line, values in body(path):
                if len(values) != 5 or not values[0].isdigit():
                    errors.append({"line": line, "reason": "Expected five PROT fields and integer ID"})
                    continue
                peak_id, shift, error, atom, residue = values
                number(shift)
                number(error)
                seen.append((peak_id,))
                if (residue, atom) not in atoms:
                    missing.append([line, residue, atom])
        elif selector == "nm-pea-xea":
            for line, values in body(path):
                if len(values) != 13:
                    errors.append({"line": line, "reason": "Unsupported XEASY row width"})
                    continue
                seen.append((values[0],))
                for assignment in values[-3:]:
                    atom, _, index = assignment.rpartition(".")
                    if assignment not in {"0", "?"} and (index, atom) not in atoms:
                        missing.append([line, assignment])
        else:
            continue
        checks[row["path"]] = {
            "records_with_checked_shape": len(seen),
            "unresolved": missing,
            "errors": errors,
            "duplicate_keys": duplicates(seen),
        }
    return checks


def unified_references(path, coordinate):
    model = gemmi.read_structure(str(coordinate))[0]
    coordinates = {
        (chain.name, str(res.seqid).strip(), res.name): {a.name for a in res}
        for chain in model
        for res in chain
        if res.het_flag == "A"
    }
    tables = _tables([path])
    if path.suffix == ".nef":
        category_keys = {
            "nef_chemical_shift": ("",),
            "nef_distance_restraint": ("_1", "_2"),
            "nef_dihedral_restraint": ("_1", "_2", "_3", "_4"),
            "nef_sequence": ("",),
        }
        keys = ("chain_code", "sequence_code", "residue_name", "atom_name")
    else:
        atoms = coordinate_categories(coordinate)["atom_site"]
        coordinates = {}
        for r in atoms:
            key = (r["label_asym_id"], r["label_seq_id"], r["label_comp_id"])
            coordinates.setdefault(key, set()).add(r["label_atom_id"])
        category_keys = {"gen_dist_constraint": ("_1", "_2")}
        assemblies = {
            (r["id"], r["entity_id"]): r["asym_id"]
            for table in tables
            if table.category == "entity_assembly"
            for r in table.rows
        }
        keys = ("asym_id", "comp_index_id", "comp_id", "atom_id")

    result = {}
    for table in tables:
        if table.category not in category_keys:
            continue
        report = result.setdefault(
            table.category,
            {
                "rows": 0,
                "unresolved_residues": [],
                "unresolved_atoms": [],
                "nef_nonliteral_references": [],
            },
        )
        for row in table.rows:
            report["rows"] += 1
            for suffix in category_keys[table.category]:
                chain, index, residue, atom = (row.get(key + suffix) for key in keys)
                if path.suffix != ".nef":
                    chain = assemblies.get((row.get("entity_assembly_id" + suffix), row.get("entity_id" + suffix)))
                target = coordinates.get((chain, index, residue))
                reference = [report["rows"], chain, index, residue, atom]
                if target is None:
                    report["unresolved_residues"].append(reference)
                elif atom is not None and atom not in target:
                    if path.suffix == ".nef" and atom.endswith(("%", "x", "y")):
                        base = atom[:-1]
                        candidates = sorted(name for name in target if re.fullmatch(re.escape(base) + r"\d{1,2}", name))
                        if candidates:
                            report["nef_nonliteral_references"].append([*reference, candidates])
                            continue
                    report["unresolved_atoms"].append(reference)
    return result


def verify_extraction(path, evidence):
    parent = REPO / evidence["parent"]
    first, last = evidence["decompressed_byte_range_half_open"]
    if not parent.resolve().is_relative_to(REPO) or not 0 <= first < last:
        raise ValueError(f"Invalid extraction reference for {path.name}")
    if gzip.decompress(parent.read_bytes())[first:last] != path.read_bytes():
        raise ValueError(f"Archive extraction differs for {path.name}")


def verify_input(case, row):
    path = case / row["path"]
    source = REPO / row["source"]
    if path.resolve().parent != (case / "inputs").resolve() or path.is_symlink():
        raise ValueError(f"Unsafe upload path {path}")
    if not source.resolve().is_relative_to(REPO):
        raise ValueError(f"Unsafe source path {source}")
    if path.stat().st_size != row["bytes"] or digest(path) != row["sha256"]:
        raise ValueError(f"Upload hash or size drift: {path.name}")
    if digest(source) != row["source_sha256"]:
        raise ValueError(f"Parent hash drift: {source.name}")
    if row["operation"] == "remove_spectral_peak_saveframes":
        expected, removed = without_peaks(source.read_bytes())
        if path.read_bytes() != expected or removed != row["removed_saveframes"]:
            raise ValueError(f"STAR view differs from declared extraction: {path.name}")
    elif path.read_bytes() != source.read_bytes():
        raise ValueError(f"Source copy differs: {path.name}")
    if row.get("verified_archive_extraction"):
        verify_extraction(path, row["verified_archive_extraction"])
    return path


def talos_lead(lead):
    shift_file, model = lead / "bmr27468_3.str", lead / "6YEG.cif"
    star = star_categories(shift_file)
    coordinates = coordinate_categories(model)
    original = "".join(
        gemmi.find_tabulated_residue(row["comp_id"]).one_letter_code for row in star["entity_comp_index"]
    )
    deposited = "".join(
        gemmi.find_tabulated_residue(row["mon_id"]).one_letter_code for row in coordinates["entity_poly_seq"]
    )
    prediction = "".join(
        "".join(line.split()[2:])
        for line in (lead / "talos-pred.txt").read_text().splitlines()
        if line.startswith("DATA SEQUENCE ")
    )
    differences = []
    for tag, a, b, c, d in SequenceMatcher(None, original, deposited, autojunk=False).get_opcodes():
        if tag != "equal":
            differences.append({
                "op": tag,
                "STAR_start_1based": a + 1,
                "STAR": original[a:b],
                "CIF_start_1based": c + 1,
                "CIF": deposited[c:d],
            })
    atom_keys = {(r["auth_seq_id"], r["label_comp_id"], r["label_atom_id"]) for r in coordinates["atom_site"]}
    shifts = star["atom_chem_shift"]
    missing = [r for r in shifts if (r["auth_seq_id"], r["comp_id"], r["atom_id"]) not in atom_keys]
    return {
        "label_based_audit": correspondence(shift_file, model),
        "sequence_comparison": {
            "STAR_length": len(original),
            "CIF_length": len(deposited),
            "prediction_matches_STAR_sequence": prediction == original,
            "differences": differences,
        },
        "author_number_audit": {
            "matched_atoms": len(shifts) - len(missing),
            "unresolved_by_element": dict(Counter(r["atom_type"] for r in missing)),
        },
        "scope": "Author-number and sequence observations. Exact shift precursor and refinement use remain unresolved.",
    }


def check_case(case):
    provenance = load(case / "provenance.json")
    plan = load(case / "submission.json")
    inputs = provenance["inputs"]
    records, errors, molecular = [], [], {}
    present = {str(path.relative_to(case)) for path in (case / "inputs").glob("*")}
    if len({row["path"] for row in inputs}) != len(inputs):
        errors.append("Duplicate manifest path")
    if present != {row["path"] for row in inputs}:
        errors.append("Upload directory differs from provenance")
    if plan["upload_plan"] != [{key: row[key] for key in ("path", "selector", "role", "sha256")} for row in inputs]:
        errors.append("Upload plan differs from provenance")
    selectors = load(ROOT / "service-selectors.json")["labels"]
    for row in inputs:
        if row["selector"] not in selectors:
            errors.append(f"Unknown live selector: {row['selector']}")
    paths = {}
    for item in provenance["references"]:
        path = REPO / item["source"]
        if not path.is_file() or not path.resolve().is_relative_to(REPO) or digest(path) != item["sha256"]:
            errors.append(f"Reference hash/path drift: {item['source']}")
        elif item.get("verified_archive_extraction"):
            try:
                verify_extraction(path, item["verified_archive_extraction"])
            except (ValueError, OSError) as exc:
                errors.append(str(exc))
    for row in inputs:
        try:
            path = verify_input(case, row)
            records.append(lexical(path, row))
            paths.setdefault(row["selector"], []).append(path)
        except (ValueError, OSError, RuntimeError, InvalidOperation) as exc:
            errors.append(f"{row['path']}: {exc}")
    coordinate = (paths.get("co-cif") or paths.get("co-pdb") or [None])[0]
    star = (paths.get("nm-shi") or paths.get("nm-uni-str") or paths.get("nm-uni-nef") or [None])[0]
    if coordinate and star:
        try:
            if star.suffix != ".nef":
                molecular["shift_coordinate"] = correspondence(star, coordinate)
            if star.suffix == ".nef" or "nm-uni-str" in paths:
                molecular["unified_references"] = unified_references(star, coordinate)
            if case.name in {"cyana-6svc", "xeasy-6svc", "sparky-6svc", "sparky-save-6svc"}:
                molecular["cyana_profile"] = cyana(case, coordinate, inputs)
            if case.name in {"amber-6nom", "gromacs-6nom"}:
                amber = case.name == "amber-6nom"
                code = "amb" if amber else "gro"
                atoms = coordinate_categories(coordinate)["atom_site"]
                coordinate_atoms = {(r["label_seq_id"], r["label_comp_id"], r["label_atom_id"]) for r in atoms}
                molecular["indexed_restraints"] = audit_indexed(
                    paths[f"nm-aux-{code}"][0],
                    paths[f"nm-res-{code}"][0],
                    coordinate_atoms,
                    amber,
                )
            if case.name == "star-6r28":
                report = molecular["shift_coordinate"]
                links = report["accession_links"]
                if links["source_entry_id"] == links["coordinate_entry_id"] == "6R28":
                    report["study_binding"] = "Both files use the same PDB entry ID in the wwPDB example."
            if case.name == "cns-2l9r" and "nm-res-cns" in paths:
                hbond_path = paths["nm-res-cns"][0]
                geometry = matched_cns.geometry(coordinate, star, matched_cns.restraints(hbond_path.read_text()))
                molecular["cns_geometry"] = {k: v for k, v in geometry.items() if k != "measurements"}
        except (ValueError, KeyError, OSError, RuntimeError, InvalidOperation) as exc:
            molecular["check_error"] = str(exc)
    if case.name == "talos-1d3z":
        lead = REPO / "source-packets/2026-11-19/talos-1d3z/acquired-2026-11-19"
        molecular["6YEG_alternate_lead"] = talos_lead(lead)
    if case.name == "sybyl-5niq":
        parents = REPO / "source-packets/2026-11-19/sybyl-5niq/parents"
        selection = load(parents / "selection.json")
        original = parents / "sources/1_Peptide14_restraints.txt"
        included = set(selection["retained_one_based_lines"])
        parent_lines = original.read_text().splitlines()
        omitted = [
            {"line": i, "record": text} for i, text in enumerate(parent_lines, 1) if i != 1 and i not in included
        ]
        molecular["sybyl_selection"] = {
            "parent_data_rows": len(parent_lines) - 1,
            "included": len(included),
            "omitted_rows": omitted,
            "scope": "Literal coordinate atom subset. Complete pseudoatom/prime naming is unresolved.",
        }
    if case.name == "aria-peaks-5lg9":
        parent = REPO / "source-packets/2026-11-19/aria-peaks-5lg9/acquired-2026-11-19/5lg9.mr.gz"
        xml = gzip.decompress(parent.read_bytes())
        marker = xml.index(b"# Restraints file 2:")
        second = xml[xml.index(b"\n", marker) + 1 :]
        try:
            ElementTree.fromstring(second)
        except ElementTree.ParseError as exc:
            molecular["second_archived_aria_spectrum"] = {"parse_error": str(exc), "available_bytes": len(second)}
    if case.name.startswith("pipp-"):
        try:
            directory = REPO / "source-packets/2026-11-19" / case.name / "acquired-2026-11-19"
            molecular = inspect_pipp(directory)
        except (ValueError, KeyError, OSError, RuntimeError, InvalidOperation) as exc:
            molecular["check_error"] = str(exc)
    for item in records:
        if item.get("saveframe_categories", {}).get("spectral_peak_list") and any(
            row["selector"].startswith("nm-pea-") for row in inputs
        ):
            errors.append("STAR peak saveframes overlap a separate peak upload")
    for item in records:
        errors.extend(f"{item['path']}: {message}" for message in item["errors"])
    if plan["readiness"] == "ready":
        if not coordinate or not star:
            errors.append("Ready OneDep case lacks coordinate or shift/unified data")
        if "check_error" in molecular:
            errors.append("Ready case has a failed correspondence check")
        if any(value["unresolved_residues"] for value in molecular.get("unified_references", {}).values()):
            errors.append("Ready case has unresolved unified residue identities")
        if any(value["unresolved_atoms"] for value in molecular.get("unified_references", {}).values()):
            errors.append("Ready unified case has unresolved literal atom references")
        linkage = molecular.get("shift_coordinate", {})
        links = linkage.get("accession_links", {})
        molecular_errors = set(linkage.get("errors", []))
        if linkage.get("study_binding"):
            molecular_errors.difference_update(links["errors"])
        if molecular_errors or linkage.get("unresolved_atom_names"):
            errors.append("Ready case has unresolved shift/coordinate correspondence")
    return {
        "manifest_and_syntax_errors": errors,
        "files": records,
        "disposition": plan["readiness"],
        "declared_blockers": plan["blockers"],
        "scope_note": plan["scope_note"],
        "scope": "Bounded offline parsing and correspondence. See expected invariants and case review.",
    }, molecular


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Refresh deterministic case snapshots")
    parser.add_argument("--case", help="Run one dossier case")
    args = parser.parse_args()
    cases = sorted((ROOT / "cases").iterdir())
    with (ROOT / "review-index.csv").open() as handle:
        index = {row["case"]: row for row in csv.DictReader(handle)}
    with (ROOT / "coverage-matrix.csv").open() as handle:
        coverage = list(csv.DictReader(handle))
    if set(index) != {case.name for case in cases} or any(
        case and case not in index for row in coverage for case in row["cases"].split(";")
    ):
        parser.error("Case index, coverage matrix and case directory inventory disagree")
    if args.case:
        cases = [case for case in cases if case.name == args.case]
        if not cases:
            parser.error("Unknown case")
    drift = []
    statuses = Counter()
    for case in cases:
        report, molecular = check_case(case)
        statuses[report["disposition"]] += 1
        row = index[case.name]
        plan = load(case / "submission.json")
        feedback = load(case / "feedback.json")["services"]
        expected_files = (
            "README.md",
            "provenance.md",
            "submission.md",
            "feedback.md",
            "expected-science.md",
            "review.md",
            "outputs/README.md",
            "validation/expected-invariants.json",
        )
        if (
            row["readiness"] != plan["readiness"]
            or int(row["staged_input_files"]) != len(plan["upload_plan"])
            or (plan["readiness"] != "ready" and not plan["blockers"])
            or any(not (case / name).exists() for name in expected_files)
            or set(feedback) != set(plan["services"])
        ):
            drift.append(f"{case.name} dossier contract")
        if plan["status"] == "not_submitted" and (
            plan["executed_commands"]
            or any(entry["status"] != "not_submitted" for entry in feedback.values())
            or any(
                set((case / "outputs" / host).iterdir()) != {case / "outputs" / host / "README.md"} for host in feedback
            )
        ):
            drift.append(f"{case.name} unsubmitted capture contract")
        if report["manifest_and_syntax_errors"]:
            drift.append(f"{case.name} has integrity or input syntax failures")
        print(
            f"{case.name:<27} {report['disposition']:<8} {len(report['manifest_and_syntax_errors'])} integrity/syntax findings"
        )
        for name, payload in (
            ("preflight-report.json", report),
            ("correspondence.json", molecular),
            ("input-inventory.json", load(case / "provenance.json")["inputs"]),
        ):
            path = case / "validation" / name
            if args.write:
                path.write_text(dump(payload))
            elif not path.exists() or path.read_text() != dump(payload):
                drift.append(str(path.relative_to(ROOT)))
    print(dict(statuses))
    if drift:
        print("Snapshot drift: " + ", ".join(drift))
    return bool(drift)


if __name__ == "__main__":
    raise SystemExit(main())
