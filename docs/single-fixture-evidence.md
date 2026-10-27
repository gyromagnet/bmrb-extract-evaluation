# Single-fixture evidence collection

Run from the bmrb_extract_backend repository. The collector is a coordination
evidence *producer*; it does not replace independent scientific validation.

## Commands

Local PDBj-candidate and BMRB-profile attempts, plus read-only hosted version
probes (no hosted conversions):

```sh
just corpus-evidence \
  test_files/synthetic/positive/chemical_shifts/nmr_star/assigned_shifts.str
```

To run **one fresh conversion on each hosted site as well** (creates sessions,
uploads files and consumes server resources):

```sh
BMRB_EXTRACT_ALLOW_REMOTE=1 just corpus-evidence-remote \
  test_files/synthetic/positive/chemical_shifts/nmr_star/assigned_shifts.str
```

An equivalent backend-native path is
`chemical_shifts/nmr_star/assigned_shifts.str`.
The adapter accepts paths prefixed by `test_files/scraped/`,
`test_files/synthetic/positive/`, and `test_files/synthetic/negative/`,
mapping them onto the shared evaluation corpus in `../bmrb-extract-evaluation/test_files/`.
When given an existing absolute path, the collector verifies its bytes against that
checkout before converting. The evaluation repository owns and stores all source
fixtures; the backend retains only the execution harness and generated evidence.

Only eligible upload bundles are submitted remotely; unsupported standalone
cases are recorded as unsupported without creating a hosted session.
The two local profiles must already be installed, with immutable image
references configured as described in [the corpus audit](three-way-corpus.md).
No image pulls or silent fallbacks are performed.

## JSONL outputs and evidence

Each invocation creates a new UUID attempt and appends **one JSON object
followed by a newline to each** of:

- `analysis/corpus-evidence/cases.jsonl` — case identity, input SHA-256,
  submitted fixture path, and manifest-provided expectations/provenance.
- `analysis/corpus-evidence/runs.jsonl` — one record with four
  instance observations (PDBj hosted, BMRB hosted, local PDBj candidate,
  local BMRB), software/resource snapshots, input bundles, statuses,
  timing, reports, and output artifact references/hashes when available.
- `analysis/corpus-evidence/comparisons.jsonl` — one record with
  six pairwise comparisons, including comparability and observed execution
  and validation agreements/disagreements.

A common `attempt_id` and `schema_version` link the three records.
The JSONL records are append-only: prior runs are never replaced or deduplicated.
A filesystem lock serializes concurrent writers, but appending to three files
is not a cross-file atomic transaction. If interrupted during appending, use
attempt IDs to identify incomplete triplets.

Raw artifacts, local reports, local Docker logs and hosted downloaded ZIP
contents are retained under
`analysis/corpus-evidence/attempts/<attempt_id>/`. This directory is
ignored by Git and **may include confidential session credentials** in a
0600 `session-tokens.json`. Do not publish it without sanitizing.
The three ledger JSONL files contain no session tokens. Copy required
artifacts to an access-controlled evidence archive before clearing attempts.

## Interpretation

A native `OK` is a reported validation result, not evidence of scientific
correctness. A pair is marked comparable for execution/validation only when
the full declared upload bundle (names, file types, roles, hashes and workflow)
is identical. For this recipe, both local profiles use the same fixed
`coordinates/mmcif/multimodel_altloc.cif` support fixture as hosted uploads,
rather than the older generated MAXIT model. Older runs may still differ.
Any actual bundle mismatch is marked `not_comparable`, not agreement.

Scientific content preservation and diagnostic helpfulness are currently
`not_evaluated`, even when NMR-STAR outputs exist. Independent source-
to-output field comparisons and expert diagnostic review are required before
claiming scientific equivalence. Unavailable hosted downloads remain explicitly
unavailable, not assumed empty or equivalent. Different version strings are
recorded as a possible explanatory variable, not proof of causality.

Hosted submission requires explicit authorization with
`BMRB_EXTRACT_ALLOW_REMOTE=1`. Every invocation using
`corpus-evidence-remote` initiates new hosted work; it does not reuse
earlier sessions. Run sparingly.
