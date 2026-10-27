# Evaluation status

## Repository consolidation

Packet construction, source collection, explicit submissions, hosted adapters,
evidence ledgers and comparison now live in the installable evaluation package.
Legacy backend corpus commands forward here. Existing evidence directories
remain preserved at their original paths; moving code does not rerun experiments.
The code relocation does not establish any new scientific or hosted equivalence.

## Current focus

Explain [PDBJ-0001](docs/findings/PDBJ-0001-atom-chem-shift-missing.md): why hosted PDBj reports missing mandatory `_Atom_chem_shift` content for a four-row NMR-STAR input, whereas BMRB and both local profiles report native validation `OK`. Distinguish source preservation, deposition validity, version/resource differences, and hosted submission/validation behavior.

## Established local evidence

- Evaluation fixtures and manifests are owned by the adjacent `bmrb-extract-evaluation` checkout. The input `synthetic/positive/chemical_shifts/nmr_star/assigned_shifts.str` is **612 bytes**, SHA-256 `e60b4f421870ff3a83ecce82fd6239534b2149e8c9d2493861df36cbd50124f3`, with four directly inspected `_Atom_chem_shift` records.
- The explicitly typed local-only `bmrbdep` CLI completed on 2026-10-22, attempt `58cc3712-5c5f-442e-9654-77f4511924c5`. Both installed `pdbj_local` and `bmrb_local` profiles completed with native validation `ok`, zero native errors/warnings, and six retained artifacts each. Hosted instances were not selected.
- The operator replayed the evidence consistency checks: all **12** retained artifact sizes/SHA-256 hashes, progress-stage events, three linked JSONL ledgers, and common source bundle passed verification.
- The independent chemical-shift checker subsequently read and hash-verified the retained NMR-STAR files and returned **`preserved` for both local profiles**: four input rows, four output rows, four matched rows, no precision changes across 12 compared columns (including row `ID`, atom/residue/entity identity, `Val`, `Val_err`, and `Ambiguity_code`). The additional output-only `Entry_ID` remains unchecked. This is **source-record preservation within the checker's scope**, not complete NMR-STAR/output-deposition validity or hosted equivalence.

## Current branch validation

- Draft [PR #5](https://github.com/josephcourtney/bmrb_extract_backend/pull/5) develops the conservative independent checker and extracts shared evidence helpers to remove the CLI↔runner import cycle.
- On 2026-10-22, the operator's last `just test` completed **118/119** cases; the sole failure referenced the old `corpus_evidence.corpus_versions` namespace after the shared-module extraction. `just check` also found a single Ruff S404 import warning in the shared module.
- Both reported issues have been corrected on the PR branch: the test now mocks `corpus_evidence_shared.corpus_versions`; S404 is narrowly configured for the shared module's classification of `subprocess.SubprocessError`. **A fresh `just fix` / `just check` is still required.** The previously verified local comparison is not invalidated by these import/test changes.

## Open hosted discrepancy

- PDBj hosted conversion `8000200` completed its processing task but failed native validation with `Missing mandatory content: The mandatory loop '_Atom_chem_shift' is missing`. Read-only preview and statistics expose no assigned shifts; the reported raw output (2,380 bytes) and JSON report (3,516 bytes) have **not** been retrieved. The failure was explicitly reported, so silent acceptance is **not** established.
- Local/BMRB reference utilities report `NmrDpUtility` 5.4.1 with CS statistics 2026-10-01. Hosted PDBj reports 5.4.4 with CS statistics 2026-10-14; the local PDBj candidate matches the utility version but has CS statistics 2026-10-09. The candidate is **not an exact deployment reproduction**. Differences in supplemental inputs, workflow options, worker configuration or output availability are unresolved.
- The minimal fixture may be incomplete as a deposition. Independent source preservation and native deposition validity must remain separate determinations.

## Remaining qualification gaps

- Obtain the existing failed PDBj output/report only through documented authorized **read-only** access; record exact access limitations if unavailable. Do not start repeated remote conversions to compensate for missing evidence.
- Independently assess the fixture's structural/deposition validity and output-only metadata/list relationships, especially `Entry_ID`; extend row-level source preservation to NEF, restraints, peaks, topology and coordinates.
- Capture precise upstream revisions/image digests and compatible input bundles before claiming hosted/local equivalence or a PyPI-ready scientific conformance implementation.
- No GitHub Actions are required. Local checks and explicitly authorized, bounded functional runs are the qualification mechanisms.

## Handoff

Run `just fix && just check` on a fresh checkout of `feature/independent-shift-preservation-20261022`. Keep PR #5 as draft and `main` unchanged until the code-quality gate passes. Preserve the successful local attempt and pursue the existing failed hosted session read-only; the independent local preservation finding is recorded in [PDBJ-0001](docs/findings/PDBJ-0001-atom-chem-shift-missing.md). See [TODO.md](TODO.md) for immediate tasks.
