"""Collect provenance-linked NMR candidate packets; does not submit anything."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import TypedDict


class SourceSpec(TypedDict):
    name: str
    url: str | None
    source: str | None
    purpose: str | None
    upload_code: str | None
    required: bool


class CollectedSource(SourceSpec, total=False):
    status: str
    sha256: str
    size: int
    error: str


class PacketSpec(TypedDict):
    target: str | None
    assessment: str
    files: list[SourceSpec]


MAX_DOWNLOAD_BYTES = 80_000_000

B = "https://raw.githubusercontent.com/wwPDB/backbone-extension/5fa917028d5c2a8e4ac563e1826961fcaf8f1a13/examples"
T = "https://raw.githubusercontent.com/tevang/4D-CHAINS/af3e9a72a0b7385a256890d5c32fd36a5cd04ebd/tutorials"
R = "https://raw.githubusercontent.com/RosettaCommons/rosetta/369e400415dd5c585f80dcf7b647147ee520e8ba/tests/integration/tests/noe_assignment"
D = "https://raw.githubusercontent.com/dspoel/nmr2gmxpy/a4539eb991b68bbabc5ad99066635ceee4152c60/refdata/Amber/1C05"


def spec(
    name: str,
    url: str | None = None,
    source: str | None = None,
    purpose: str | None = None,
    code: str | None = None,
    *,
    required: bool = True,
) -> SourceSpec:
    return {"name": name, "url": url, "source": source, "purpose": purpose, "upload_code": code, "required": required}


def archive_packet(pdb: str, bmrb: str | None = None, source: str | None = None) -> PacketSpec:
    files = [spec(f"{pdb}.cif", f"https://files.rcsb.org/download/{pdb}.cif", purpose="coordinates", code="co-cif")]
    if bmrb:
        files.append(
            spec(
                f"bmr{bmrb}_3.str",
                f"https://bmrb.io/rest/bmrb/{bmrb}/nmr-star3",
                purpose="nmr_star",
                code="nm-uni-str",
                required=False,
            )
        )
    if source:
        files += [spec(Path(source).name, source=source, required=False)]
    return {
        "target": "onedep" if bmrb else None,
        "assessment": "candidate: correspondence and upload typing unverified",
        "files": files,
    }


packets: dict[str, PacketSpec] = {}
for pdb in ("6R28", "8ONU"):
    for version in ("original", "updated"):
        suffix = "" if version == "original" else "_updated"
        files = [
            spec(f"{pdb}{suffix}.cif", f"{B}/{pdb}/{pdb}{suffix}.cif", purpose="coordinates", code="co-cif"),
            spec(f"{pdb}_cs{suffix}.str", f"{B}/{pdb}/{pdb}_cs{suffix}.str", purpose="chemical_shifts", code="nm-shi"),
            spec(f"{pdb}{suffix}.mr", f"{B}/{pdb}/{pdb}{suffix}.mr"),
        ]
        if pdb == "6R28":
            files.append(
                spec(
                    f"{pdb}_nmr-data{suffix}.str",
                    f"{B}/{pdb}/{pdb}_nmr-data{suffix}.str",
                    purpose="nmr_star",
                    code="nm-uni-str",
                )
            )
        packets[f"{pdb}-{version}"] = {
            "target": "onedep",
            "assessment": "source-complete: upload type of .mr and scientific correspondence require validation",
            "files": files,
        }

for pdb, bmrb, src in [
    ("1C05", "4577", None),
    ("2HOU", None, None),
    ("2MTX", "25190", None),
    ("6YEG", "27468", None),
    ("2K2E", None, None),
    ("1BPI", "4968", "scraped/unified/nmr_star/BMRB4968.str"),
    ("1VII", None, "scraped/coordinates/mmcif/1VII.cif"),
    ("6VLJ", None, "scraped/restraints/rosetta/6VLJ.cst"),
    ("1PQX", None, "scraped/restraints/aria/1pqx_ARIA_distances.tbl"),
    ("2LOY", None, "scraped/restraints/aria/2loy_ARIA_rdcs.tbl"),
    ("2JUW", None, "scraped/restraints/xplor_nih/2juw_interchain_wildcards.tbl"),
    ("2PNG", None, "scraped/restraints/xplor_nih/2png_ambiguous_or.tbl"),
    ("2KW5", None, "scraped/restraints/xplor_nih/2kw5_tensor_pseudoatoms.tbl"),
]:
    packets[pdb] = archive_packet(pdb, bmrb, src)

packets["1C05"]["files"] += [
    spec("1C05_dihedral.itp", source="scraped/restraints/gromacs/1C05_dihedral.itp"),
    spec("1C05_orientation.itp", source="scraped/restraints/gromacs/1C05_orientation.itp"),
]
packets["2HOU"]["files"] += [
    spec("2hou_dih.txt", source="scraped/restraints/amber/2hou_dih.txt"),
    spec("2hou_dis.txt", source="scraped/restraints/amber/2hou_dis.txt"),
]
packets["2MTX"]["files"] += [
    spec(
        "2MTX_biosym.mr",
        source="scraped/restraints/biosym/2MTX_biosym.mr",
        purpose="restraints",
        code="nm-res-bio",
        required=False,
    ),
]

packets["6YEG"]["files"] += [
    spec(
        "6YEG_hbonds.txt",
        source="scraped/restraints/isd/6YEG_hbonds.txt",
        purpose="restraints",
        code="nm-res-isd",
        required=False,
    ),
    spec("6YEG_hbonds_inter.txt", source="scraped/restraints/isd/6YEG_hbonds_inter.txt"),
]
packets["2K2E"]["files"] += [spec("2k2e_ARIA_dihedrals.tbl", source="scraped/restraints/aria/2k2e_ARIA_dihedrals.tbl")]
packets["1BPI"]["files"][2]["name"] = "BMRB4968_original.str"
# Keep the archive model and byte-exact evaluation fixture distinct.
packets["1VII"]["files"][-1]["name"] = "1VII_evaluation.cif"

for name in ("TUDOR", "nEIt"):
    root = f"{T}/{name}"
    packets[name] = {
        "target": None,
        "assessment": "assignment-workflow packet; not a verified BMRB Extract onedep packet",
        "files": [
            spec(f"{name}.fasta", f"{root}/{name}.fasta"),
            spec(f"{name}_protocol.txt", f"{root}/{name}_protocol.txt"),
            *[
                spec(f"{name}_{label}", f"{root}/{name}_{label}", required=False)
                for label in (
                    "HSQC.list.curated",
                    "TOCSY.list",
                    "HCNH.list",
                    "TOCSY.list.curated",
                    "HCNH.list.curated",
                )
            ],
            spec("4DTOCSY_assignedall.xeasy", f"{root}/correct_output_files/4DTOCSY_assignedall.xeasy", required=False),
            spec(
                "4DNOESY_assignedall.proofread.xeasy",
                f"{root}/correct_output_files/4DNOESY_assignedall.proofread.xeasy",
                required=False,
            ),
        ],
    }

packets["rosetta-NOE"] = {
    "target": None,
    "assessment": "related peak and assignment inputs; no matching coordinates verified",
    "files": [
        spec("aro.peaks", source="scraped/peaks/xeasy/rosetta_aro.peaks"),
        spec("cn5.peaks", source="scraped/peaks/xeasy/rosetta_cn5_4d.peaks"),
        spec("pgr122.prot", source="scraped/topology/xeasy/rosetta_pgr122.prot"),
    ],
}

packets["GB1"] = {
    "target": None,
    "assessment": "related peak lists only; no verified matching shifts/coordinates",
    "files": [
        spec("gb1_hsqc.list", source="scraped/peaks/sparky/gb1_hsqc.list"),
        spec("gb1_nco.list", source="scraped/peaks/sparky/gb1_nco.list"),
    ],
}

packets["synthetic-NEF-1.1"] = {
    "target": "bmrbdep",
    "assessment": "unified input; verify acceptance",
    "files": [
        spec(
            "nef_1_1_minimal.nef",
            source="synthetic/positive/unified/nef/nef_1_1_minimal.nef",
            purpose="nef",
            code="nm-uni-nef",
        )
    ],
}


def download(url: str, destination: Path) -> None:
    if urllib.parse.urlsplit(url).scheme != "https":
        msg = "Source download requires HTTPS"
        raise ValueError(msg)
    request = urllib.request.Request(url, headers={"User-Agent": "bmrb-packet-collector/1.0"})
    with urllib.request.urlopen(request, timeout=45) as response:
        data = response.read(MAX_DOWNLOAD_BYTES + 1)
        if len(data) > MAX_DOWNLOAD_BYTES:
            msg = "File exceeds 80 MB limit"
            raise ValueError(msg)
        if not data or data[:30].lower().startswith(b"<!doctype html"):
            msg = "Empty file or HTML response"
            raise ValueError(msg)
    destination.write_bytes(data)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _collect_file(specification: SourceSpec, base: Path, directory: Path, stale_names: set[str]) -> CollectedSource:
    destination = directory / specification["name"]
    source = specification["source"]
    if source:
        original = base / source
        if not original.is_file():
            raise FileNotFoundError(original)
        if original.resolve() != destination.resolve():
            shutil.copyfile(original, destination)
    elif specification["name"] in stale_names or not destination.exists():
        url = specification["url"]
        if url is None:
            msg = "Remote source URL is required"
            raise ValueError(msg)
        destination.unlink(missing_ok=True)
        download(url, destination)
    if not destination.is_file() or not destination.stat().st_size:
        msg = "Missing or empty file"
        raise ValueError(msg)
    return {**specification, "status": "present", "sha256": sha(destination), "size": destination.stat().st_size}


def _collect_packet(packet_id: str, base: Path, out: Path, errors: list[tuple[str, str, str]]) -> None:
    item = packets[packet_id]
    directory = out / packet_id
    directory.mkdir(parents=True, exist_ok=True)
    names = [f["name"] for f in item["files"]]
    duplicates = {name for name, count in Counter(names).items() if count > 1}
    if duplicates:
        msg = f"Packet {packet_id} has duplicate destination filenames: {sorted(duplicates)}"
        raise ValueError(msg)
    # A previous version assigned the same output path to two different
    # 1VII sources. A cached local file may therefore contain the wrong
    # bytes even though the earlier command reported success. Detect old
    # collisions before deciding whether a downloaded file can be reused.
    manifest_path = directory / "packet.json"
    stale_remote_names: set[str] = set()
    if manifest_path.is_file():
        old = json.loads(manifest_path.read_text(encoding="utf-8"))
        old_names = [r.get("name") for r in old.get("files", []) if r.get("status") == "present"]
        stale_remote_names = {n for n, count in Counter(old_names).items() if count > 1}
    entries: list[CollectedSource] = []
    for f in item["files"]:
        row: CollectedSource = {**f}
        try:
            row = _collect_file(f, base, directory, stale_remote_names)
        except (OSError, ValueError, urllib.error.URLError) as exc:
            row.update(status="missing", error=f"{type(exc).__name__}: {exc}")
            errors.append((packet_id, f["name"], type(exc).__name__))
        entries.append(row)
    # Verify the final state, not just the hash observed immediately after
    # each copy/download. No silent overwrites or source drift are allowed.
    for row in entries:
        if row["status"] == "present":
            present = directory / row["name"]
            if sha(present) != row["sha256"]:
                msg = f"Packet {packet_id}: source changed after collection: {present}"
                raise ValueError(msg)
    missing_required = [r["name"] for r in entries if r["required"] and r["status"] != "present"]
    manifest = {
        "packet_id": packet_id,
        "target": item["target"],
        "assessment": item["assessment"],
        "collected_at": datetime.now(UTC).isoformat(),
        "source_evaluation_root": str(base),
        "complete_on_disk": not missing_required,
        "submission_validated": False,
        "missing_required": missing_required,
        "files": entries,
    }
    (directory / "packet.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(
        f"{packet_id}: {'files collected' if not missing_required else 'INCOMPLETE'} "
        f"({sum(r['status'] == 'present' for r in entries)}/{len(entries)}); "
        f"submit-ready=NO"
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--evaluation-root", type=Path, default=Path.cwd())
    parser.add_argument("--out", type=Path, default=Path("analysis/submission-packets"))
    parser.add_argument("--only", nargs="*", choices=sorted(packets))
    args = parser.parse_args()
    base = args.evaluation_root.resolve() / "test_files"
    out = args.out.resolve()
    errors = []
    for packet_id in args.only or list(packets):
        _collect_packet(packet_id, base, out, errors)
    (out / "collection-errors.json").write_text(json.dumps(errors, indent=2) + "\n")
    print(f"\nPackets: {out}")
    print(f"Missing-file records: {len(errors)}; see collection-errors.json")
    print("No remote conversion submissions were made.")


if __name__ == "__main__":
    main()
