# Supporting machine records

Each case has three records retained separately from its reviewer-facing README:

| File | Captured information |
| --- | --- |
| `provenance.json` | Source locations, original files, transformations and hashes |
| `submission.json` | Upload selectors and executed submission commands |
| `feedback.json` | Hosted-service statuses, warnings, errors and response references |

Original server diagnostics, manifests and downloaded artifacts remain in the case's `outputs/` directory. These records are not local scientific validation results.
