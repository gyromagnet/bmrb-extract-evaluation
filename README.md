# BMRB Extract evaluation

Independently assess the scientific correctness, completeness, transparency,
and reproducibility of NMR extraction and conversion. A service-reported
successful conversion does not, by itself, establish scientific validity.

## Active repository

| Location | Role |
| --- | --- |
| [`scientific-review/`](scientific-review/README.md) | Current 26-case hosted review: submitted inputs, captured outputs, and recorded conversion attempts |
| [`supporting-records/`](supporting-records/README.md) | Provenance, submission configuration, and service feedback for those cases |
| [`test_files/`](test_files/) | Independent, matched, and synthetic qualification fixtures |
| [`issues/`](issues/README.md) | Defect observations, classifications, and offline reproductions |
| [`src/bmrb_extract_evaluation/`](src/bmrb_extract_evaluation/) | Corpus assembly, evaluation, and independent scientific qualification |
| [`tests/`](tests/) | Offline regression tests |
| [`docs/`](docs/) | Methodology, scientific findings, scope, and qualification reports |

The superseded `source-packets/` acquisition staging and `review-packets/`
manual-review distribution are **not active corpus directories**. Their
complete original file trees remain at pinned commit `46ba5d14245dd686fc7b67e2f81b53d4763b7e96`; see
[archived packet evidence](docs/ARCHIVED_PACKET_EVIDENCE.md). Current evidence
records may cite historical paths, which are resolved against that commit.

## Project records and tooling

[DESIGN.md](DESIGN.md) is the authority for purpose, architecture, and
scientific invariants. [PLAN.md](PLAN.md) is the strategy,
[STATUS.md](STATUS.md) is the current handoff, and [TODO.md](TODO.md) is
short-horizon execution work. [POLICY.md](POLICY.md) defines document roles.
[ISSUES.md](ISSUES.md) points to the issue catalog.

`just check` runs the local validation gates; `just build` builds the
package. Hosted submissions require explicit authorization and are not
performed by these commands. Preserve input/output hashes, error evidence,
deployment identity and independent scientific expectations; do not equate
native acceptance with scientific correctness.
