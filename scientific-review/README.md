# Scientific review of hosted conversions

This is the metadata and issue-specific evidence for 26 conversion cases captured from the PDBj and BMRB production services on 19 November 2026. It records hosted observations; scientific equivalence and information preservation are not established merely by conversion completion.

## Case records

| Path | Contents |
| --- | --- |
| [`review-index.csv`](review-index.csv) | Case identities, scientific evidence classes and limitations |
| [`coverage-matrix.csv`](coverage-matrix.csv) | Input format coverage |
| [`hosted-results.csv`](hosted-results.csv) | Conversion and retrieval outcomes |
| [`service-selectors.json`](service-selectors.json) | Explicit service input selectors |
| [`SOURCES.md`](SOURCES.md) | Source acquisition findings and unresolved origin/semantics questions |
| [`cases/`](cases/) | Case descriptions, evidence indexes, attempt records and selected issue specimens |

Each `cases/<case>/` contains a descriptive `README.md`, an artifact `manifest.json`, a conservative `findings.json`, two captured conversion JSONL logs, and `records/` with per-case provenance, submitted selectors, service feedback and hosted SHA-256 attempt manifests. `manifest.json` records each original raw path, byte count, Git blob identity and whether a specimen is still local or archived.

Raw submitted inputs and hosted outputs not needed by existing offline issue reproductions are retained at immutable Git revision `3840fd7bac8489d31f57210ee8022080c179ca2f`, reachable via [the evidence archive record](../docs/ARCHIVED_PACKET_EVIDENCE.md). Archived originals include failed attempts, raw diagnostics, ZIPs and incomplete retrieval evidence. The original source and output SHA-256s remain in the case-local submission and attempt manifests. A subset of nine raw objects remains locally for existing offline issue reproductions.

## Recorded service outcomes

| Service | Observed result |
| --- | --- |
| PDBj | 26 conversions reported complete; 25 output bundles downloaded and 5LG9 ARIA partially captured |
| BMRB production | 26 conversion failures; captured diagnostics report chemical-component dictionary access errors |

A completed conversion is not a scientific pass. Missing outputs, partial captures, unverified native dialects and incomplete same-study companions remain explicitly unresolved. No new hosted submissions or local scientific qualification were performed as part of this repository restructuring.

Older acquisition and manual-review packets are separate historical collections preserved at pinned revision `46ba5d14245dd686fc7b67e2f81b53d4763b7e96`, not part of the 26-case active dossier.
