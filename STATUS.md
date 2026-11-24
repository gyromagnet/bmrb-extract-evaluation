# Evaluation status

Updated: 2026-11-23. Current focus: independently qualified source-to-output scientific preservation, rather than additional evidence-export infrastructure.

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

A source-backed six-entry wwPDB Version 1/Version 2 investigation is prepared. Public Version 2 restraint files are listed for 2L9R, 2MTX, 6SVC, 2N7H and 2BUG; 7UV4 has no entry in the legacy Version 2 shard. The `wwpdb-pairs` CLI and tests permit public-only download, immutable hash capture and descriptive category comparison with PDBj outputs. Live downloads and full semantic correspondence have not yet been executed on the user's local checkout. See [archive pair methods](docs/WWPDB_REVIEW_PAIRS.md).

## Next decision and blockers

The immediate scientific priority is one independently verified matched-source baseline, including original/derived file provenance, atom and residue correspondence, restraints, shifts and coordinates. Public PDB native-format files may help, but public archived bytes are not automatically identical to original OneDep uploads; see [deposition source availability](docs/DEPOSITION_SOURCE_AVAILABILITY.md).

Then expand reader-specific positive/negative controls, topology-dependent mappings, and independent preservation checks before executing the required interaction matrix. Keep all blocked and unobserved requirements visible. Hosted submissions remain explicitly opt-in.

Execution order is in [PLAN.md](PLAN.md); immediate tasks are in [TODO.md](TODO.md). The evidence contract is in [docs/EVIDENCE_MODEL.md](docs/EVIDENCE_MODEL.md).
