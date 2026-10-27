"""Check that the external evaluation corpus has explicit conversion routes."""

import csv
from pathlib import Path

import pytest

from bmrb_extract_evaluation import corpus_conversion

fixture_path = corpus_conversion.fixture_path
CORPUS = corpus_conversion.CORPUS
MANIFEST_GROUPS = corpus_conversion.MANIFEST_GROUPS
cases = corpus_conversion.cases


@pytest.mark.medium
def test_corpus_matrix_covers_external_manifests_with_web_upload_codes():
    matrix = cases()
    paths = [case.path for case in matrix]
    expected_count = 0
    for _, manifest in MANIFEST_GROUPS:
        with (CORPUS / manifest).open(encoding="utf-8", newline="") as stream:
            expected_count += sum(1 for _ in csv.DictReader(stream, delimiter="\t"))
    assert len(paths) == len(set(paths)) == expected_count
    assert all(fixture_path(path).is_file() for path in paths)

    by_path = {case.path: case for case in matrix}
    assert by_path["peaks/topspin/tspp.xml"].file_type == "nm-pea-any"
    assert by_path["peaks/topspin/tspp.xml"].reader_code == "nm-pea-top"
    assert by_path["peaks/sparky/ornament.save"].reader_code == "nm-pea-sps"
    assert by_path["restraints/aria_xml/distance_restraints.xml"].file_type == "nm-res-ari"
    assert by_path["restraints/bare/header.tsv"].file_type == "nm-res-oth"
    assert by_path["real/chemical_shifts/nmr_star/6R28_cs.str"].pathway == "bmrbdep"
    assert by_path["real/restraints/cyana/hbond.upl"].provenance


@pytest.mark.medium
def test_external_manifests_select_each_fixture_group(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Read all three external inventories without scanning neighboring files."""
    root = tmp_path / "test_files"
    scraped = root / "scraped"
    positive = root / "synthetic/positive"
    negative = root / "synthetic/negative"
    for directory in (scraped, positive, negative):
        directory.mkdir(parents=True)
    (scraped / "manifest.tsv").write_text(
        "path\tformat\tsource_class\tstatus\n"
        "restraints/cyana/hbond.upl\tCYANA\tapparent-ASDP-generated-output\torigin-unverified\n",
        encoding="utf-8",
    )
    (positive / "manifest.tsv").write_text(
        "path\tcategory\tformat\tprovenance\n"
        "coordinates/mmcif/test.cif\tcoordinates\tPDBx/mmCIF\tderived-spec\n"
        "topology/gromacs/urea.top\tTopology\tGROMACS\tderived-spec\n",
        encoding="utf-8",
    )
    (negative / "manifest.tsv").write_text(
        "path\tformat\tprovenance\nunified/nef/truncated_nef.nef\tNEF\tderived-spec\n",
        encoding="utf-8",
    )
    for relative in (
        "scraped/restraints/cyana/hbond.upl",
        "synthetic/positive/coordinates/mmcif/test.cif",
        "synthetic/positive/topology/gromacs/urea.top",
        "synthetic/negative/unified/nef/truncated_nef.nef",
    ):
        source = root / relative
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_text("fixture", encoding="utf-8")
    # This unmanifested file must not become part of the test corpus.
    (positive / "other.txt").write_text("not inventoried", encoding="utf-8")
    monkeypatch.setattr(corpus_conversion, "CORPUS", root)
    found = {case.path: case for case in corpus_conversion.cases()}
    assert set(found) == {
        "real/restraints/cyana/hbond.upl",
        "coordinates/mmcif/test.cif",
        "topology/gromacs/urea.top",
        "negative/truncated_nef.nef",
    }
    assert found["real/restraints/cyana/hbond.upl"].provenance == "apparent-ASDP-generated-output"
    assert found["topology/gromacs/urea.top"].category == "topology"
    assert found["topology/gromacs/urea.top"].file_type == "nm-aux-gro"
    assert corpus_conversion.fixture_path("negative/truncated_nef.nef") == (negative / "unified/nef/truncated_nef.nef")
