# Supporting machine records

These are **source provenance and captured hosted-service bookkeeping records**, not locally generated scientific validation results. Each case has:

- `provenance.json`: source URLs, file origins, archive members, transformations, and hashes
- `submission.json`: file-to-selector mapping and exact executed submission commands
- `feedback.json`: captured service statuses, warnings, errors, version responses, and raw-response references

The reviewer-facing presentation is in [cases/](../cases/). Original hosted output bytes, diagnostics, and attempt manifests remain inside each case's `outputs/` directory. The conversion JSONL files expose the relevant observations without duplicating these detailed records.
