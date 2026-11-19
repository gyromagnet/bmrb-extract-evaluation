# BMRB-Extract scientific review

This bundle contains 26 cases submitted to the PDBj and BMRB production BMRB-Extract services, together with the captured conversion results.

## Contents

| Path | Contents |
| --- | --- |
| [`review-index.csv`](review-index.csv) | Case inventory and scientific context |
| [`coverage-matrix.csv`](coverage-matrix.csv) | Input-format coverage across the cases |
| [`hosted-results.csv`](hosted-results.csv) | Recorded conversion and output-retrieval outcomes for both services |
| [`cases/`](cases/) | Submitted inputs, captured hosted outputs, conversion records, and a description of each case |
| [`SOURCES.md`](SOURCES.md) | Source acquisition evidence and unresolved provenance limitations |

Each case has the following principal files and directories:

```text
cases/<case-id>/
├── README.md
├── inputs/
├── outputs/
│   ├── pdbj/
│   └── bmrb/
├── pdbj-conversion.jsonl
└── bmrb-conversion.jsonl
```

The case README describes the source study, format, provenance, submitted file-to-selector mapping, scientific limitations, and recorded service outcomes. The `inputs/` directory contains the submitted files. The `outputs/` directories contain captured artifacts from each service.

The service-specific JSONL files contain executed submission commands, ordered redacted HTTP metadata, response status codes, service-reported results, warnings, errors, and references to diagnostic responses. They do not contain complete HTTP bodies or per-request timestamps. Available response bodies are stored under `outputs/<service>/<attempt>/diagnostics/`, while downloaded ZIP archives and extracted artifacts are stored under `download/`. Each attempt's `manifest.json` records captured artifacts and hashes. Missing HTTP data and missing outputs have not been reconstructed.

## Hosted service outcomes

| Service | Recorded outcome |
| --- | --- |
| PDBj | All 26 conversions were reported as completed. Output bundles were downloaded for 25 cases; the ARIA 5LG9 capture is partial. |
| BMRB production | All 26 conversions failed. Captured model-conversion logs report `++ERROR - Read chemical component dictionary failed.`, associated with missing dictionary paths. |

A reported **completed conversion** denotes service-reported execution status, not preservation of scientific information. **Downloaded** denotes captured hosted files; **partially downloaded** denotes incomplete capture. The BMRB production failures are observed service errors and do not, by themselves, establish defects in the submitted scientific data.

The collection includes native source extracts, derivative controls, intentionally unmatched diagnostics, and cases with incomplete same-study companions. These distinctions are documented in the case descriptions and index. No local scientific tests or new hosted submissions were performed during the dossier restructuring.

## Relationship to retained historical corpora

The case directories are authoritative for the **submitted bytes and captured hosted attempts** in this 26-case review, not for every earlier acquisition or trial. The historical `source-packets/2026-11-19/` acquisition dossier retains candidate sources, parents, diagnostic leads, source URLs, hash provenance, and explicit negative findings. The earlier `review-packets/pdbj-2026-11-05/` collection retains additional cases, attempts, blocked controls, and distinct output evidence. The root `supporting-records/` directory retains per-case provenance, submission and feedback JSON, which are not byte-identical with the review's conversion logs.

The machine-readable [cross-corpus blob inventory](../docs/corpus-identity-inventory.csv) identifies identical Git blobs. It is **not** a claim of semantic or attempt-level equivalence. Do not delete source acquisition, historical review, or supporting records on the basis of matching bytes alone. In particular, retain their unique files until their scientific provenance and consumers have been reconciled.
