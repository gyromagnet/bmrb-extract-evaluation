# BMRB Extract Evaluation

Independent assessment of the correctness, completeness, diagnostics and reproducibility of BMRB Extract conversion services. A conversion reported as successful is **not** evidence of scientific validity.

## Repository layout

| Path | Purpose |
| --- | --- |
| `src/bmrb_extract_evaluation/` | Corpus assembly, hosted/local clients, evidence collection and scientific checks |
| `tests/` | Tests for the evaluation tools |
| `test_files/` | Test fixtures and original scientific source material |
| `scientific-review/` | Current reviewer-facing set of 26 two-service cases, exact submissions, captured outputs, and conversion logs |
| `supporting-records/` | Machine-readable provenance, acquisition records, submission metadata and service feedback |
| `docs/` | Qualification methods, findings, historic experiment reports and source limitations |
| `examples/` | Small documented input examples |

The 26-case review corpus is an evidence snapshot, not a passing qualification suite. Its PDBj conversions were reported complete; all recorded BMRB production attempts failed at the model/dictionary stage. Interpret these outcomes using the specific case records and the limits in [scientific-review/README.md](scientific-review/README.md).

## Development and experiments

- `just check` — format, lint, type, tests, architecture, and scope checks
- `just build` — build the evaluation wheel
- `just corpus-build` — build the official packet candidate suite (offline)
- `just corpus-audit` — read-only corpus readiness report
- `just review-check` — verify all 26 review cases, original evidence hashes, and derived views
- `just review-build analysis/scientific-review-export` — export a new, verified, offline dossier
- `just packets --help`, `just evidence --help` — explicit packet and evidence clients
- `just wwpdb-pairs list`, `just wwpdb-pairs acquire`, `just wwpdb-pairs audit` — public archive source pairing and descriptive comparison

Run evidence belongs under `analysis/` and is untracked. Hosted submissions require an explicit `--remote` selection and `BMRB_EXTRACT_ALLOW_REMOTE=1`; no hosted submissions are performed by packet construction or review export.

The offline review exporter regenerates the 26 case READMEs, three summary tables, and the complete retained evidence tree from canonical supporting records and hash-checked immutable bytes. It does not submit new conversions. See [docs/EVIDENCE_MODEL.md](docs/EVIDENCE_MODEL.md).

## Historical material

The superseded November 5 `review-packets/`, November 19 `source-packets/`, and P0 browser runner are preserved at Git branch `archive/review-evidence-before-cleanup-20261123` (pre-cleanup commit `ee0e5b56dc0f32e4b090df61a0e348f4edc8402b`). Unique original acquisitions were also retained in `test_files/original_sources/`, with provenance in `supporting-records/acquisition-20261119/`.

For archived native NMR restraints versus exact original OneDep uploads, see [docs/DEPOSITION_SOURCE_AVAILABILITY.md](docs/DEPOSITION_SOURCE_AVAILABILITY.md). Current development state and next actions are in [STATUS.md](STATUS.md) and [TODO.md](TODO.md). See also [docs/HISTORICAL_EVIDENCE.md](docs/HISTORICAL_EVIDENCE.md), [DESIGN.md](DESIGN.md), [PLAN.md](PLAN.md), [CHANGELOG.md](CHANGELOG.md), and [POLICY.md](POLICY.md).
