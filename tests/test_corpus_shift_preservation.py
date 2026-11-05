"""Independent chemical-shift record accounting and anti-false-pass tests."""

from __future__ import annotations

import hashlib
import json
from typing import TYPE_CHECKING

import pytest

from bmrb_extract_evaluation.corpus_shift_preservation import compare_shifts, shift_rows, verify_attempt

if TYPE_CHECKING:
    from pathlib import Path

FIELDS = ("Comp_index_ID", "Comp_ID", "Atom_ID", "Val", "Val_err", "Ambiguity_code")
DATA = (
    ("1", "ALA", "HA", "4.210", "0.020", "1"),
    ("1", "ALA", "HB", "1.390", ".", "2"),
    ("2", "GLY", "HA2", "3.850", "0.020", "1"),
    ("2", "GLY", "HA3", "3.920", "0.020", "1"),
)


def _star(data=DATA, fields=FIELDS):
    tags = "\n".join(f"_Atom_chem_shift.{name}" for name in fields)
    rows = "\n".join(" ".join(row[FIELDS.index(name)] for name in fields) for row in data)
    return f"data_test\nsave_shifts\nloop_\n{tags}\n{rows}\nstop_\nsave_\n"


@pytest.mark.small
def test_four_source_rows_preserved_without_converting() -> None:
    report = compare_shifts(_star(), _star())
    assert report["status"] == "preserved"
    assert report["matched_count"] == 4


@pytest.mark.small
def test_permuted_rows_columns_and_other_loop_do_not_change_result() -> None:
    reordered = _star(DATA[::-1], FIELDS[::-1])
    text = "data_pre\nsave_meta\nloop_\n_Some_item.Text\n'loop_'\nstop_\nsave_\n" + reordered
    assert compare_shifts(_star(), text)["status"] == "preserved"


@pytest.mark.small
def test_missing_row_is_unaccounted_even_if_other_rows_valid() -> None:
    report = compare_shifts(_star(), _star(DATA[:-1]))
    assert report["status"] == "unaccounted"
    assert report["matched_count"] == 3
    assert report["omitted"][0]["fields"]["atom_id"] == "HA3"


@pytest.mark.small
def test_extra_duplicate_row_is_unaccounted() -> None:
    report = compare_shifts(_star(), _star((*DATA, DATA[0])))
    assert report["status"] == "unaccounted"
    assert report["unmatched_output"][0]["count"] == 1


@pytest.mark.small
def test_deleted_one_of_two_identical_observations_is_detected() -> None:
    source = _star((*DATA, DATA[0]))
    report = compare_shifts(source, _star())
    assert report["status"] == "unaccounted"
    assert report["source_count"] == 5


@pytest.mark.small
def test_lexically_normalized_precision_requires_review() -> None:
    output = _star().replace("4.210", "4.21")
    report = compare_shifts(_star(), output)
    assert report["status"] == "needs_review"
    assert "val" in report["precision_changed_fields"]


@pytest.mark.small
def test_swapped_decimal_precision_between_two_identical_numbers_requires_review() -> None:
    data = (("1", "ALA", "HA", "4.20", ".", "1"), ("1", "ALA", "HB", "4.200", ".", "1"))
    swapped = (("1", "ALA", "HA", "4.200", ".", "1"), ("1", "ALA", "HB", "4.20", ".", "1"))
    report = compare_shifts(_star(data), _star(swapped))
    assert report["status"] == "needs_review"
    assert "val" in report["precision_changed_fields"]


@pytest.mark.small
def test_missing_distinct_from_unknown_and_zero() -> None:
    for replacement in ("?", "0"):
        output = _star().replace("1.390 . 2", f"1.390 {replacement} 2")
        assert compare_shifts(_star(), output)["status"] == "unaccounted"


@pytest.mark.small
def test_missing_source_field_is_not_silently_ignored() -> None:
    report = compare_shifts(_star(), _star(fields=FIELDS[:-1]))
    assert report["status"] == "unaccounted"
    assert "ambiguity_code" in report["fields"]


@pytest.mark.small
def test_incomplete_loop_row_is_inconclusive_not_preserved() -> None:
    report = compare_shifts(_star(), _star().replace("2 GLY HA3 3.920 0.020 1", "2 GLY HA3 3.920 0.020"))
    assert report["status"] == "inconclusive"
    assert "incomplete" in report["reason"]


@pytest.mark.small
def test_quoted_and_semicolon_text_do_not_create_fake_shift_rows() -> None:
    text = "data_meta\n_Text.value\n;\nloop_\n_Atom_chem_shift.Val\n9\n;\n" + _star()
    assert len(shift_rows(text)) == 4
    assert compare_shifts(_star(), text)["status"] == "preserved"


@pytest.mark.small
def test_source_missing_mandatory_columns_is_inconclusive() -> None:
    source = _star(fields=("Comp_index_ID", "Comp_ID", "Val"))
    assert compare_shifts(source, _star())["status"] == "inconclusive"


@pytest.mark.small
def test_number_change_is_unaccounted_even_with_same_row_count() -> None:
    assert compare_shifts(_star(), _star().replace("3.850", "3.851"))["status"] == "unaccounted"


@pytest.mark.small
def test_output_additional_tags_reported_not_compared() -> None:
    lines = _star().splitlines()
    lines.insert(3 + len(FIELDS), "_Atom_chem_shift.Entity_ID")
    for i, line in enumerate(lines):
        if line.startswith(("1 ALA", "2 GLY")):
            lines[i] += " 1"
    result = compare_shifts(_star(), "\n".join(lines) + "\n")
    assert result["status"] == "preserved"
    assert "entity_id" in result["output_unchecked_fields"]


@pytest.mark.medium
def test_attempt_reader_verifies_both_output_hashes_and_detects_corruption(tmp_path: Path) -> None:
    source_file = tmp_path / "source.str"
    source_file.write_text(_star())
    attempt = tmp_path / "attempt"
    rows = {}
    for name in ("pdbj_local", "bmrb_local"):
        relative = f"local-profiles/{name}/output/C_8000001_nmr-data.str"
        output = attempt / relative
        output.parent.mkdir(parents=True)
        output.write_text(_star())
        payload = output.read_bytes()
        rows[name] = {
            "artifacts": {
                "files": [{"path": relative, "size": len(payload), "sha256": hashlib.sha256(payload).hexdigest()}]
            }
        }
    runs = tmp_path / "runs.jsonl"
    runs.write_text(
        json.dumps({"attempt_id": "test-attempt", "artifacts_root": str(attempt), "observations": rows}) + "\n"
    )
    summary = tmp_path / "summary.json"
    summary.write_text(
        json.dumps({
            "attempt_id": "test-attempt",
            "submission": {"files": [{"sha256": hashlib.sha256(source_file.read_bytes()).hexdigest()}]},
            "ledgers": {"runs": str(runs)},
        })
    )
    report = verify_attempt(summary, source_file)
    selected = verify_attempt(summary, source_file, instances=("bmrb_local",))
    assert set(selected["comparisons"]) == {"bmrb_local"}
    assert {item["status"] for item in report["comparisons"].values()} == {"preserved"}
    (attempt / "local-profiles/pdbj_local/output/C_8000001_nmr-data.str").write_text("tampered")
    after = verify_attempt(summary, source_file)
    assert after["comparisons"]["pdbj_local"]["status"] == "inconclusive"
    assert after["comparisons"]["bmrb_local"]["status"] == "preserved"


@pytest.mark.small
def test_unknown_source_column_makes_result_inconclusive() -> None:
    rows = _star().splitlines()
    rows.insert(3 + len(FIELDS), "_Atom_chem_shift.Details")
    for index, line in enumerate(rows):
        if line.startswith(("1 ALA", "2 GLY")):
            rows[index] += " experimental"
    source = "\n".join(rows) + "\n"
    assert compare_shifts(source, source)["status"] == "inconclusive"


@pytest.mark.small
def test_two_shift_lists_without_identity_mapping_are_inconclusive() -> None:
    first = _star(DATA[:2])
    second = _star(DATA[2:])
    assert compare_shifts(first + second, first + second)["status"] == "inconclusive"


def _star_with_ids(ids: tuple[str, ...] = ("1", "2", "3", "4")) -> str:
    """Add official Atom_chem_shift.ID row identifiers to synthetic shifts."""
    tags = "\n".join(f"_Atom_chem_shift.{name}" for name in ("ID", *FIELDS))
    rows = "\n".join(f"{identifier} {' '.join(row)}" for identifier, row in zip(ids, DATA, strict=True))
    return f"data_test\nsave_shifts\nloop_\n{tags}\n{rows}\nstop_\nsave_\n"


@pytest.mark.small
def test_bmrb_row_id_field_preserves_all_four_source_observations() -> None:
    report = compare_shifts(_star_with_ids(), _star_with_ids())
    assert report["status"] == "preserved"
    assert "id" in report["compared_fields"]
    assert report["source_count"] == report["matched_count"] == 4


@pytest.mark.small
def test_bmrb_row_id_mismatch_is_reported_not_ignored() -> None:
    report = compare_shifts(_star_with_ids(), _star_with_ids(("1", "2", "3", "99")))
    assert report["status"] == "unaccounted"
    assert report["matched_count"] == 3
    assert report["omitted"][0]["fields"]["id"] == "4"
    assert report["unmatched_output"][0]["fields"]["id"] == "99"


@pytest.mark.small
def test_bmrb_row_id_column_missing_in_output_is_reported() -> None:
    report = compare_shifts(_star_with_ids(), _star())
    assert report["status"] == "unaccounted"
    assert "id" in report["fields"]


@pytest.mark.small
def test_bmrb_source_duplicate_row_id_is_inconclusive() -> None:
    report = compare_shifts(_star_with_ids(("1", "1", "3", "4")), _star_with_ids())
    assert report["status"] == "inconclusive"
    assert "Duplicate" in report["reason"]


@pytest.mark.small
def test_bmrb_output_duplicate_row_id_is_unaccounted() -> None:
    report = compare_shifts(_star_with_ids(), _star_with_ids(("1", "1", "3", "4")))
    assert report["status"] == "unaccounted"
    assert "Duplicate" in report["reason"]


@pytest.mark.small
def test_bmrb_id_integer_normalization_is_explicit() -> None:
    report = compare_shifts(_star_with_ids(("01", "02", "03", "04")), _star_with_ids())
    assert report["status"] == "normalized"
    assert not report["precision_changed_fields"]


@pytest.mark.small
def test_bmrb_missing_id_value_is_not_preserved() -> None:
    source = compare_shifts(_star_with_ids(("1", ".", "3", "4")), _star_with_ids())
    output = compare_shifts(_star_with_ids(), _star_with_ids(("1", ".", "3", "4")))
    assert source["status"] == "inconclusive"
    assert output["status"] == "unaccounted"


@pytest.mark.small
@pytest.mark.parametrize("bad_id", ["1.0", "1e0", "+1", "not_an_id"])
def test_noninteger_chemical_shift_id_never_passes(bad_id: str) -> None:
    result = compare_shifts(_star_with_ids((bad_id, "2", "3", "4")), _star_with_ids())
    assert result["status"] == "inconclusive"
    assert "Non-integer" in result["reason"]


@pytest.mark.small
def test_chemical_shift_id_missing_value_is_reported_in_output() -> None:
    result = compare_shifts(_star_with_ids(), _star_with_ids(("1", "2", "?", "4")))
    assert result["status"] == "unaccounted"
    assert result["field"] == "id"


@pytest.mark.small
def test_chemical_shift_id_is_preserved_under_row_reordering() -> None:
    original = _star_with_ids()
    lines = original.splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("1 1 ALA"))
    lines[start : start + 4] = list(reversed(lines[start : start + 4]))
    result = compare_shifts(original, "\n".join(lines) + "\n")
    assert result["status"] == "preserved"
    assert result["matched_count"] == 4


@pytest.mark.small
@pytest.mark.parametrize(("entity", "expected"), [(".", "preserved"), ("?", "unaccounted"), ("2", "unaccounted")])
def test_entity_id_recovery_requires_unique_assembly_link(entity: str, expected: str) -> None:
    source = _star().replace(
        "_Atom_chem_shift.Comp_index_ID",
        "_Atom_chem_shift.Entity_ID\n_Atom_chem_shift.Entity_assembly_ID\n_Atom_chem_shift.Comp_index_ID",
    )
    for row in DATA:
        original = " ".join(row)
        source = source.replace(original, "1 1 " + original)
    assembly = "save_assembly\nloop_\n_Entity_assembly.ID\n_Entity_assembly.Entity_ID\n1 1\nstop_\nsave_\n"
    output = source.replace("1 1 ", entity + " 1 ") + assembly
    report = compare_shifts(source + assembly, output)
    assert report["status"] == expected
    if entity == ".":
        assert report["derived_entity_ids"]["output_rows"] == 4


@pytest.mark.small
@pytest.mark.parametrize("extra", ["1 2\n", ""])
def test_entity_id_recovery_rejects_ambiguous_or_multiple_entries(extra: str) -> None:
    source = _star().replace(
        "_Atom_chem_shift.Comp_index_ID",
        "_Atom_chem_shift.Entity_ID\n_Atom_chem_shift.Entity_assembly_ID\n_Atom_chem_shift.Comp_index_ID",
    )
    for row in DATA:
        original = " ".join(row)
        source = source.replace(original, "1 1 " + original)
    assembly = "save_assembly\nloop_\n_Entity_assembly.ID\n_Entity_assembly.Entity_ID\n1 1\n" + extra + "stop_\nsave_\n"
    output = source.replace("1 1 ", ". 1 ") + assembly
    if not extra:
        output += "data_other\n"
    assert compare_shifts(source + assembly, output)["status"] == "unaccounted"


@pytest.mark.small
@pytest.mark.parametrize("tail", [" 7 .\n", "\t7 .\n", " # comment\n7 .\n"])
def test_semicolon_text_may_be_followed_by_loop_values_on_the_same_line(tail: str) -> None:
    from bmrb_extract_evaluation.corpus_shift_preservation import _Lexer

    source = "data_x\nloop_\n_x.text\n_x.id\n_x.missing\n;\nmultiline\n;" + tail
    tokens = _Lexer(source).tokenize()
    assert [token.value for token in tokens[-3:]] == ["\nmultiline", "7", "."]
    assert tokens[-3].line == 6
    assert not tokens[-3].bare


@pytest.mark.small
def test_semicolon_close_still_requires_whitespace() -> None:
    from bmrb_extract_evaluation.corpus_shift_preservation import StarFormatError, _Lexer

    with pytest.raises(StarFormatError, match="close syntax"):
        _Lexer("data_x\n_x.text\n;\ntext\n;unseparated\n").tokenize()


@pytest.mark.small
def test_shift_only_entity_id_loss_is_not_hidden_by_matching_values() -> None:
    """Hosted positive control: six rows survive but their Entity_ID is erased."""
    tags = "\n".join(f"_Atom_chem_shift.{tag}" for tag in ("Entity_ID", "Comp_index_ID", "Comp_ID", "Atom_ID", "Val"))
    rows = (
        "1 1 ALA HA 4.210",
        "1 1 ALA HB1 1.390",
        "1 1 ALA HB2 1.390",
        "1 1 ALA HB3 1.390",
        "1 2 GLY HA2 3.850",
        "1 2 GLY HA3 3.920",
    )
    source = "data_test\nsave_shifts\nloop_\n" + tags + "\n" + "\n".join(rows) + "\nstop_\nsave_\n"
    output = source.replace("\n1 ", "\n. ")
    report = compare_shifts(source, output)
    assert report["source_count"] == report["output_count"] == 6
    assert report["status"] == "unaccounted"
    assert report["matched_count"] == 0
    assert all(row["fields"]["entity_id"] == "1" for row in report["omitted"])
    assert all(row["fields"]["entity_id"] == "." for row in report["unmatched_output"])
