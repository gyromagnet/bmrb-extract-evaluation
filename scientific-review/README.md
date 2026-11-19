# BMRB-Extract scientific review

| File                     | What it contains                                                                                                                                                                               |
| ------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ACQUISITION.md`         | A narrative record of where inputs came from, which original archives were recovered, and what source or matching gaps remain. It mixes provenance with local findings and proposed follow-up. |
| `coverage-matrix.csv`    | A map from formats and scientific features to cases, with coverage status, selector codes, and known gaps.                                                                                     |
| `hosted-results.csv`     | A bookkeeping ledger with one row per case and columns for each service’s conversion ID, execution status, retrieval status, and comparison disposition.                                       |
| `README.md`              | The dossier landing page. It summarizes the campaign and links to the major sections.                                                                                                          |
| `review-index.csv`       | A case inventory with study, format, staged file count, evidence class, readiness, and limitations. It describes the packets, while `hosted-results.csv` records what happened when they ran.  |
| `service-selectors.json` | A locally assembled catalog of upload selector codes and labels observed in the deployed web interfaces. Individual case upload mappings live in `submission.json`.                            |
| `SERVICES.md`            | Browser and CLI instructions for submitting and retrieving results, plus a record of the frontend builds and software versions observed during the audit.                                      |

## Case folders

Paths in this table are relative to `cases/<case-id>/`. Each service attempt has its own directory under `outputs/pdbj/` or `outputs/bmrb/`.

| File or path | What it contains |
| --- | --- |
| `README.md` | Study, format, test purpose, source limitations, and links to case records. |
| `inputs/*` | The exact coordinate, shift, restraint, peak, topology, or unified files staged for upload. |
| `provenance.md`, `provenance.json` | Source accessions, archive and extraction details, transformations, and file hashes. |
| `submission.md`, `submission.json` | File-to-selector mapping and test scope. The JSON also records the executed commands. |
| `feedback.md`, `feedback.json` | Locally assembled summaries of conversion IDs, service outcomes, warnings, errors, and artifact retrieval. |
| `expected-science.md`, `validation/expected-invariants.json` | Scientific properties the conversion is expected to preserve. |
| `review.md` | Case-specific review questions and links to the recorded outcomes. |
| `validation/input-inventory.json` | Machine-readable inventory of staged files, roles, source paths, and hashes. |
| `validation/hosted-comparison.json` | Locally generated comparison of hosted outcomes and, where available, selected scientific properties of the outputs. |
| `outputs/README.md`, `outputs/<service>/README.md` | Indexes of the captured results and responses. |
| `outputs/<service>/<attempt>/manifest.json` | Local capture ledger with artifact names, sizes, hashes, and retrieval status. |
| `outputs/<service>/<attempt>/download/*` | Server-provided ZIP and its extracted coordinate, NMR data, and report files, where available. |
| `outputs/<service>/<attempt>/diagnostics/coordinate_validation.json`, `nmr_validation.json`, `output_files.json`, `progress.json` | Direct service responses for validation, output availability, and processing progress. |
| `outputs/<service>/<attempt>/diagnostics/log-*.json`, `C_*_model.cif` | Direct service responses containing task logs and coordinate previews, where available. |
| `outputs/<service>/<attempt>/diagnostics/http-redacted.jsonl`, `observation.json`, `recovered-observation.json` | Local bookkeeping for HTTP activity, server-reported outcomes, and recovered attempt state. |
