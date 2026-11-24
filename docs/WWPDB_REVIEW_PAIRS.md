# wwPDB reviewed-restraint archive pairs

## Evidence scope

This investigation compares public archival states, not a set of original OneDep
HTTP uploads and subsequent signed deposition approvals. The wwPDB's Version 1
`<pdb>.mr.gz` holds native-format restraints as released (often with annotations,
hydrogen coordinates or concatenated files). Its Version 2
`<pdb>_mr.str.gz` is an NMR-STAR 3.1 harmonization of the original restraints,
not an independent scientific gold standard. wwPDB explicitly cautions that
harmonization may change or lose data. Current PDBj BMRB-Extract conversions
are a **third, separately executed path** from newly assembled test packets,
not the original wwPDB production workflow.

Official source descriptions:
- [wwPDB Version 2 restraint release](https://www.rcsb.org/news/5764422099cccf72e74ca271)
- [RCSB file download formats](https://www.rcsb.org/docs/programmatic-access/file-download-services)
- [PDBj NMR restraint guidance](https://pdbj.org/help/nmr-restraints?lang=en)

## Candidate inventory, checked 2026-11-23

The local acquisition on 2026-11-23 (UTC 2026-11-24) retrieved six V1 and four V2 files from files.wwpdb.org. The table records observed downloads, not assumed availability or scientific correspondence.

| PDB | BMRB | Retained current case | Published V2 | Qualification limit |
| --- | --- | --- | --- | --- |
| 2L9R | 17484 | `cns-2l9r` | Retrieved: `l9/2l9r_mr.str.gz` | PDBj packet contains only 38 selected hydrogen bonds, excluding other native data and 91 RDCs in shifts |
| 2MTX | 25190 | `biosym-2mtx` | Retrieved: `mt/2mtx_mr.str.gz` | BIOSYM wildcard, averaging and atom naming unresolved |
| 6SVC | 34432 | `cyana-6svc` | Retrieved: `sv/6svc_mr.str.gz` | CYANA group/atom correspondence remains unqualified |
| 2N7H | 25334 | `aria-restraint-xml-2n7h` | HTTP 404 on both endpoints | ARIA XML contribution identities and ambiguity unqualified |
| 2BUG | 6696 | `aria-restraints-2bug` | Retrieved: `bu/2bug_mr.str.gz` | Hydrogen mapping not included in the hosted submission |
| 7UV4 | 31016 | `xplor-7uv4` | **Not listed:** no `uv/` Version 2 shard | PDBj native wildcard semantics unqualified; later merged NMR archive not a substitute for V2 |

The Version 1 native source files for 2L9R, 6SVC, 2N7H and 2BUG
are already preserved in `test_files/` as complete archives.
The 2MTX BIOSYM native extract is separately retained.
All six have PDBj BMRB-Extract output evidence in
`scientific-review/cases/<case>/outputs/pdbj/`.
The original 26-case evidence and generated descriptions are never altered.

## Reproducible local acquisition

From the evaluation checkout, run:

```sh
just wwpdb-pairs list
just wwpdb-pairs acquire
just wwpdb-pairs audit > analysis/wwpdb-archive-pairs/triage.json
```

The script accesses only the public wwPDB archive via HTTPS, not any
BMRB-Extract service. It tries files.wwpdb.org first and the official PDBj mirror
second. TLS certificate verification is never disabled. A transport or certificate
failure is recorded for each attempted mirror; the manifest is still published
and acquisition exits nonzero if any selected archive has a transport failure. It attempts both archive versions for five cases and V1 for 7UV4. The local run retrieved four complete pairs. Each complete download is checked for gzip integrity,
compressed and decompressed length and SHA-256, and published without
overwriting existing files. Missing Version 2 archives are explicitly tracked.
Retrieval timestamps and source URLs are recorded in
`analysis/wwpdb-archive-pairs/manifest.json` (untracked).

The audit uses the existing independent STAR tokenizer and loop reader, including unquoted saveframe references such as `$entity_1`, rather than a CIF parser. It compares basic NMR-STAR loop **category and row inventories** of the
published Version 2 and the retained PDBj converter output. It records
missing files, parse errors and differing category counts without marking
them as converter defects. Different packet scopes mean even identical counts
cannot constitute a preservation pass. The full Version 1 native materials
still need independent dialect-aware parsing and per-restraint correspondence,
including atom/residue numbering, ambiguity, units and bounds.

## Observed acquisition identities

The local manifest records exact compressed and decompressed SHA-256 identities. V1 hashes for the four paired entries agree with the following observed acquisition records; full raw archives and manifest remain in untracked analysis output. The first inventory encountered CIF-parser errors on all available archived and hosted STAR files; these errors are not evidence of malformed NMR-STAR.

| PDB | V1 compressed SHA-256 | V2 compressed SHA-256 |
| --- | --- | --- |
| 2L9R | `cde5665bd82544e5908954ef7d081e28d20b9c3fed03b54989eccb2896d83479` | `8cc571b8ec6882b0de8a7bb0ee66493368c3349855091fdb30dc83b0fd21ce77` |
| 2MTX | `e30ee42b4e0ee796d8b86b5032d5d8272a6538a3f10b15c1f2c8bb639c76f174` | `0d35eb19b938df8dd1e93bd521435bd7ac982a668c6258f8ee4205852e858c92` |
| 6SVC | `504b3b0d49add491856cd151238f38a2b22206022a91c7b5e38a843429304217` | `b4e85bd5c669ed47a61e4737bfb41c83b27d14990d256ed85407986f1e1fbc03` |
| 2BUG | `f1e010ad94e1324d16ae8d83720db6b9bb3ea87aa8c4400af0b2973326b78499` | `7d2c210104fb0fba21b5eff3e005cd7a9001c481bce6dedaa409ad7057bc614b` |

## First restraint-level observations

The 2026-11-23 local audit after the STAR parser correction produced category
inventories for all ten available STAR files (four archive, six PDBj). All
eight compressed archive files supplied for inspection matched both their
compressed and decompressed SHA-256 manifest entries. The absence of a parse
error is a bounded inventory result, not full NMR-STAR conformance.

### 2L9R: direct CNS hydrogen-bond positive control

The exact V1 lines 1856–1893 form the 3,420-byte input
`02_hbonds.tbl` (Git blob `18063950af1fc20c8236c12272879646499d5afc`,
SHA-256 `3b742481f2e4b0ce4269856c15632c5c81b60d29701f389eef435067f4674fd2`).
The V2 saveframe `CNS/XPLOR_distance_constraints_5` has Block_ID 5 and
Constraint_type hydrogen bond. The PDBj capture `C_8000315_nmr-data.str`
(Git blob `5fbc9266ebf13675e029830d2c389509b18ebe5a`,
SHA-256 `bae31628225b36f364198f4812f9174db73e738c11519f00311ab386c359a18a`)
has a separate 38-row list, `CNS_distance_restraints_1`.

Independent direct comparison of the original CNS selections with each output
found a bijection for all 38 pairs and all target/lower/upper decimal values:
19 O–HN pairs with 1.90 / 1.80 / 2.09 Å and 19 O–N pairs with
2.85 / 2.70 / 3.13 Å. Map native HN to H, use chain A and compare unordered
endpoints by residue index and atom name. V2 reverses all 19 O–HN pairs,
retains original HN author labels, and gives one member per logical restraint.
The recent PDBj file retains O-first order, original author names and unit
weights. V2 stores targets in Distance_val while PDBj uses Target_val.
Compare numerical values rather than raw decimal spelling.

This establishes preservation of these direct distance facts, not of the
remaining source restraint classes, a complete OneDep packet, or the original
force function. The existing [independent 2L9R profile](MATCHED_CNS_BASELINE.md)
describes the separate coordinate and shift controls and remaining caveats.

### 6SVC: historical bound-direction loss; recent upper-limit coverage

The V1 archive names the four original sections explicitly. Lines 33–722
are 690 `bundleShort.lol` lower-limit records; lines 787–1389 are 603
`bundleShort.upl` upper-limit records. The exact latter byte slice is the
existing 69,460-byte PDBj input `4_bundleShort.upl` (Git blob
`cefd7cdb3c69e3ff9d58b8f06dbc9fe5efdd33be`, SHA-256
`5649c9dcd8812835a03b6788c8c67f8d54ad1bd50e9a4bf47700fc2c8ca23a2c`).
The [CYANA manual](https://cyana.org/wiki/CYANA_Command%3A_distances_make)
distinguishes upl upper and lol lower bounds.

In V2 `DYANA/DIANA_distance_constraints_3`, 1,482 member rows represent
1,293 logical restraint IDs. Group by list ID and restraint ID, reconstruct
unordered author endpoint triples (Auth_seq_ID, Auth_comp_ID, Auth_atom_ID),
and require every member in a group to carry the same original pair/value.
The multiset of 1,293 resulting pair/value facts equals the combined native
LOL and UPL multiset exactly, including 130 cross-file duplicates. Yet all
1,482 member rows have an upper bound and none has a lower bound. Thus
690 source lower-limit facts lose their inequality direction, even though
the original numeric values and author atom pairs are retained. The 62 V2
parse-error rows also correspond to records from the CCO section; their
scientific interpretation is outside this check.

The PDBj output `C_8000316_nmr-data.str` (SHA-256
`e3cf3f2d8e110a2ce77bb65d5eacf3d085118caca274cd9281c5eb00e3f50927`)
contains two distance lists with 570 and 33 logical IDs (890 and 79 member
rows). Compare each (list ID, restraint ID) group by unordered author
endpoint triples using Auth_atom_name and upper-limit decimal value.
All 603 source UPL facts match exactly, with no missing or excess groups.
This is bounded author-pair/upper-bound preservation, not qualification
of pseudoatom expansion, averaging or assignment logic. The PDBj packet
did not include LOL, CCO or ACO; no claim about its handling of those
sections follows from this comparison.

V2 is a negative reference for direction preservation, not a gold standard.

### 2BUG and 2MTX: limits of archival reference

2BUG V2 has only three Constraint_file rows: comment, distance (unknown
software, zero restraints), and nomenclature mapping. No general-distance
constraint loop exists. The PDBj file has 15,545 member rows, not yet qualified.
The V2 file is an example of historical data loss and cannot adjudicate
individual ARIA restraints.

2MTX V2 has 100 logical NOE restraints (120 members) and two hydrogen-bond
restraints. PDBj has the same logical counts but 154 NOE members and two
hydrogen-bond members. Both have 19 torsion members. Different member counts
are not by themselves a defect: inspect pseudoatom expansions, bounds,
averaging and logic before judging equivalence.

These observations were made from the downloaded archive bytes, retained
repository source and PDBj output, with independent exact source-slice
and row-level comparisons. The offline witness command now encodes the 2L9R and 6SVC observations as exact multiset comparisons. No full-deposition verdict is promoted.

```sh
just wwpdb-witness > analysis/wwpdb-archive-pairs/witness.json
```

The command binds V1/V2 compressed hashes and their acquisition manifest, both native input slices, and retained PDBj output hashes. It exits nonzero if the known comparisons do not reproduce. The historical 6SVC scientific comparison must report `preserved: false` while the separately labeled upper-only loss model reproduces the archive. The recent UPL-only output must preserve the native facts. The command checks author identities and bounds, not expansion, averaging, or physical validity. For changed archive bytes or a newly generated conversion, establish a new identity and assessment instead of editing the pins.

## Admission criteria

A case can become a *bounded* scientific benchmark only after:
1. V1 archive and V2 data are pinned by SHA-256, with source/version identity.
2. Each original native subfile under comparison is identified and traced
   through V2, including all dropped or unparsed data.
3. Matching coordinates, chemical shifts, restraint categories and complete
   molecular/atom identifiers are accounted for; genuine differences are
   adjudicated rather than assuming V2 is correct.
4. The separately submitted PDBj packet's altered/excluded source contents
   and deployment differences are documented before any three-way comparison.
5. The independent assessment is reviewed; until then all cases remain
   `not_evaluated`.

Historical results and the 2010/2019 Version 2 files have different temporal
and software provenance from the November 2026 PDBj conversions. No fresh
remote submissions are authorized by this workflow.

