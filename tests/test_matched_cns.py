"""Real-source audit mutations must fail without repairing the observations."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from bmrb_extract_evaluation.matched_cns import geometry, prepare, preservation, restraints, shift_view, verify_sources

pytestmark = pytest.mark.medium

SOURCE = Path(__file__).resolve().parents[1] / "test_files/matched/2l9r"


@pytest.fixture
def prepared(tmp_path: Path) -> Path:
    out = tmp_path / "packet"
    prepare(SOURCE, out)
    return out


def test_original_source_geometry_and_exclusions(prepared: Path) -> None:
    report = json.loads((prepared / "source-audit.json").read_text())
    facts = report["source_geometry"]
    assert (facts["models"], facts["atoms"], facts["shifts"], facts["restraints"]) == (20, 23780, 806, 38)
    assert len(facts["measurements"]) == 760
    assert facts["raw_violations"] == 129
    assert facts["reported_small_0.1_to_0.2"] == 3
    assert facts["reported_medium_above_0.2_to_0.5"] == facts["reported_large_above_0.5"] == 0
    assert facts["max_violation"] == pytest.approx(0.11913218255495117)
    assert report["derivation"]["excluded_rdc_observations"] == 91
    assert report["full_deposition_qualified"] is False
    with pytest.raises(ValueError, match="fresh output"):
        prepare(SOURCE, prepared)


def test_source_tampering_is_rejected(tmp_path: Path) -> None:
    for source in SOURCE.iterdir():
        (tmp_path / source.name).write_bytes(source.read_bytes())
    with (tmp_path / "2l9r.mr").open("ab") as output:
        output.write(b"\n")
    with pytest.raises(ValueError, match=r"Changed 2l9r\.mr"):
        verify_sources(tmp_path)


@pytest.mark.parametrize("mutation", ["wildcard", "weight", "deleted", "duplicate"])
def test_unsupported_restraint_syntax(prepared: Path, mutation: str) -> None:
    text = (prepared / "matched-2l9r-hbonds/files/02_hbonds.tbl").read_text()
    lines = text.splitlines()
    if mutation == "wildcard":
        lines[0] = lines[0].replace("name HN", "name H*")
    elif mutation == "weight":
        lines[0] += " 2.0"
    elif mutation == "deleted":
        lines.pop()
    else:
        lines[-1] = lines[0]
    with pytest.raises(ValueError, match=r"Unsupported CNS|38-record|Duplicate direct"):
        restraints("\n".join(lines))


def test_missing_model_is_rejected(prepared: Path, tmp_path: Path) -> None:
    import gemmi

    path = tmp_path / "missing.cif"
    document = gemmi.cif.read_file(str(SOURCE / "2l9r.cif"))
    table = document.sole_block().find_mmcif_category("_atom_site.")
    model_column = list(table.tags).index("_atom_site.pdbx_PDB_model_num")
    for index in range(len(table) - 1, -1, -1):
        if table[index][model_column] == "20":
            table.remove_row(index)
    document.write_file(str(path))
    text = (prepared / "matched-2l9r-hbonds/files/02_hbonds.tbl").read_text()
    with pytest.raises(ValueError, match="20 models"):
        geometry(path, prepared / "shift-view.str", restraints(text))


@pytest.mark.parametrize("field", ["auth_atom_id", "val", "val_err", "ambiguity_code"])
def test_shift_changes_are_not_waived(prepared: Path, tmp_path: Path, field: str) -> None:
    from bmrb_extract_evaluation.matched_bundle import star_categories

    source = prepared / "shift-view.str"
    row = star_categories(source)["atom_chem_shift"][0]
    fields = tuple(row)
    output = tmp_path / "changed.str"
    changed = dict(row)
    changed[field] = "CHANGED"
    # A standalone result with every record retained, except the chosen fact.
    all_rows = star_categories(source)["atom_chem_shift"]
    text = "data_test\nloop_\n" + "\n".join(f"_Atom_chem_shift.{key}" for key in fields) + "\n"
    text += (
        "\n".join(" ".join((changed if index == 0 else r)[key] for key in fields) for index, r in enumerate(all_rows))
        + "\nstop_\n"
    )
    output.write_text(text)
    result = preservation(source, output)
    assert not result["pass"]
    assert result["changes"][0]["field"] == field


def test_retained_metadata_is_not_rewritten(tmp_path: Path) -> None:
    destination = tmp_path / "view.str"
    result = shift_view(SOURCE / "bmr17484_3.str", destination)
    assert result["retained_frames"] == 31


def test_restraint_changes_and_duplicates_are_rejected(prepared: Path, tmp_path: Path) -> None:
    from bmrb_extract_evaluation.matched_cns import constraint_preservation

    records = restraints((prepared / "matched-2l9r-hbonds/files/02_hbonds.tbl").read_text())
    fields = (
        "comp_index_id_1",
        "atom_id_1",
        "comp_index_id_2",
        "atom_id_2",
        "auth_atom_name_2",
        "target_val",
        "distance_lower_bound_val",
        "distance_upper_bound_val",
        "weight",
        "entity_assembly_id_1",
        "entity_assembly_id_2",
        "entity_id_1",
        "entity_id_2",
        "gen_dist_constraint_list_id",
        "combination_id",
        "member_id",
        "member_logic_code",
        "auth_asym_id_1",
        "auth_asym_id_2",
    )
    rows = [
        [
            r.oxygen_residue,
            "O",
            r.nitrogen_residue,
            "H" if r.nitrogen_atom == "HN" else "N",
            r.nitrogen_atom,
            str(r.target),
            str(r.lower),
            str(r.upper),
            "1.0",
            "1",
            "1",
            "1",
            "1",
            "1",
            ".",
            ".",
            ".",
            "A",
            "A",
        ]
        for r in records
    ]
    from bmrb_extract_evaluation.matched_bundle import coordinate_categories

    sequence = {r["num"]: r["mon_id"] for r in coordinate_categories(SOURCE / "2l9r.cif")["entity_poly_seq"]}
    fields += (
        "comp_id_1",
        "comp_id_2",
        "auth_seq_id_1",
        "auth_seq_id_2",
        "auth_comp_id_1",
        "auth_comp_id_2",
        "auth_atom_id_1",
        "auth_atom_id_2",
        "auth_atom_name_1",
    )
    for row in rows:
        row.extend([
            sequence[row[0]],
            sequence[row[2]],
            row[0],
            row[2],
            sequence[row[0]],
            sequence[row[2]],
            row[1],
            row[3],
            "O",
        ])
    output = tmp_path / "restraints.str"

    def write() -> None:
        output.write_text(
            "data_test\nloop_\n"
            + "\n".join(f"_Gen_dist_constraint.{f}" for f in fields)
            + "\n"
            + "\n".join(" ".join(r) for r in rows)
            + "\nstop_\n"
        )

    write()
    assert constraint_preservation(records, output, SOURCE / "2l9r.cif")["pass"]
    for index, changed in ((7, "9.0"), (8, "2.0"), (4, "H"), (14, "2"), (19, "GLY"), (21, "99")):
        old = rows[0][index]
        rows[0][index] = changed
        write()
        assert not constraint_preservation(records, output, SOURCE / "2l9r.cif")["pass"]
        rows[0][index] = old
    rows[-1] = rows[0]
    write()
    assert not constraint_preservation(records, output, SOURCE / "2l9r.cif")["pass"]


def test_coordinate_facts_are_preserved_independent_of_bytes(tmp_path: Path) -> None:
    import gemmi

    from bmrb_extract_evaluation.matched_cns import coordinate_preservation

    original = SOURCE / "2l9r.cif"
    document = gemmi.cif.read_file(str(original))
    output = tmp_path / "result.cif"
    document.write_file(str(output))
    assert coordinate_preservation(original, output)["pass"]
    document.sole_block().find_mmcif_category("_atom_site.")[0]["_atom_site.Cartn_x"] = "999.0"
    document.write_file(str(output))
    assert not coordinate_preservation(original, output)["pass"]


def test_cli_does_not_ignore_requested_output_comparison(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import sys

    from bmrb_extract_evaluation.matched_cns import main

    view = tmp_path / "shifts.str"
    shift_view(SOURCE / "bmr17484_3.str", view)
    out = tmp_path / "comparison"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "matched-cns",
            "--source",
            str(SOURCE),
            "--out",
            str(out),
            "--result-star",
            str(view),
            "--result-cif",
            str(SOURCE / "2l9r.cif"),
        ],
    )
    # A copied shifts-only source is not a preserved merged result: restraints are missing.
    assert main() == 1
    result = json.loads((out / "preservation.json").read_text())
    assert result["shifts"]["pass"]
    assert result["coordinates"]["pass"]
    assert not result["restraints"]["pass"]
    assert result["native_execution_attested"] is False


def test_cli_requires_both_artifacts(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import sys

    from bmrb_extract_evaluation.matched_cns import main

    out = tmp_path / "comparison"
    monkeypatch.setattr(
        sys,
        "argv",
        ["matched-cns", "--source", str(SOURCE), "--out", str(out), "--result-star", str(SOURCE / "bmr17484_3.str")],
    )
    with pytest.raises(ValueError, match="Both output"):
        main()
    assert not out.exists()
