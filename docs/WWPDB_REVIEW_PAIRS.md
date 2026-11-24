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

The Version 2 paths were verified in the public PDBj archive directory indexes
by middle-two-character shard. "Listed" proves publication of a file, *not*
scientific correspondence with any particular submitted source subfile.

| PDB | BMRB | Retained current case | Published V2 | Qualification limit |
| --- | --- | --- | --- | --- |
| 2L9R | 17484 | `cns-2l9r` | Listed: `l9/2l9r_mr.str.gz` | PDBj packet contains only 38 selected hydrogen bonds, excluding other native data and 91 RDCs in shifts |
| 2MTX | 25190 | `biosym-2mtx` | Listed: `mt/2mtx_mr.str.gz` | BIOSYM wildcard, averaging and atom naming unresolved |
| 6SVC | 34432 | `cyana-6svc` | Listed: `sv/6svc_mr.str.gz` | CYANA group/atom correspondence remains unqualified |
| 2N7H | 25334 | `aria-restraint-xml-2n7h` | Listed: `n7/2n7h_mr.str.gz` | ARIA XML contribution identities and ambiguity unqualified |
| 2BUG | 6696 | `aria-restraints-2bug` | Listed: `bu/2bug_mr.str.gz` | Hydrogen mapping not included in the hosted submission |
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
and acquisition exits nonzero if any selected archive has a transport failure. It reads two archive versions for five cases and the
Version 1 file for 7UV4. Each complete download is checked for gzip integrity,
compressed and decompressed length and SHA-256, and published without
overwriting existing files. Missing Version 2 archives are explicitly tracked.
Retrieval timestamps and source URLs are recorded in
`analysis/wwpdb-archive-pairs/manifest.json` (untracked).

The audit compares basic NMR-STAR loop **category and row inventories** of the
published Version 2 and the retained PDBj converter output. It records
missing files, parse errors and differing category counts without marking
them as converter defects. Different packet scopes mean even identical counts
cannot constitute a preservation pass. The full Version 1 native materials
still need independent dialect-aware parsing and per-restraint correspondence,
including atom/residue numbering, ambiguity, units and bounds.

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

