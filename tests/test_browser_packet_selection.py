"""Browser packet selection must fail before any live operation."""

from pathlib import Path

import pytest

from bmrb_extract_evaluation.browser_packet_selection import select_packet_paths

pytestmark = pytest.mark.small


def _manifest(root: Path, case: str) -> Path:
    path = root / case / "packet.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("{}\n", encoding="utf-8")
    return path


def test_missing_root_is_rejected(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="does not exist"):
        select_packet_paths(tmp_path / "missing", ["A01"])


def test_existing_empty_root_is_rejected(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match=r"No case packet\.json manifests"):
        select_packet_paths(tmp_path)


def test_nonmanifest_files_are_not_selected(tmp_path: Path) -> None:
    (tmp_path / "A01").mkdir()
    (tmp_path / "A01" / "readme.txt").write_text("not a packet")
    with pytest.raises(ValueError, match=r"No case packet\.json manifests"):
        select_packet_paths(tmp_path, ["A01"])


def test_requested_absent_case_is_rejected(tmp_path: Path) -> None:
    _manifest(tmp_path, "A02")
    with pytest.raises(ValueError, match=r"Requested case\(s\) not found.*A01"):
        select_packet_paths(tmp_path, ["A01"])


def test_some_missing_cases_are_rejected_not_silently_omitted(tmp_path: Path) -> None:
    _manifest(tmp_path, "A01")
    with pytest.raises(ValueError, match="A02"):
        select_packet_paths(tmp_path, ["A01", "A02"])


def test_requested_case_only(tmp_path: Path) -> None:
    wanted = _manifest(tmp_path, "A01")
    _manifest(tmp_path, "A02")
    assert select_packet_paths(tmp_path, ["A01"]) == [wanted]


def test_all_cases_are_sorted(tmp_path: Path) -> None:
    second = _manifest(tmp_path, "A02")
    first = _manifest(tmp_path, "A01")
    assert select_packet_paths(tmp_path) == [first, second]
