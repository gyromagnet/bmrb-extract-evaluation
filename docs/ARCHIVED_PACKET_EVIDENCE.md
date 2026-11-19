# Archived packet evidence

The primary checkout contains scientific qualification code, active inputs and
reference outputs, issue-specific reproductions, and the current 26-case hosted
review. The two historical packet collections are **not required for ordinary
qualification runs** and were removed from this branch. Their original files
remain available in Git.

## Immutable preservation point

- Snapshot commit: `46ba5d14245dd686fc7b67e2f81b53d4763b7e96`
- Convenience branch: [`archive/packet-evidence-originals-20261119`](https://github.com/gyromagnet/bmrb-extract-evaluation/tree/archive/packet-evidence-originals-20261119)
- `source-packets/`: 185 original regular files, including the 2026-11-19
  acquisition ledger, candidate and detailed manifests, source and parent files,
  and unresolved external acquisition leads.
- `review-packets/`: 777 original regular files, including the 2026-11-05
  manual-review handoff, blocked/failed attempts, raw artifacts, ZIPs,
  validation findings, and its checksum manifest.
- Both collections contain **zero symlinks** at the preservation commit.
  Their historical identities, attempted submissions, and negative evidence are
  preserved without treating them as independently qualified scientific results.

The cleanup branch retains `scientific-review/` (26 current hosted cases),
`supporting-records/` (per-case provenance and service records),
`test_files/`, `issues/`, the evaluation package, and tests. An archived
case does not become a current supported case merely because its bytes remain
recoverable.

## Recover an archived file

From a clone that has fetched the archive branch:

```sh
git fetch origin archive/packet-evidence-originals-20261119
git show 46ba5d14245dd686fc7b67e2f81b53d4763b7e96:source-packets/2026-11-19/file-detail-manifest.csv
git show 46ba5d14245dd686fc7b67e2f81b53d4763b7e96:review-packets/pdbj-2026-11-05/checksums.sha256
```

Use `git restore --source=46ba5d14245dd686fc7b67e2f81b53d4763b7e96 -- <path>` only when explicitly restoring an
artifact to a working tree; avoid reintroducing a whole historical directory
into the active corpus. The Git commit hash, rather than only a movable branch
name, is the stable provenance reference.

## Interpreting recorded paths

Existing `supporting-records/*/provenance.json` values named `source` or
`historical_repository_path` describe where bytes originated **at capture
time**. Some refer to the retired packet directories. Resolve such paths
against the archive commit, not against the active checkout. For current
26-case submitted inputs, use `scientific-review/cases/<case>/inputs/`.
Do not reinterpret a historical acquisition reference as a missing current
submission or silently change the original scientific provenance.

## Storage and qualification limitations

Moving files off the active branch reduces the checkout and source-tree noise;
it does **not** erase their Git objects from repository history or necessarily
reduce full-clone storage. A separate archival repository and an intentional
history migration would be required for true repository-size reclamation.

No local qualification suite, historical checksum verification, or hosted
submission was executed as part of this documentation change. The archive
retains historical checksum files as recorded; their completeness and the
scientific interpretation of historical conversions are separate checks.
