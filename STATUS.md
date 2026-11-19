# Current status

The active repository retains the evaluation package, regression and scientific qualification fixtures, coverage contract, 23 classified issue records, and the compact [26-case hosted review](scientific-review/README.md).

The hosted review now stores case-local provenance, submission plans, feedback, scientific limitations and 53 original SHA-256 attempt manifests. Nine raw specimens supporting offline issue reproductions remain local. Other submitted inputs and hosted output captures were externalized to pinned Git revision `3840fd7bac8489d31f57210ee8022080c179ca2f`; the full pre-change tree is on `archive/pre-lean-corpus-20261119`. The older historical packet archive is pinned separately. [Evidence archive](docs/ARCHIVED_PACKET_EVIDENCE.md).

## Hosted observations

- PDBj reported all 26 conversions complete, with 25 downloads and one partial (5LG9 ARIA).
- BMRB production failed all 26; observed diagnostics identify dictionary-access errors.
- These are execution observations, not independently qualified scientific passes.

## Unresolved qualification

Independent reader semantics, matched original-source bundles, complete source-to-output accounting, and runtime/resource equivalence remain incomplete. The 137 required [scope obligations](docs/CORPUS_SCOPE.md) are not certified by the hosted dossier. Three previously labelled byte-exact scraped fixtures (TopSpin, XWinNMR and SAXS) have unresolved source/local blob mismatches, correctly recorded in `test_files/scraped/manifest.tsv`.

The local `just check`, `just build`, and `just archive-verify` execution gates have not been run in this GitHub-only session. No hosted submission was performed. Immediate qualification work is in [TODO.md](TODO.md). Historical campaign results are recoverable from [the pinned archive](docs/ARCHIVED_PACKET_EVIDENCE.md).
