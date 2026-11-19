# BMRB Extract evaluation

This repository records reproducible evaluations of BMRB Extract conversion behavior, including scientific input/output preservation, converter diagnostics, and comparisons of local and hosted services. A reported successful conversion is not evidence of scientific correctness.

## Repository map

| Location | Purpose |
| --- | --- |
| [scientific-review/](scientific-review/README.md) | Current 26-case hosted-service review corpus: submitted inputs, captured outputs, conversion records, and provenance |
| [issues/](issues/README.md) | Classified observations, suspected defects, historical fixes, and offline evidence replays |
| [test_files/](test_files/README.md) | Independently collected and synthetic qualification fixtures |
| [review-packets/](review-packets/README.md) | Historical manually curated review packets and distinct execution evidence |
| [source-packets/](source-packets/) | Historical source acquisition bundles and inventories |
| [supporting-records/](supporting-records/) | Historical acquisition and service feedback records |
| [src/bmrb_extract_evaluation/](src/bmrb_extract_evaluation/) | Evaluation, corpus construction, and qualification implementation |
| [tests/](tests/) | Automated tests |
| [docs/](docs/) | Methodology, findings, and historical qualification reports |
| [p0_suite/](p0_suite/) | Historical P0 submission and browser-runner materials |

The current review corpus is authoritative for its **captured hosted submissions**. Historical corpora remain retained because they may contain distinct attempts, diagnostics, source material, and scientific findings. Their presence does not imply that every historical candidate is a qualified positive deposition.

## Project records

[DESIGN.md](DESIGN.md) describes scope and ownership; [PLAN.md](PLAN.md) describes development strategy; [STATUS.md](STATUS.md) records current state; [TODO.md](TODO.md) contains immediate tasks. [POLICY.md](POLICY.md) defines documentation responsibilities, and [AGENTS.md](AGENTS.md) describes local development checks. [ISSUES.md](ISSUES.md) points to the issue catalog.

## Tooling and boundaries

The Python package and its dependencies are declared in [pyproject.toml](pyproject.toml); available local recipes are in [justfile](justfile). The evaluation package includes local conversion and independent qualification tools as well as hosted-service evidence handling. Historical runners and generated artifacts are not the canonical scientific review dossier.

Hosted submissions require explicit authorization. Conversion outputs, warnings, and service status must be interpreted separately from scientific validity. Credentials, private session records, and unredacted network traces are not part of the public evidence corpus.
