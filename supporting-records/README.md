# Canonical review records

These records hold the facts used to assemble the reviewer-facing `scientific-review/` dossier. They are separate from the original captured service bytes.

| Location | Authoritative responsibility |
| --- | --- |
| `<case>/provenance.json` | Source identities, acquisition, original bytes, transformations, hashes and scientific provenance limits |
| `<case>/submission.json` | Packet target, exact ordered upload plan, selectors, roles, and executed commands |
| `<case>/feedback.json` | Service-specific attempt status, conversion ID, versions, warnings, diagnostics and artifact references |
| `review-catalog.json` | Case ordering, assessment state, narrative, evidence class and indexed scientific limitations |
| `review-coverage.json` | Curated coverage obligations, including unsupported or unrepresented format rows |
| `review-inventory.json` | Immutable file identity and size inventory of retained `scientific-review/` bytes |
| `acquisition-20261119/` | Reconciled historical November 19 source acquisition evidence |

Conversion JSONL files, diagnostic response bodies, artifact manifests and original ZIPs remain within the case `outputs/` and `*-conversion.jsonl` files in `scientific-review/`. These are recorded observations, not independently validated scientific results.

The boundary and the deterministic offline export/verification procedure are specified in [docs/EVIDENCE_MODEL.md](../docs/EVIDENCE_MODEL.md). The case READMEs and summary CSVs are derived from these records and must not be edited independently.
