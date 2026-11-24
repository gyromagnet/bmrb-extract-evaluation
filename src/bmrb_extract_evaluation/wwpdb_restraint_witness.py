"""Hash-bound restraint comparisons for the 2L9R and 6SVC archive witnesses.

A reproduced historical defect is a successful regression, not a scientific pass.
No claim is made about unexamined restraints, pseudoatom expansion or OneDep review.
"""

from __future__ import annotations

import argparse
import gzip
import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

from bmrb_extract_evaluation.corpus_shift_preservation import _Lexer
from bmrb_extract_evaluation.matched_cns import restraints
from bmrb_extract_evaluation.packet_semantics import _star_loop
from bmrb_extract_evaluation.wwpdb_archive_pairs import digest, gzip_inventory

# Identities from the 2026-11-23 public acquisition and retained packet/output.
PINS = {
    "2l9r": {
        "v1": "cde5665bd82544e5908954ef7d081e28d20b9c3fed03b54989eccb2896d83479",
        "v2": "8cc571b8ec6882b0de8a7bb0ee66493368c3349855091fdb30dc83b0fd21ce77",
        "input": "3b742481f2e4b0ce4269856c15632c5c81b60d29701f389eef435067f4674fd2",
        "output": "bae31628225b36f364198f4812f9174db73e738c11519f00311ab386c359a18a",
    },
    "6svc": {
        "v1": "504b3b0d49add491856cd151238f38a2b22206022a91c7b5e38a843429304217",
        "v2": "b4e85bd5c669ed47a61e4737bfb41c83b27d14990d256ed85407986f1e1fbc03",
        "input": "5649c9dcd8812835a03b6788c8c67f8d54ad1bd50e9a4bf47700fc2c8ca23a2c",
        "output": "e3cf3f2d8e110a2ce77bb65d5eacf3d085118caca274cd9281c5eb00e3f50927",
    },
}
CNS_START, CNS_END = 1856, 1893
LOL_START, LOL_END = 33, 722
UPL_START, UPL_END = 787, 1389
CNS_COUNT = 38
LOL_COUNT = 690
UPL_COUNT = 603
CYANA_FIELDS = 7
MISSING = {".", "?", ""}

type Atom = tuple[str, str, str]
type Pair = tuple[Atom, Atom]
type Row = dict[str, str]


@dataclass(frozen=True)
class Bound:
    pair: Pair
    lower: Decimal | None
    upper: Decimal | None
    target: Decimal | None = None


def require(*, condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def unordered(left: Atom, right: Atom) -> Pair:
    return (left, right) if left <= right else (right, left)


def number(value: str) -> Decimal | None:
    if value in MISSING:
        return None
    result = Decimal(value)
    require(condition=result.is_finite(), message="Nonfinite distance")
    return result


def checked_bytes(path: Path, sha256: str) -> bytes:
    raw = path.read_bytes()
    require(condition=digest(raw) == sha256, message=f"Changed evidence: {path}")
    return raw


def archived(root: Path, pdb: str, version: str) -> bytes:
    name = f"{pdb}.mr.gz" if version == "v1" else f"{pdb}_mr.str.gz"
    path = root / pdb / name
    raw = checked_bytes(path, PINS[pdb][version])
    manifest = json.loads((root / "manifest.json").read_text())
    record = manifest["cases"][pdb][version]
    require(condition=record["status"] == "present", message=f"Archive is not acquired: {path}")
    for key, value in gzip_inventory(raw).items():
        require(condition=record[key] == value, message=f"Manifest identity mismatch: {path}: {key}")
    return gzip.decompress(raw)


def section(raw: bytes, first: int, last: int) -> bytes:
    return b"".join(raw.splitlines(keepends=True)[first - 1 : last])


def distance_rows(text: str, path: Path) -> tuple[Row, ...]:
    """Use the independent STAR tokenizer, retaining every member and list ID."""
    tokens = _Lexer(text).tokenize()
    rows: list[Row] = []
    index = 0
    while index < len(tokens):
        token = tokens[index]
        if token.bare and token.value.casefold() == "loop_":
            table, end = _star_loop(tokens, index, path)
            require(
                condition=end < len(tokens) and tokens[end].bare and tokens[end].value.casefold() == "stop_",
                message=f"Unterminated loop at line {token.line}",
            )
            if table.category == "gen_dist_constraint":
                rows.extend(table.rows)
            index = end
        index += 1
    require(condition=bool(rows), message="No distance restraint rows")
    return tuple(rows)


def groups(rows: tuple[Row, ...]) -> dict[tuple[str, str], list[Row]]:
    """IDs repeat between lists, never collapse them globally."""
    result: dict[tuple[str, str], list[Row]] = defaultdict(list)
    for row in rows:
        key = row["gen_dist_constraint_list_id"], row["id"]
        require(condition=not MISSING.intersection(key), message="Missing logical restraint identity")
        result[key].append(row)
    return dict(result)


def author_pair(row: Row, atom_field: str) -> Pair:
    atoms: list[Atom] = []
    for side in (1, 2):
        suffix = str(side)
        atom = (
            row[f"auth_seq_id_{suffix}"],
            row[f"auth_comp_id_{suffix}"],
            row[f"{atom_field}_{suffix}"],
        )
        require(condition=not MISSING.intersection(atom), message="Missing author endpoint")
        atoms.append(atom)
    return unordered(atoms[0], atoms[1])


def cyana_native(raw: bytes, *, lower: bool) -> Counter[Bound]:
    """Read native UPL or LOL records without changing the direction of a bound."""
    result: Counter[Bound] = Counter()
    for line in raw.decode("utf-8").splitlines():
        fields = line.partition("#")[0].split()
        if not fields:
            continue
        require(condition=len(fields) == CYANA_FIELDS, message=f"Unsupported CYANA record: {line}")
        value = number(fields[6])
        require(condition=value is not None and value > 0, message=f"Invalid CYANA bound: {line}")
        pair = unordered((fields[0], fields[1], fields[2]), (fields[3], fields[4], fields[5]))
        result[Bound(pair, value if lower else None, None if lower else value)] += 1
    return result


def cyana_star(rows: tuple[Row, ...], atom_field: str) -> Counter[Bound]:
    """Count logical records, checking every expanded member's original fact."""
    result: Counter[Bound] = Counter()
    for members in groups(rows).values():
        facts = {
            Bound(
                author_pair(row, atom_field),
                number(row["distance_lower_bound_val"]),
                number(row["distance_upper_bound_val"]),
            )
            for row in members
        }
        require(condition=len(facts) == 1, message="Members disagree on their original CYANA fact")
        result[next(iter(facts))] += 1
    return result


def as_upper(facts: Counter[Bound]) -> Counter[Bound]:
    """Model the observed lower-to-upper loss; not a scientific normalization."""
    result: Counter[Bound] = Counter()
    for fact, count in facts.items():
        require(condition=fact.lower is not None and fact.upper is None, message="Not a lower-only native bound")
        result[Bound(fact.pair, None, fact.lower)] += count
    return result


def cns_native(raw: bytes) -> Counter[Bound]:
    result: Counter[Bound] = Counter()
    for record in restraints(raw.decode("utf-8")):
        pair = unordered((record.oxygen_residue, "A", "O"), (record.nitrogen_residue, "A", record.nitrogen_atom))
        result[Bound(pair, record.lower, record.upper, record.target)] += 1
    return result


def cns_endpoint(row: Row, side: int, atom_field: str) -> Atom:
    suffix = str(side)
    native_atom = row[f"{atom_field}_{suffix}"]
    standardized = "H" if native_atom == "HN" else native_atom
    sequence = row[f"comp_index_id_{suffix}"]
    chain = row[f"auth_asym_id_{suffix}"]
    if chain in MISSING:
        chain = row[f"pdb_strand_id_{suffix}"]
    require(
        condition=native_atom in {"O", "HN", "N"}
        and row[f"atom_id_{suffix}"] == standardized
        and row[f"auth_seq_id_{suffix}"] == sequence
        and row[f"entity_assembly_id_{suffix}"] == row[f"entity_id_{suffix}"] == "1"
        and chain == "A",
        message="Unresolved CNS atom/assembly correspondence",
    )
    return sequence, chain, native_atom


def cns_star(rows: tuple[Row, ...], atom_field: str, target_field: str) -> Counter[Bound]:
    result: Counter[Bound] = Counter()
    for members in groups(rows).values():
        require(condition=len(members) == 1, message="Expected one member per direct CNS restraint")
        row = members[0]
        require(condition=row["member_logic_code"] in MISSING, message="Unexpected CNS member logic")
        pair = unordered(cns_endpoint(row, 1, atom_field), cns_endpoint(row, 2, atom_field))
        result[
            Bound(
                pair,
                number(row["distance_lower_bound_val"]),
                number(row["distance_upper_bound_val"]),
                number(row[target_field]),
            )
        ] += 1
    return result


def compare(expected: Counter[Bound], observed: Counter[Bound]) -> dict[str, int | bool]:
    return {
        "expected": expected.total(),
        "observed": observed.total(),
        "matched": (expected & observed).total(),
        "missing": (expected - observed).total(),
        "excess": (observed - expected).total(),
        "preserved": expected == observed,
    }


def case_paths(repository: Path, case: str, filename: str, conversion: str) -> tuple[Path, Path]:
    root = repository / "scientific-review" / "cases" / case
    return (
        root / "inputs" / filename,
        root / "outputs" / "pdbj" / conversion / "download" / f"{conversion}_nmr-data.str",
    )


def check_cns(root: Path, repository: Path) -> dict:
    pdb = "2l9r"
    input_path, output_path = case_paths(repository, "cns-2l9r", "02_hbonds.tbl", "C_8000315")
    native = section(archived(root, pdb, "v1"), CNS_START, CNS_END)
    require(
        condition=native == checked_bytes(input_path, PINS[pdb]["input"]),
        message="CNS slice differs from submitted input",
    )
    expected = cns_native(native)
    v2 = distance_rows(archived(root, pdb, "v2").decode("utf-8"), root / pdb)
    hbond = tuple(row for row in v2 if row["gen_dist_constraint_list_id"] == "2")
    pdbj = distance_rows(checked_bytes(output_path, PINS[pdb]["output"]).decode("utf-8"), output_path)
    archive_result = compare(expected, cns_star(hbond, "auth_atom_id", "distance_val"))
    pdbj_result = compare(expected, cns_star(pdbj, "auth_atom_name", "target_val"))
    reproduced = expected.total() == CNS_COUNT and archive_result["preserved"] and pdbj_result["preserved"]
    return {
        "archive_v2": archive_result,
        "pdbj": pdbj_result,
        "scope": "direct CNS pairs, original names, chain/assembly, target and bounds",
        "sha256": PINS[pdb],
        "regression_reproduced": bool(reproduced),
    }


def check_cyana(root: Path, repository: Path) -> dict:
    pdb = "6svc"
    input_path, output_path = case_paths(repository, "cyana-6svc", "4_bundleShort.upl", "C_8000316")
    native = archived(root, pdb, "v1")
    lol = cyana_native(section(native, LOL_START, LOL_END), lower=True)
    upl_bytes = section(native, UPL_START, UPL_END)
    require(
        condition=upl_bytes == checked_bytes(input_path, PINS[pdb]["input"]),
        message="UPL slice differs from submitted input",
    )
    upl = cyana_native(upl_bytes, lower=False)
    v2 = distance_rows(archived(root, pdb, "v2").decode("utf-8"), root / pdb)
    archive = cyana_star(v2, "auth_atom_id")
    pdbj_rows = distance_rows(checked_bytes(output_path, PINS[pdb]["output"]).decode("utf-8"), output_path)
    pdbj = cyana_star(pdbj_rows, "auth_atom_name")
    scientific = compare(lol + upl, archive)
    historical_loss = compare(as_upper(lol) + upl, archive)
    recent = compare(upl, pdbj)
    reproduced = (
        lol.total() == LOL_COUNT
        and upl.total() == UPL_COUNT
        and historical_loss["preserved"]
        and not scientific["preserved"]
        and recent["preserved"]
    )
    return {
        "archive_v2": scientific,
        "archive_as_upper_loss_model": historical_loss,
        "source_lower_limit_count": lol.total(),
        "source_upper_limit_count": upl.total(),
        "pdbj_upl_only": recent,
        "scope": "author-pair/value/bound direction; expansion and averaging unchecked",
        "sha256": PINS[pdb],
        "regression_reproduced": bool(reproduced),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=Path("analysis/wwpdb-archive-pairs"))
    parser.add_argument("--repository", type=Path, default=Path())
    args = parser.parse_args()
    cases = {"2l9r": check_cns(args.archive, args.repository), "6svc": check_cyana(args.archive, args.repository)}
    reproduced = all(case["regression_reproduced"] for case in cases.values())
    print(json.dumps({"schema_version": 1, "regression_reproduced": reproduced, "cases": cases}, indent=2))
    return 0 if reproduced else 1


if __name__ == "__main__":
    raise SystemExit(main())
