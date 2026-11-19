# BMRB Extract evaluation

Independent scientific qualification of NMR extraction and conversion: information preservation, scientifically justified transformations, actionable diagnostics, and controlled comparisons between local, PDBj and BMRB services. A reported successful conversion is **not** a scientific correctness verdict.

## Active repository

| Path | Purpose |
| --- | --- |
| [`src/bmrb_extract_evaluation/`](src/bmrb_extract_evaluation/) | Packet assembly, hosted/local adapters, independent validation and comparison |
| [`tests/`](tests/) | Automated local qualification and regressions |
| [`test_files/`](test_files/README.md) | Matched scientific originals, synthetic controls, candidate reader coverage |
| [`coverage/`](coverage/scope-v1.toml) | Required workflow and reader coverage contract |
| [`issues/`](issues/README.md) | Classified observations and executable offline evidence replays |
| [`scientific-review/`](scientific-review/README.md) | 26 hosted cases: compact metadata, scientific limitations, and archived artifact indices |
| [`docs/`](docs/) | Current methodology, scientific findings, and archived evidence documentation |

The 26-case review's case-local `records/` hold upload plans, provenance, feedback, and original captured SHA-256 manifests. Nine source/output specimens needed by offline issue reproductions remain checked in. Other raw case inputs, downloaded ZIPs, and verbose hosted captures are recoverable from pinned Git commit `3840fd7bac8489d31f57210ee8022080c179ca2f`, not copied into the active checkout. The historic source acquisition and manual review collections remain at an earlier pinned archive commit. [Evidence archive and retrieval](docs/ARCHIVED_PACKET_EVIDENCE.md).

## Project records

[DESIGN.md](DESIGN.md) defines intended invariants and ownership; [PLAN.md](PLAN.md) defines execution order; [STATUS.md](STATUS.md) records current state; [TODO.md](TODO.md) contains immediate open work. [POLICY.md](POLICY.md) defines document roles; [AGENTS.md](AGENTS.md) provides development guidance; [ISSUES.md](ISSUES.md) points to the issue catalog.

## Offline checks

`just check` validates the package and active corpus, `just build` builds the wheel, and `just archive-verify` checks archived bytes and SHA-256 against the case-local evidence manifests using local Git objects. The last command can be expensive and requires a clone containing the pinned archived history. These commands do not submit data to hosted services. Hosted operations require explicit authorization.
