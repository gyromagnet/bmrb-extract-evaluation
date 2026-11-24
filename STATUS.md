# Evaluation status

Updated: 2026-11-24. Current focus: independently qualified source-to-output scientific preservation, rather than additional evidence-export infrastructure.

## Integrated engineering baseline

- PR #1 (repository cleanup) and PR #2 (canonical review records and deterministic export) are merged into `main`. The superseded packet trees and P0 runner are archived at `archive/review-evidence-before-cleanup-20261123`; unique original acquisitions remain under `test_files/original_sources/`.
- The active `scientific-review/` dossier contains 26 paired PDBj/BMRB production cases. Source, packet, attempt and independent assessment records live in `supporting-records/`. The exporter regenerates 26 case READMEs and three CSV views and verifies 695 immutable evidence files without network operations.
- The clean macOS checkout at feature commit `7fa1326a` passed `just check`: formatting, lint, typing, architecture, 137 scope obligations, 355 tests passed and one skipped, and review integrity. `just review-check` verified all 26 cases and 695 immutable files; an earlier `just build` and dossier export also passed. No separate post-merge local test run is documented.

## Observed outcomes and limits

- PDBj reported completion for all 26 cases. Output bundles were captured for 25; the 5LG9 ARIA capture is partial.
- All 26 recorded BMRB *production* attempts failed at the model/dictionary stage with a chemical-component dictionary path error. These observations do not describe the distinct BMRB development service or establish its current state.
- All 26 curated scientific assessments remain `not_reviewed` / `not_evaluated`. Successful execution, an output download, or matching converter reports do not establish scientific validity.
- Historical local source-audit results include 38 coordinate/restraint consistency failures, including one deliberately malformed XML input; these are not 38 newly established upstream converter bugs. The deployed versions and persistence of reported hosted defects require new observations.

## Reviewed archive acquisition

The local November 23 run on `edef9f0` plus Ruff formatting passed `just fix`, `just check` and `just build` (365 tests passed, one skipped, 695 immutable files verified). The official wwPDB endpoint provided all six V1 archives and four V2 archives (2L9R, 2MTX, 6SVC, 2BUG); 2N7H V2 returned HTTP 404 on both endpoints and 7UV4 V2 was not listed. The corrected inventory parsed all ten available STAR files. Independent inspection verified eight uploaded archive files against the manifest and established 2L9R's 38 direct hydrogen-bond facts in both V2 and PDBj, and 6SVC's 603 upper-limit author-pair/value facts in PDBj. The historical 6SVC V2 encodes all 690 original lower-limit facts as upper bounds; 2BUG V2 contains no converted distance restraints. These results are scoped observations, not full-deposition qualifications. PR #4 was locally qualified (382 passed, one skipped, formatting/lint/typing, architecture, 137 scope obligations, 695 immutable files, package build), both hash-bound witnesses reproduced, and the formatted head `3d4f464` was merged at `b92317b`. The November 24 local 6SVC experiment on `1a7a785` used the `upstream-merged` image (utils-nmr 5.4.6, image ID `sha256:4e73d8051dfd98adcca5511b839ffb15ff1d6c0e1f5d242eb35f3f8fa67a8300`). All three conversions completed with zero reported errors and 18 warnings each. The UPL control preserved 603/603 facts; LOL preserved 8/690, with 678 matching direction-reversed facts and a net shortfall of four records; combined preserved 611/1,293. Independent scientific assessment correctly exited 1. This confirms a silent lower-bound conversion defect in the tested image, not necessarily in current hosted deployments. Independent inspection of the uploaded three STAR outputs and six logs/reports verified all nine artifact hashes against the run ledgers. The four omitted logical records are identified; all occur among retained pseudoatom expansions at the same numeric value. The eight correctly directed values are precisely the values at or below 1.8 Å before the first `UPL SET TO 8A` inline comment (archive line 317); all 23 such values after it are reversed or omitted. Original `.lol` filenames survive in the merge report, so the suspected defect concerns effective direction state during parsing/remediation. The four-arm hash-bound minimal filename/comment experiment is implemented; fresh local execution, internal-state tracing and PR #5 engineering gates remain outstanding. See [6SVC experiment](docs/6SVC_CYANA_EXPERIMENT.md). See [archive pair methods](docs/WWPDB_REVIEW_PAIRS.md).

## Next decision and blockers

The immediate scientific priority is one independently verified matched-source baseline, including original/derived file provenance, atom and residue correspondence, restraints, shifts and coordinates. Public PDB native-format files may help, but public archived bytes are not automatically identical to original OneDep uploads; see [deposition source availability](docs/DEPOSITION_SOURCE_AVAILABILITY.md).

Then expand reader-specific positive/negative controls, topology-dependent mappings, and independent preservation checks before executing the required interaction matrix. Keep all blocked and unobserved requirements visible. Hosted submissions remain explicitly opt-in.

Execution order is in [PLAN.md](PLAN.md); immediate tasks are in [TODO.md](TODO.md). The evidence contract is in [docs/EVIDENCE_MODEL.md](docs/EVIDENCE_MODEL.md).
