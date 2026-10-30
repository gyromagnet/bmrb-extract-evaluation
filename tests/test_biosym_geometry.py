"""Independent BIOSYM measurements preserve uncertainty and circular bounds."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

import gemmi
import pytest

from bmrb_extract_evaluation.biosym_geometry import (
    Record,
    angular_violation,
    audit,
    geometry_record,
    main,
    nomenclature_aliases,
    parse_records,
)

if TYPE_CHECKING:
    from pathlib import Path

pytestmark = pytest.mark.medium


@pytest.mark.parametrize(
    ("angle", "lower", "upper", "expected"),
    [(180, 170, -170, 0), (-179, 178, 180, 1), (0, 170, -170, 170), (42, -180, 180, 0), (0, 0, 0, 0)],
)
def test_circular_bounds(angle: float, lower: float, upper: float, expected: float):
    assert angular_violation(angle, lower, upper) == expected


@pytest.mark.parametrize("value", [float("nan"), float("inf")])
def test_nonfinite_angles_fail(value: float):
    with pytest.raises(ValueError, match="Nonfinite"):
        angular_violation(value, 0, 1)


@pytest.mark.parametrize("width", [2, 3, 5, 6, 7])
def test_distance_layout_preserves_all_parameters(tmp_path: Path, width: int):
    path = tmp_path / "restraints.mr"
    parameters = tuple(str(n) for n in range(width))
    path.write_text("!BIOSYM restraint 1\n#noe_distance\n1:MET_1:H 1:MET_1:HA " + " ".join(parameters) + "\n")
    (row,) = parse_records(path)
    assert row.line == 3
    assert row.parameters == parameters
    assert len(row.selectors) == 2


@pytest.mark.parametrize(
    "text",
    [
        "wrong header",
        "!BIOSYM restraint 10\n",
        "",
        "!BIOSYM restraint 1\n#unknown\n1\n",
        "!BIOSYM restraint 1\n#distance\nbad 1:MET_1:HA 1 2\n",
        "!BIOSYM restraint 1\n#distance\n1:MET_1:H 1:MET_1:HA 1 2 3 4\n",
        "!BIOSYM restraint 1\n#distance\n1:MET_1:H 1:MET_1:HA NaN 2\n",
        "!BIOSYM restraint 1\n#chiral\n1:MET_1:CA X\n",
    ],
)
def test_unsupported_records_fail_closed(text: str, tmp_path: Path):
    path = tmp_path / "invalid.mr"
    path.write_text(text)
    with pytest.raises(ValueError, match=r"Expected|Unsupported|Invalid|Nonfinite"):
        parse_records(path)


def test_prochiral_aliases_follow_residue_specific_reference(tmp_path: Path):
    path = tmp_path / "names.tbl"
    path.write_text("# reference\nK\tLYS\tHB2\tpro-R\nD\tASP\tHB3\tpro-R\n")
    assert nomenclature_aliases(path) == {("LYS", "HBR"): "HB2", ("ASP", "HBR"): "HB3"}
    path.write_text("broken\n")
    with pytest.raises(ValueError, match="Malformed"):
        nomenclature_aliases(path)
    path.write_text("K\tLYS\tHB2\tpro-R\nK\tLYS\tHB3\tpro-R\n")
    with pytest.raises(ValueError, match="Ambiguous"):
        nomenclature_aliases(path)


def test_distances_keep_exact_bounds_and_unresolved_groups():
    row = Record("noe_distance", 7, (), ("1", "2", "1.5"))
    a, b = gemmi.Position(0, 0, 0), gemmi.Position(3, 0, 0)
    result = geometry_record(row, (a, b))
    assert result["violation"] == 1
    assert result["upper"] == 2
    assert result["parameters"] == ("1", "2", "1.5")
    assert geometry_record(row, (a, None))["status"] == "unverified"
    assert geometry_record(Record("chiral", 8, (), ("S",)), (a,))["status"] == "unverified"
    with pytest.raises(ValueError, match="Reversed"):
        geometry_record(Record("distance", 9, (), ("2", "1")), (a, b))


@pytest.mark.parametrize(
    "parameters", [("0", "180"), ("0", "180", "10", "20", "30"), ("1", "2", "3", "4", "5", "0", "180")]
)
def test_torsion_layout_and_degenerate_geometry(parameters: tuple[str, ...]):
    points = (gemmi.Position(1, 0, 0), gemmi.Position(0, 0, 0), gemmi.Position(0, 1, 0), gemmi.Position(0, 1, 1))
    row = Record("nmr_dihedral", 1, (), parameters)
    result = geometry_record(row, points)
    assert abs(result["measured"]) == 90
    assert result["lower"] == 0
    assert result["upper"] == 180
    with pytest.raises(ValueError, match="Degenerate"):
        geometry_record(row, (gemmi.Position(0, 0, 0),) * 4)


@pytest.fixture
def sources(tmp_path: Path) -> dict[str, Path]:
    shifts = """data_example
save_assembly
loop_
_Entity_assembly.ID
_Entity_assembly.Entity_ID
_Entity_assembly.Asym_ID
1 1 A
stop_
save_
save_entity
loop_
_Entity_comp_index.Entity_ID
_Entity_comp_index.ID
_Entity_comp_index.Comp_ID
1 1 MET
stop_
save_
"""
    cif = """data_example
_struct_asym.id A
_struct_asym.entity_id 1
loop_
_entity_poly_seq.entity_id
_entity_poly_seq.num
_entity_poly_seq.mon_id
1 1 MET
loop_
_atom_site.label_asym_id
_atom_site.label_seq_id
_atom_site.label_comp_id
_atom_site.label_atom_id
_atom_site.pdbx_PDB_model_num
_atom_site.Cartn_x
_atom_site.Cartn_y
_atom_site.Cartn_z
A 1 MET H 1 0 0 0
A 1 MET HA 1 3 0 0
"""
    restraints = """!BIOSYM restraint 1
#distance
1:MET_1:HN 1:MET_1:HA 2 4
#noe_distance
1:MET_1:H 1:MET_1:HB* 2 4
#mixing_times
0.1
#chiral
1:MET_1:CA S
"""
    result = {}
    for name, text in (
        ("shifts", shifts),
        ("coordinates", cif),
        ("restraints", restraints),
        ("nomenclature", "# none\n"),
    ):
        path = tmp_path / name
        path.write_text(text)
        result[name] = path
    return result


def test_audit_and_cli_keep_unknowns_unqualified(
    sources: dict[str, Path], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    result = audit(**sources)
    assert result["observation_counts"] == {"within_bounds": 1, "unverified": 3}
    assert not result["qualified"]
    assert len(result["sources"]) == 4
    report = tmp_path / "out" / "report.json"
    argv = ["biosym-geometry"]
    for name, path in {**sources, "report": report}.items():
        argv.extend(["--" + name, str(path)])
    monkeypatch.setattr("sys.argv", argv)
    assert main() == 1
    assert json.loads(report.read_text())["qualified"] is False


@pytest.mark.parametrize("mutation", ["model", "duplicate", "sequence", "unknown_model", "nonfinite"])
def test_geometry_rejects_ambiguous_context(sources: dict[str, Path], mutation: str):
    path = sources["coordinates"]
    if mutation == "model":
        text = path.read_text().replace("HA 1 3", "HA 2 3")
    elif mutation == "unknown_model":
        text = path.read_text().replace("MET H 1", "MET H .").replace("MET HA 1", "MET HA .")
    elif mutation == "nonfinite":
        text = path.read_text().replace("1 0 0 0", "1 NaN 0 0")
    elif mutation == "duplicate":
        text = path.read_text() + "A 1 MET H 1 0 0 0\n"
    else:
        text = path.read_text().replace("1 1 MET", "1 1 ALA")
    path.write_text(text)
    with pytest.raises(ValueError, match=r"one explicit model|ambiguous|correspondence failed|Nonfinite coordinate"):
        audit(**sources)
