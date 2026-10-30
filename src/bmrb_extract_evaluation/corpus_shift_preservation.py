"""Independently inventory NMR-STAR Atom_chem_shift data in retained evidence.

This intentionally supports a conservative, documented subset of STAR syntax.
Unknown syntax or uncertain scientific normalization never produces a pass.
The native converter and native validation reports are not used as an oracle.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path

# BMRB NMR-STAR dictionary: https://bmrb.io/dictionary/tag.php?tagcat=Atom_chem_shift
DECIMAL_FIELDS = frozenset({"val", "val_err", "assign_fig_of_merit"})
INTEGER_FIELDS = frozenset({
    "id",
    "entity_assembly_id",
    "entity_id",
    "comp_index_id",
    "seq_id",
    "atom_isotope_number",
    "ambiguity_code",
    "ambiguity_set_id",
    "assigned_chem_shift_list_id",
})
CHECK_FIELDS = (
    "id",
    "entity_assembly_id",
    "entity_id",
    "comp_index_id",
    "seq_id",
    "comp_id",
    "atom_id",
    "atom_type",
    "atom_isotope_number",
    "val",
    "val_err",
    "ambiguity_code",
    "ambiguity_set_id",
    "assigned_chem_shift_list_id",
    "occupancy",
    "assign_fig_of_merit",
)
MANDATORY_COMPARISON_FIELDS = frozenset({"comp_index_id", "comp_id", "atom_id", "val"})


class StarFormatError(ValueError):
    """The focused reader cannot securely interpret the supplied input."""


@dataclass(frozen=True)
class Token:
    value: str
    line: int
    bare: bool = True


@dataclass(frozen=True)
class ShiftRow:
    fields: dict[str, str]
    line: int
    loop: int


class _Lexer:
    """Tokenize STAR quoting and comments without interpreting scientific tags."""

    def __init__(self, source: str) -> None:
        """Position the lexical scanner at the first character."""
        self.source = source
        self.index = 0
        self.line = 1
        self.line_start = 0

    def _spaces_and_comments(self) -> None:
        while self.index < len(self.source):
            char = self.source[self.index]
            if char == "#":
                next_line = self.source.find("\n", self.index)
                self.index = len(self.source) if next_line < 0 else next_line
            elif char.isspace():
                if char == "\n":
                    self.line += 1
                    self.line_start = self.index + 1
                self.index += 1
            else:
                break

    def _semicolon(self) -> Token:
        start, here = self.index, self.line
        opening_end = self.source.find("\n", start)
        if opening_end < 0:
            msg = f"Unterminated semicolon text at line {here}"
            raise StarFormatError(msg)
        closer = self.source.find("\n;", opening_end)
        if closer < 0:
            msg = f"Unterminated semicolon text at line {here}"
            raise StarFormatError(msg)
        closing_end = closer + 2
        # A closing delimiter needs whitespace (or EOF), not a whole line.
        # Valid STAR loop rows can continue after the closing semicolon.
        if closing_end < len(self.source) and not self.source[closing_end].isspace():
            msg = f"Unexpected semicolon close syntax at line {here}"
            raise StarFormatError(msg)
        self.line += self.source.count("\n", start, closing_end)
        self.index = closing_end
        self.line_start = closer + 1
        return Token(self.source[start + 1 : closer], here, bare=False)

    def _quoted(self) -> Token:
        here = self.line
        quote = self.source[self.index]
        start = self.index + 1
        self.index = start
        while self.index < len(self.source):
            char = self.source[self.index]
            if char == "\n":
                msg = f"Newline inside quoted token at line {here}"
                raise StarFormatError(msg)
            if char == quote and (
                self.index + 1 == len(self.source)
                or self.source[self.index + 1].isspace()
                or self.source[self.index + 1] == "#"
            ):
                result = Token(self.source[start : self.index], here, bare=False)
                self.index += 1
                return result
            self.index += 1
        msg = f"Unterminated quoted token at line {here}"
        raise StarFormatError(msg)

    def _bare(self) -> Token:
        start, here = self.index, self.line
        while self.index < len(self.source) and not self.source[self.index].isspace():
            self.index += 1
        return Token(self.source[start : self.index], here)

    def tokenize(self) -> list[Token]:
        result = []
        while self.index < len(self.source):
            self._spaces_and_comments()
            if self.index == len(self.source):
                break
            char = self.source[self.index]
            if char == ";" and self.index == self.line_start:
                result.append(self._semicolon())
            elif char in "\"'":
                result.append(self._quoted())
            else:
                result.append(self._bare())
        return result


def _is_control(token: Token) -> bool:
    if not token.bare:
        return False
    lower = token.value.lower()
    return lower in {"stop_", "loop_", "global_"} or lower.startswith(("save_", "data_", "_"))


def _read_loop(
    tokens: list[Token], start: int, loop: int, category: str = "_atom_chem_shift"
) -> tuple[list[ShiftRow], int]:
    i = start + 1
    tags = []
    while i < len(tokens) and tokens[i].bare and tokens[i].value.startswith("_"):
        tags.append(tokens[i].value.lower())
        i += 1
    if not tags:
        msg = f"Loop without tags at line {tokens[start].line}"
        raise StarFormatError(msg)
    values = []
    while i < len(tokens) and not _is_control(tokens[i]):
        values.append(tokens[i])
        i += 1
    if len(values) % len(tags):
        msg = f"Loop at line {tokens[start].line}: incomplete row"
        raise StarFormatError(msg)
    rows = []
    shift_tags = [tag for tag in tags if tag.startswith(category + ".")]
    if shift_tags:
        if len(shift_tags) != len(tags):
            msg = f"Mixed category in chemical-shift loop at line {tokens[start].line}"
            raise StarFormatError(msg)
        names = [tag.partition(".")[2] for tag in tags]
        if len(set(names)) != len(names):
            msg = f"Duplicate chemical-shift tag at line {tokens[start].line}"
            raise StarFormatError(msg)
        for offset in range(0, len(values), len(tags)):
            row = values[offset : offset + len(tags)]
            rows.append(ShiftRow(dict(zip(names, (v.value for v in row), strict=True)), row[0].line, loop))
    if i < len(tokens) and tokens[i].bare and tokens[i].value.lower() == "stop_":
        i += 1
    return rows, i


def _category_rows(source: str, category: str) -> list[ShiftRow]:
    """Read one supported loop category without losing multiplicity or locations."""
    tokens = _Lexer(source).tokenize()
    rows: list[ShiftRow] = []
    loop = 0
    i = 0
    while i < len(tokens):
        if tokens[i].bare and tokens[i].value.lower() == "loop_":
            loop += 1
            chunk, i = _read_loop(tokens, i, loop, category)
            rows.extend(chunk)
        else:
            i += 1
    return rows


def shift_rows(source: str) -> list[ShiftRow]:
    """Return all chemical-shift loop rows; preserve duplicates and source lines."""
    return _category_rows(source, "_atom_chem_shift")


def _resolve_entity_ids(source: str, rows: list[ShiftRow]) -> tuple[list[ShiftRow], int]:
    """Recover a redundant missing Entity_ID only through an unambiguous assembly link.

    Explicit conflicting values and '?' stay unchanged. Never infer an entity
    from residue names, row position or an arbitrary default.
    """
    tokens = _Lexer(source).tokenize()
    if sum(token.bare and token.value.lower().startswith("data_") for token in tokens) != 1:
        return rows, 0
    mappings: dict[str, set[str]] = {}
    for row in _category_rows(source, "_entity_assembly"):
        assembly = row.fields.get("id", ".")
        entity = row.fields.get("entity_id", ".")
        if assembly not in {".", "?"} and entity not in {".", "?"}:
            key = _normalize("entity_assembly_id", assembly)
            mappings.setdefault(key, set()).add(_normalize("entity_id", entity))
    result, derived = [], 0
    for row in rows:
        fields = dict(row.fields)
        assembly = fields.get("entity_assembly_id", ".")
        choices = mappings.get(_normalize("entity_assembly_id", assembly), set())
        if fields.get("entity_id") == "." and len(choices) == 1:
            fields["entity_id"] = next(iter(choices))
            derived += 1
        result.append(ShiftRow(fields, row.line, row.loop))
    return result, derived


def _normalize(field: str, value: str) -> str:
    if value in {".", "?"}:
        return value
    if field in INTEGER_FIELDS and re.fullmatch(r"-?[0-9]+", value) is None:
        msg = f"Non-integer {field} value {value!r}"
        raise StarFormatError(msg)
    if field in DECIMAL_FIELDS | INTEGER_FIELDS:
        try:
            number = Decimal(value)
        except InvalidOperation as exc:
            msg = f"Non-numeric {field} value {value!r}"
            raise StarFormatError(msg) from exc
        if not number.is_finite():
            msg = f"Non-finite {field} value {value!r}"
            raise StarFormatError(msg)
        if field in INTEGER_FIELDS and number != number.to_integral_value():
            msg = f"Non-integral {field} value {value!r}"
            raise StarFormatError(msg)
        return str(number.normalize())
    return value


def _tuple(row: ShiftRow, fields: tuple[str, ...], *, normalized: bool) -> tuple[str, ...]:
    return tuple(_normalize(key, row.fields[key]) if normalized else row.fields[key] for key in fields)


def _unmatched(counter: Counter, fields: tuple[str, ...], rows: list[ShiftRow]) -> list[dict]:
    result = []
    for item, n in sorted(counter.items()):
        locations = [row.line for row in rows if _tuple(row, fields, normalized=True) == item]
        result.append({"fields": dict(zip(fields, item, strict=True)), "count": n, "candidate_lines": locations})
    return result


def _precision_changes(source_rows: list[ShiftRow], output_rows: list[ShiftRow], fields: tuple[str, ...]) -> list[str]:
    """Compare textual precision *within* matching scientific observations."""
    precision_fields = [field for field in fields if field in DECIMAL_FIELDS]
    by_source: dict[tuple[str, ...], list[ShiftRow]] = {}
    by_output: dict[tuple[str, ...], list[ShiftRow]] = {}
    for row in source_rows:
        by_source.setdefault(_tuple(row, fields, normalized=True), []).append(row)
    for row in output_rows:
        by_output.setdefault(_tuple(row, fields, normalized=True), []).append(row)
    changes = set()
    for normalized_key, source_group in by_source.items():
        output_group = by_output[normalized_key]
        for field in precision_fields:
            if Counter(row.fields[field] for row in source_group) != Counter(row.fields[field] for row in output_group):
                changes.add(field)
    return sorted(changes)


def _source_structure_issue(source_rows: list[ShiftRow]) -> dict | None:
    """Reject absent, ambiguous or unexamined source evidence."""
    if not source_rows:
        return {"status": "inconclusive", "reason": "No source Atom_chem_shift loop rows"}
    # Saveframe/list identity needs an independently verified mapping.
    if len({row.loop for row in source_rows}) != 1:
        return {"status": "inconclusive", "reason": "Multiple shift loops require explicit list identity mapping"}
    unsupported = sorted(set.union(*(set(row.fields) for row in source_rows)) - set(CHECK_FIELDS))
    if unsupported:
        return {
            "status": "inconclusive",
            "reason": "Uncompared source scientific/identifier columns",
            "fields": unsupported,
        }
    source_fields = set(source_rows[0].fields)
    if any(set(row.fields) != source_fields for row in source_rows):
        return {"status": "inconclusive", "reason": "Source loops use inconsistent scientific tag sets"}
    missing = sorted(MANDATORY_COMPARISON_FIELDS - source_fields)
    if missing:
        return {
            "status": "inconclusive",
            "reason": "Source lacks required comparison columns",
            "fields": missing,
        }
    return None


def _id_issue(rows: list[ShiftRow], *, source: bool) -> dict | None:
    """Check unique numeric row IDs when present; no silent identifier changes."""
    if not rows or "id" not in rows[0].fields:
        return None
    identifiers = [row.fields.get("id") for row in rows]
    if any(identifier in {None, ".", "?"} for identifier in identifiers):
        status = "inconclusive" if source else "unaccounted"
        return {"status": status, "reason": "Missing mandatory ID value", "field": "id"}
    normalized = [_normalize("id", identifier) for identifier in identifiers if identifier is not None]
    if len(normalized) != len(set(normalized)):
        status = "inconclusive" if source else "unaccounted"
        return {"status": status, "reason": "Duplicate Atom_chem_shift.ID values", "field": "id"}
    return None


def _output_structure_issue(source_rows: list[ShiftRow], output_rows: list[ShiftRow]) -> dict | None:
    """Ensure the output can be compared without hiding missing tags."""
    if not output_rows:
        return {
            "status": "unaccounted",
            "source_count": len(source_rows),
            "output_count": 0,
            "reason": "Output has no Atom_chem_shift loop rows",
        }
    if len({row.loop for row in output_rows}) != 1:
        return {"status": "inconclusive", "reason": "Multiple shift loops require explicit list identity mapping"}
    output_sets = [set(row.fields) for row in output_rows]
    missing = sorted(set(source_rows[0].fields) - set.intersection(*output_sets))
    if missing:
        return {
            "status": "unaccounted",
            "source_count": len(source_rows),
            "output_count": len(output_rows),
            "reason": "Output lacks one or more source-declared scientific columns",
            "fields": missing,
        }
    return None


def _compare_parsed(source_rows: list[ShiftRow], output_rows: list[ShiftRow]) -> dict:
    source_issue = _source_structure_issue(source_rows)
    if source_issue is not None:
        return source_issue
    identifier_issue = _id_issue(source_rows, source=True)
    if identifier_issue is not None:
        return identifier_issue
    output_issue = _output_structure_issue(source_rows, output_rows)
    if output_issue is not None:
        return output_issue
    identifier_issue = _id_issue(output_rows, source=False)
    if identifier_issue is not None:
        return identifier_issue
    fields = tuple(field for field in CHECK_FIELDS if field in source_rows[0].fields)
    return _compare_records(source_rows, output_rows, fields)


def _compare_records(source_rows: list[ShiftRow], output_rows: list[ShiftRow], fields: tuple[str, ...]) -> dict:
    """Distinguish missing, changed, duplicated and presentation-only records."""
    src = Counter(_tuple(row, fields, normalized=True) for row in source_rows)
    dst = Counter(_tuple(row, fields, normalized=True) for row in output_rows)
    omitted = src - dst
    unmatched = dst - src
    if omitted or unmatched:
        return {
            "status": "unaccounted",
            "source_count": len(source_rows),
            "output_count": len(output_rows),
            "matched_count": sum((src & dst).values()),
            "compared_fields": fields,
            "omitted": _unmatched(omitted, fields, source_rows),
            "unmatched_output": _unmatched(unmatched, fields, output_rows),
        }
    precision_changes = _precision_changes(source_rows, output_rows, fields)
    raw_a = Counter(_tuple(row, fields, normalized=False) for row in source_rows)
    raw_b = Counter(_tuple(row, fields, normalized=False) for row in output_rows)
    if precision_changes:
        status = "needs_review"
        reason = "Numeric values agree, but significant-digit precision may have changed"
    else:
        status = "preserved" if raw_a == raw_b else "normalized"
        reason = "Compared source facts are accounted for, including duplicate multiplicities"
    unchecked = set.union(*(set(row.fields) for row in output_rows)) - set(fields)
    return {
        "status": status,
        "reason": reason,
        "source_count": len(source_rows),
        "output_count": len(output_rows),
        "matched_count": len(source_rows),
        "compared_fields": fields,
        "precision_changed_fields": precision_changes,
        "output_unchecked_fields": sorted(unchecked),
    }


def compare_shifts(source: str, output: str) -> dict:
    """Compare all source rows with all output rows, including multiplicities."""
    try:
        source_rows, source_derived = _resolve_entity_ids(source, shift_rows(source))
        output_rows, output_derived = _resolve_entity_ids(output, shift_rows(output))
        result = _compare_parsed(source_rows, output_rows)
    except StarFormatError as exc:
        return {"status": "inconclusive", "reason": str(exc)}
    else:
        if source_derived or output_derived:
            result["derived_entity_ids"] = {
                "source_rows": source_derived,
                "output_rows": output_derived,
                "rule": "Entity_assembly_ID joins a unique Entity_assembly.ID -> Entity_ID mapping",
            }
        return result


def _read_verified_output(run: dict, instance: str) -> bytes:
    root = Path(run["artifacts_root"])
    artifact_rows = run["observations"][instance]["artifacts"]["files"]
    matches = [item for item in artifact_rows if item["path"].endswith("/output/C_8000001_nmr-data.str")]
    if len(matches) != 1:
        msg = f"Expected one retained NMR-STAR output for {instance}, found {len(matches)}"
        raise ValueError(msg)
    artifact = matches[0]
    destination = (root / artifact["path"]).resolve()
    if not destination.is_relative_to(root.resolve()):
        msg = "Artifact is outside the recorded attempt directory"
        raise ValueError(msg)
    payload = destination.read_bytes()
    if len(payload) != artifact["size"] or hashlib.sha256(payload).hexdigest() != artifact["sha256"]:
        msg = "Retained output size or SHA-256 differs from the evidence ledger"
        raise ValueError(msg)
    return payload


def verify_attempt(
    summary_path: Path, source_path: Path, *, instances: tuple[str, ...] = ("pdbj_local", "bmrb_local")
) -> dict:
    """Verify original bytes and output artifacts against the saved attempt."""
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    original = source_path.read_bytes()
    files = summary["submission"]["files"]
    if len(files) != 1 or files[0]["sha256"] != hashlib.sha256(original).hexdigest():
        msg = "Source bytes do not match the single-file input manifest"
        raise ValueError(msg)
    runs = [json.loads(line) for line in Path(summary["ledgers"]["runs"]).read_text(encoding="utf-8").splitlines()]
    matching = [row for row in runs if row["attempt_id"] == summary["attempt_id"]]
    if len(matching) != 1:
        msg = f"Expected one ledger record for attempt, found {len(matching)}"
        raise ValueError(msg)
    results = {}
    for instance in instances:
        try:
            payload = _read_verified_output(matching[0], instance)
            results[instance] = compare_shifts(original.decode("utf-8"), payload.decode("utf-8"))
        except (OSError, KeyError, TypeError, ValueError, UnicodeDecodeError) as exc:
            results[instance] = {"status": "inconclusive", "reason": f"{type(exc).__name__}: {exc}"}
    return {
        "attempt_id": summary["attempt_id"],
        "source_sha256": hashlib.sha256(original).hexdigest(),
        "source_size": len(original),
        "comparisons": results,
        "scope": "Source Atom_chem_shift record accounting only; not complete scientific/deposition validity",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary", type=Path, required=True, help="Final JSON summary from the explicit-file CLI")
    parser.add_argument("--source", type=Path, required=True, help="Original file; SHA-256 verified")
    parser.add_argument("--output", type=Path, help="Write independent comparison JSON")
    parser.add_argument(
        "--instances", nargs="+", choices=("pdbj_local", "bmrb_local"), default=["pdbj_local", "bmrb_local"]
    )
    args = parser.parse_args()
    report = verify_attempt(args.summary, args.source, instances=tuple(dict.fromkeys(args.instances)))
    rendered = json.dumps(report, sort_keys=True, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    if any(item["status"] not in {"preserved", "normalized"} for item in report["comparisons"].values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
