# Repository consolidation

This record describes the ownership migration and recoverable local cleanup.
During the initial local consolidation, remote branches and main branches were
not rewritten or deleted. The subsequent remote retirement is recorded below.

## Ownership

- Spinbrycg: reusable science and installed bounded interchange inspection.
- Backend: pure planning, local conversion APIs, runtime and native reports.
- Evaluation: corpus, packets, hosted clients, experiments, evidence and findings.

## Local topology

Each repository has one primary worktree, main and one refactor branch.
Seven auxiliary backend worktrees were retired after their heads and dirty
patches were retained and every archived non-cache file was hash-verified.

## Branch dispositions

| Repository | Former branch | Disposition |
| --- | --- | --- |
| bmrb_extract_backend | `feature/corpus-evidence-cli-progress-20261022` | archived: reviewed changes incorporated or superseded; exact history retained |
| bmrb_extract_backend | `feature/external-evaluation-corpus-20261022` | archived: reviewed changes incorporated or superseded; exact history retained |
| bmrb_extract_backend | `feature/single-fixture-jsonl-evidence-20261022` | archived: reviewed changes incorporated or superseded; exact history retained |
| bmrb_extract_backend | `feature/three-way-corpus-conformance-20261020` | archived: reviewed changes incorporated or superseded; exact history retained |
| bmrb_extract_backend | `fix/corpus-evidence-typecheck-20261022` | archived: reviewed changes incorporated or superseded; exact history retained |
| bmrb_extract_backend | `main` | retained active branch |
| bmrb_extract_backend | `refactor/evaluation-ownership` | retained active branch |
| bmrb_extract_backend | `refactor/pure-nmr-planning` | archived: reviewed changes incorporated or superseded; exact history retained |
| bmrb_extract_backend | `test/nmr-real-source-corpus` | archived: reviewed changes incorporated or superseded; exact history retained |
| bmrb_extract_backend | `work/corpus-cli-smoke` | archived: reviewed changes incorporated or superseded; exact history retained |
| bmrb_extract_backend | `work/validate-corpus-cli-refactored` | archived: reviewed changes incorporated or superseded; exact history retained |
| bmrb_extract_backend | `work/validate-corpus-evidence-cli` | archived: reviewed changes incorporated or superseded; exact history retained |
| bmrb_extract_backend | `work/validate-explicit-evidence` | archived: reviewed changes incorporated or superseded; exact history retained |
| bmrb_extract_backend | `work/validate-external-corpus` | archived: reviewed changes incorporated or superseded; exact history retained |
| spinbrycg | `backup/phase4-before-rebase` | archived: ancestry incorporated |
| spinbrycg | `backup/pre-sync-20261007` | archived: exact history preserved; change review required |
| spinbrycg | `feature/bmrb-corpus-adapter-20261020` | archived: ancestry incorporated |
| spinbrycg | `feature/phase4-alternative-witnesses` | archived: exact history preserved; change review required |
| spinbrycg | `feature/phase4-completion-hardening` | archived: exact history preserved; change review required |
| spinbrycg | `feature/phase4-live-upstream-oracle` | archived: ancestry incorporated |
| spinbrycg | `feature/phase4-mandatory-crosswalk` | archived: exact history preserved; change review required |
| spinbrycg | `feature/phase4-nef11-null-required-values` | archived: exact history preserved; change review required |
| spinbrycg | `feature/phase4-parser-conformance` | archived: ancestry incorporated |
| spinbrycg | `feature/phase4-profile-version-dispositions` | archived: exact history preserved; change review required |
| spinbrycg | `feature/phase4-real-file-profile-audit` | archived: exact history preserved; change review required |
| spinbrycg | `feature/phase4-semantic-families-accelerated` | archived: exact history preserved; change review required |
| spinbrycg | `feature/phase4-sequence-code-reconciliation` | archived: exact history preserved; change review required |
| spinbrycg | `feature/phase4-shift-assembly-reconciliation` | archived: exact history preserved; change review required |
| spinbrycg | `feature/phase4-shift-residue-numbering` | archived: exact history preserved; change review required |
| spinbrycg | `feature/phase4-spectrum-dimensions-transfers` | archived: exact history preserved; change review required |
| spinbrycg | `feature/phase4-upstream-bulk-interchange` | archived: exact history preserved; change review required |
| spinbrycg | `fix/phase4-quality-and-test-sizes` | archived: ancestry incorporated |
| spinbrycg | `fix/phase4-upstream-failure-isolation` | archived: ancestry incorporated |
| spinbrycg | `main` | retained active branch |
| spinbrycg | `refactor/evaluation-boundary` | retained active branch |
| bmrb-extract-evaluation | `main` | retained active branch |
| bmrb-extract-evaluation | `refactor/evaluation-ownership` | retained active branch |

Backend content review found all 31 independent-shift commits patch-equivalent
to the baseline. Pure planning was merged explicitly. The remaining validation
branches supplied formatting, ignore rules and validation helpers already
present or superseded; the useful corpus table formatting was incorporated.
Spinbrycg historical branches with divergent histories remain archived without
a claim that every old change has been accepted or incorporated.

## Recovery

The private adjacent `bmrb-refactor-recovery-20261027/` directory contains
original and consolidated all-ref Git bundles, branch-disposition.json, packet
parity evidence, and per-worktree source/evidence archives and manifests.
Archives exclude reproducible caches, virtual environments and Git metadata;
commit graphs are independently retained in the bundles and archive refs.
Original scientific artifacts and private local files are retained. Do not
publish this recovery directory: historical session credentials may be present.

Each original branch tip has a ref beneath
`refs/archive/refactor-20261027/branches/`. For example, in the backend:

```sh
git branch recovered-planning refs/archive/refactor-20261027/branches/refactor/pure-nmr-planning
git for-each-ref refs/archive/refactor-20261027/
```

Detached worktree heads also have refs ending in their original directory
names. To inspect a retired dirty worktree, create a detached worktree at its
archive ref and unpack its corresponding tar archive into that worktree.
Historical ledgers with absolute paths may require restoring the original
directory path before replay; their recorded evidence was not rewritten.

## Validation evidence

- All three canonical just check gates passed; all distributions built.
- Evaluation: 112 tests, including the formerly undiscovered packet tests.
- Original builder versus installed wheels: 144 packet IDs and 575 input
  references match in roles, upload codes and SHA-256 hashes.
- Installed backend/evaluation wheels built and checked packets in an isolated
  environment outside either source checkout.
- Installed Spinbrycg inspector decoded four shifts from the source fixture.
- One bmrb_local pilot completed with native validation ok and six retained
  artifacts. Four source rows matched four output rows across the checker's
  12 fields. Entry_ID and full deposition validity remain outside that scope.
- The pilot selected no hosted targets. No new hosted conversions occurred.

Live pilot artifacts are under evaluation
`analysis/installed-packets/evidence/bmrbdep-nmrstar-shifts/`, attempt
`4f0672c8-3729-4018-b1ee-f07090c8caba`. The summary.json used by the read-only
checker was reconstructed from the retained cases/runs ledgers for that exact
attempt; preservation.json contains the independent field comparison.

## Remaining boundaries

Remote branches supporting open reviews or unresolved divergent work remain.
Archived divergent Spinbrycg work has not been indiscriminately merged. Legacy backend corpus
entry points remain temporary adapters. The local pilot is not full scientific
qualification, hosted equivalence, or a release certification.

## Remote branch retirement

After refreshing origin, 11 backend and 27 Spinbrycg remote branches were
deleted. Decisions used ancestry, exact merged-review head and merge-commit
identity, or the backend consolidation content review. Each deletion used an
exact-head lease and each repository push was atomic. A fresh remote-head
listing verified deletion and confirmed every retained branch tip was unchanged.
The evaluation remote already contained only main.

Retained remote branches:

- `bmrb_extract_backend`: `main`
- `bmrb_extract_backend`: `refactor/pure-nmr-planning`
- `bmrb_extract_backend`: `test/nmr-real-source-corpus`
- `spinbrycg`: `feature/phase4-nef-star-prevalidation-20261019`
- `spinbrycg`: `feature/phase4-nef11-missing-value-lexemes`
- `spinbrycg`: `feature/phase4-upstream-compat`
- `spinbrycg`: `main`
- `bmrb-extract-evaluation`: `main`

The two retained backend feature branches support open reviews 1 and 3.
Spinbrycg missing-value lexemes supports open review 26; prevalidation and
upstream compatibility retain unresolved divergent work. Main branches were
preserved. No replacement refactor branch was published by this cleanup.

Recovery refs are under `refs/archive/remote-cleanup-20261027/` in each local
repository. The private recovery directory's `remote-cleanup/` subdirectory
contains verified all-ref bundles, exact-head decisions, review metadata, push
results and independently refreshed remaining remote heads. For example:

```sh
git push origin refs/archive/remote-cleanup-20261027/feature/corpus-evidence-cli-progress-20261022:refs/heads/feature/corpus-evidence-cli-progress-20261022
```

That command restores the recorded branch tip; inspect it before restoring.

## Publication and cleanup on 2026-10-29

The validated work was published on these active branches:

- Backend: `refactor/evaluation-ownership`.
- Evaluation: `refactor/evaluation-ownership`.
- Spinbrycg: `refactor/evaluation-boundary`.
- Converter fork: `fix/peak-parser-exptl-method`.

The backend's `refactor/pure-nmr-planning` and
`test/nmr-real-source-corpus` remote heads were retired after verifying that
both exact tips are ancestors of the published consolidation branch. The
atomic deletion used exact-head leases. Recovery refs are retained under
`refs/archive/remote-cleanup-20261029/`; their commits also remain reachable
from the published consolidation branch. The earlier retained-branch list
above records the 2026-10-27 snapshot.

The three older Spinbrycg feature branches still contain unique, unresolved
commits and remain available. The active published branches and each repository's
main branch remain needed. Each of the four repositories already had only its
primary worktree; no redundant worktree was found. Spinbrycg's local main was
fast-forwarded to its existing remote main. No primary worktree or scientific
evidence directory was removed.
