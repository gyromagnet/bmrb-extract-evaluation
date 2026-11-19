# BMRB-Extract scientific review

This dossier presents **26 source-file bundles** and captured results from the PDBj and BMRB production BMRB-Extract services. The case directories contain the submitted source files, the hosted outputs, and a conversion log for each service. **No local scientific validation results or inferred scientific equivalence verdicts are included.**

## Review workflow

1. Choose a case from the [case index](review-index.csv), with format scope in the [coverage matrix](coverage-matrix.csv).
2. Read its `README.md` for the source study, format, provenance, input mapping, limitations, and scientific review questions.
3. Examine the exact files under `inputs/` and the hosted files under `outputs/pdbj/` and `outputs/bmrb/`.
4. Use `pdbj-conversion.jsonl` and `bmrb-conversion.jsonl` to inspect executed submission commands, ordered HTTP metadata, service-reported statuses, warnings, errors, and links to raw diagnostic responses.

The [hosted-results ledger](hosted-results.csv) records conversion and retrieval outcomes. **Conversion completed** means the service reported completion, not that scientific information was preserved. **Downloaded** means hosted files were captured. **Partially downloaded** means the capture is incomplete.

## Case layout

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

Each JSONL line is an independently parseable record. HTTP entries contain **redacted request metadata and response status codes**, not full HTTP bodies or per-request timestamps. Available server response bodies are retained under `outputs/<service>/<attempt>/diagnostics/`; downloaded ZIPs and extracted hosted artifacts are retained under `download/`. Each attempt's `manifest.json` identifies the captured artifacts and hashes. Missing HTTP data and missing outputs have not been reconstructed.

Full machine-readable file provenance, original submission records, and detailed captured service feedback are retained separately in [supporting-records/](supporting-records/). Original source acquisitions are retained in [source-packets](../source-packets/2026-11-19/), with [acquisition notes](ACQUISITION.md).

## Observed service outcomes

- **PDBj:** All 26 attempts were reported as completed; 25 have downloaded output bundles. The ARIA 5LG9 attempt has only partially captured outputs, so it must not be counted as fully retrieved.
- **BMRB production:** All 26 attempts failed. The captured model-conversion logs report `++ERROR - Read chemical component dictionary failed.` with missing dictionary paths. These are observed hosted-service errors; they do not establish defects in the submitted scientific data.
- The corpus includes derivative controls, intentionally unmatched diagnostics, and incomplete same-study companions. Consult the case README and [review index](review-index.csv) before treating any case as a scientifically qualified positive control.

No hosted submissions or local scientific tests were performed while restructuring this dossier.
