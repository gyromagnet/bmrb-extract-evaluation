# Test file corpus

Inputs are classified by **origin**, then (for synthetic files) by **test intent**, followed by scientific category and file format.

- [`scraped/`](scraped/) — existing files collected from external scientific datasets, deposited data, software outputs, and upstream examples.
  - Entries with `origin-unverified` or `extracted-source-unverified` require additional provenance verification.
  - [`manifest.tsv`](scraped/manifest.tsv) records each file's origin and integrity status 
  - [`sources.tsv`](scraped/sources.tsv) tracks format coverage and sources not yet acquired.
- [`synthetic/positive/`](synthetic/positive/) — authored or reconstructed examples designed to exercise recognized parsing and conversion behavior.
  - `unqualified-candidate` marks constructed examples rejected by the pinned native reader; they are retained for review and do not establish positive conformance.
  - `valid-shaped` means structurally plausible, **not** necessarily a complete valid deposition.
  - [`synthetic/positive/manifest.tsv`](synthetic/positive/manifest.tsv) — constructed examples intended to exercise supported behavior.
- [`synthetic/negative/`](synthetic/negative/) — authored invalid or deliberately ambiguous examples designed to test error handling and diagnostics.
  - *Negative* means expected rejection or a clear diagnostic.
  - [`synthetic/negative/manifest.tsv`](synthetic/negative/manifest.tsv) — constructed invalid or ambiguous examples intended to exercise error handling.

## Provenance and interpretation

`source_sha` and `target_sha` in the scraped manifest are **Git blob SHA-1** identifiers, not SHA-256 file checksums. `vendored-byte-exact` means source and local Git blobs were confirmed identical at the time of collection.

`byte-identity-drift-unresolved` records a local Git blob that no longer
matches its historically recorded source blob. It is not byte-exact evidence.
Three current fixtures have this classification: TopSpin coffee peaklist,
XWinNMR erythromycin peaks, and the SAXS ALDH7A1 profile. The recorded upstream
source identities were retained for investigation. See
[active fixture policy](../docs/ACTIVE_FIXTURE_POLICY.md).
