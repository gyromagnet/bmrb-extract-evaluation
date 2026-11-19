"""Verify archived PIPP parent bytes, record fields and literal residue matches."""

import gzip
import hashlib
import json
import re
from collections import Counter
from decimal import Decimal

import gemmi

from bmrb_extract_evaluation.matched_bundle import correspondence
from bmrb_extract_evaluation.shift_profile import frames


def sha(data):
    return hashlib.sha256(data).hexdigest()


def inspect(directory):
    manifest = json.loads((directory / "acquisition-manifest.json").read_text())
    parents = {}
    for parent in manifest["parents"]:
        path = directory / parent["name"]
        payload = path.read_bytes()
        if len(payload) != parent["size"] or sha(payload) != parent["sha256"]:
            raise ValueError(f"PIPP parent identity differs: {path.name}")
        parents[path.suffix] = path
    coord, star = parents[".cif"], parents[".str"]
    full = star.read_bytes()
    saveframes = {frame.name: frame for frame in frames(star) if frame.name.startswith("spectral_peak_list_")}
    model = gemmi.read_structure(str(coord))[0]
    index = {(chain.name, res.seqid.num): res for chain in model for res in chain if res.het_flag == "A"}
    reports = []
    for item in manifest["peak_lists"]:
        extraction = (directory / item["filename"]).read_bytes()
        start, end = item["byte_range_half_open"]
        if (
            full[start:end] != extraction
            or sha(extraction) != item["sha256"]
            or not full[:start].endswith(b"\n;\n")
            or not full[end:].startswith(b"\n;\n")
        ):
            raise ValueError(f"Invalid PIPP extraction boundary: {item['filename']}")
        frame = saveframes[item["saveframe"]]
        details = frame.scalars.get("spectral_peak_list.details", "")
        mappings = [("A", 0, 1, 106)]
        if manifest["accession"] == "30093":
            mappings = [("A", 612, 1, 117), ("B", -200, 201, 306)]
            # A missing local note is tested using the documented numbering
            # elsewhere in the deposit. Matching residues do not establish
            # the intended sample or assignment semantics of these frames.
            if "CikA is offset" in details and "KaiB is offset" not in details:
                mappings = [("A", 612, 1, 117)]
        report = check_table(extraction, item, mappings, index)
        report.update({
            "saveframe": item["saveframe"],
            "depositor_numbering_note": details,
            "experiment_id": frame.scalars.get("spectral_peak_list.experiment_id"),
            "sample_id": frame.scalars.get("spectral_peak_list.sample_id"),
            "numbering_support": "depositor note" if "offset" in details else "tested coordinate hypothesis",
            "tested_mappings_chain_delta_and_range": mappings,
        })
        reports.append(report)
    archive = gzip.decompress(parents[".gz"].read_bytes()).decode("latin1")
    return {
        "shift_coordinate": correspondence(star, coord),
        "pipp": reports,
        "restraint_members": re.findall(r"(?m)^# Restraints file.*$", archive),
        "limitations": [
            "Assignment alternatives, group symbols and scientific equivalence require producer review.",
            "Archive companion restraint atoms were inventoried by member. Full restraint mapping remains open.",
        ],
    }


def check_table(extraction, item, mappings, index):
    counts = Counter()
    unresolved, unsupported, errors, ids = [], [], [], []
    columns = []
    for line, text in enumerate(extraction.decode().splitlines(), 1):
        text = text.strip()
        if text.startswith("VARS"):
            columns = text.split()[1:]
        if not text or not text[0].isdigit():
            continue
        axis = columns.index("X")
        intensity = columns.index("Intensity")
        fields = text.split(maxsplit=intensity + 1)
        if len(fields) < intensity + 1 or intensity - axis != item["dimensions"]:
            errors.append([line, text])
            continue
        if any(not Decimal(value).is_finite() for value in fields[axis : intensity + 1]):
            errors.append([line, text])
            continue
        ids.append(fields[0])
        tail = fields[intensity + 1] if len(fields) > intensity + 1 else ""
        for match in re.finditer(r"\b([A-Z])(\d+)\.([A-Za-z0-9,#|%*'+-]+)", tail):
            aa, local, atoms = match.groups()
            local = int(local)
            residues = [
                index.get((chain, local + delta)) for chain, delta, low, high in mappings if low <= local <= high
            ]
            matching = [
                r for r in residues if r is not None and gemmi.find_tabulated_residue(r.name).one_letter_code == aa
            ]
            if len(matching) != 1:
                unresolved.append([line, match.group(), "residue correspondence"])
            else:
                counts["literal_residue_matches"] += 1
                names = {a.name for a in matching[0]}
                for atom in re.split(r"[,|]", atoms):
                    if atom in names or (atom == "HN" and "H" in names):
                        counts["literal_or_HN_atom_matches"] += 1
                    else:
                        unsupported.append([line, match.group(), atom])
        if tail and not re.search(r"\b[A-Z]\d+\.", tail):
            counts["nonempty_assignment_without_literal_residue"] += 1
    return {
        "table": item["filename"],
        "dimensions": item["dimensions"],
        "records": len(ids),
        "shape_errors": errors,
        "repeated_peak_ids": sorted(k for k, n in Counter(ids).items() if n > 1),
        "match_counts": dict(counts),
        "residue_discrepancies": unresolved,
        "nonliteral_or_unresolved_atoms": unsupported,
    }
