"""Corruption and multiplicity controls for the archive restraint witnesses."""

from __future__ import annotations

from collections import Counter
from decimal import Decimal

import pytest

from bmrb_extract_evaluation import wwpdb_restraint_witness as witness


@pytest.mark.small
def test_cyana_direction_is_not_erased() -> None:
    source = b"6 LYS HA 7 LEU HG 3.02 # comment\n"
    lower = witness.cyana_native(source, lower=True)
    upper = witness.cyana_native(source, lower=False)
    assert witness.compare(lower, upper) == {
        "expected": 1,
        "observed": 1,
        "matched": 0,
        "missing": 1,
        "excess": 1,
        "preserved": False,
    }
    assert witness.as_upper(lower) == upper


@pytest.mark.small
def test_pair_order_and_multiplicity() -> None:
    original = b"6 LYS HA 7 LEU HG 3.02\n7 LEU HG 6 LYS HA 3.020\n"
    expected = witness.cyana_native(original, lower=False)
    observed = witness.cyana_native(original.splitlines()[0], lower=False)
    assert len(expected) == 1
    assert expected.total() == 2
    assert witness.compare(expected, observed)["missing"] == 1


def member(list_id: str, *, value: str = "3.02") -> witness.Row:
    return {
        "id": "1",
        "gen_dist_constraint_list_id": list_id,
        "auth_seq_id_1": "6",
        "auth_comp_id_1": "LYS",
        "auth_atom_name_1": "HA",
        "auth_seq_id_2": "7",
        "auth_comp_id_2": "LEU",
        "auth_atom_name_2": "HG",
        "distance_lower_bound_val": ".",
        "distance_upper_bound_val": value,
    }


@pytest.mark.small
def test_logical_ids_are_scoped_to_lists() -> None:
    rows = (member("1"), member("1"), member("2"))
    result = witness.cyana_star(rows, "auth_atom_name")
    assert result.total() == 2
    assert len(result) == 1


@pytest.mark.small
def test_disagreeing_expanded_members_rejected() -> None:
    rows = (member("1"), member("1", value="4.00"))
    with pytest.raises(ValueError, match="Members disagree"):
        witness.cyana_star(rows, "auth_atom_name")


@pytest.mark.small
def test_exact_bound_value_and_missingness() -> None:
    atoms = witness.unordered(("6", "LYS", "HA"), ("7", "LEU", "HG"))
    expected = Counter({witness.Bound(atoms, None, Decimal("3.02")): 1})
    assert witness.compare(expected, witness.cyana_star((member("1"),), "auth_atom_name"))["preserved"]
    changed = witness.cyana_star((member("1", value="?"),), "auth_atom_name")
    assert not witness.compare(expected, changed)["preserved"]


@pytest.mark.small
def test_nonfinite_bound_rejected() -> None:
    with pytest.raises(ValueError, match="Nonfinite distance"):
        witness.number("NaN")


@pytest.mark.medium
def test_hash_binding_rejects_altered_bytes(tmp_path) -> None:
    path = tmp_path / "evidence"
    path.write_bytes(b"original")
    sha = witness.digest(b"original")
    assert witness.checked_bytes(path, sha) == b"original"
    path.write_bytes(b"modified")
    with pytest.raises(ValueError, match="Changed evidence"):
        witness.checked_bytes(path, sha)


@pytest.mark.small
def test_cns_alias_and_unordered_endpoint_mapping() -> None:
    row = {
        "auth_atom_id_1": "HN",
        "atom_id_1": "H",
        "comp_index_id_1": "16",
        "auth_seq_id_1": "16",
        "auth_asym_id_1": ".",
        "pdb_strand_id_1": "A",
        "entity_assembly_id_1": "1",
        "entity_id_1": "1",
    }
    assert witness.cns_endpoint(row, 1, "auth_atom_id") == ("16", "A", "HN")
    row["atom_id_1"] = "HA"
    with pytest.raises(ValueError, match="Unresolved CNS atom/assembly"):
        witness.cns_endpoint(row, 1, "auth_atom_id")
