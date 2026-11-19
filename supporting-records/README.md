# Supporting machine records

Each case has three records retained separately from its reviewer-facing README:

| File | Captured information |
| --- | --- |
| `provenance.json` | Source locations, original files, transformations and hashes |
| `submission.json` | Upload selectors and executed submission commands |
| `feedback.json` | Hosted-service statuses, warnings, errors and response references |

Original server diagnostics, manifests and downloaded artifacts remain in the case's `outputs/` directory. These records are not local scientific validation results.

Some `provenance.json` `source` and `historical_repository_path` values refer
to retired source-acquisition or manual-review packet collections. These are
historical identifiers, **not** expected active-tree paths. Resolve them
against the pinned archive commit `46ba5d14245dd686fc7b67e2f81b53d4763b7e96` documented in
[archived packet evidence](../docs/ARCHIVED_PACKET_EVIDENCE.md). Current
submitted inputs remain in `scientific-review/cases/<case>/inputs/`.

