# Evidence preserved outside the active checkout

Bulk hosted captures and superseded review/acquisition campaigns are stored in Git history with pinned full commit identities, not in the routine scientific qualification checkout.

| Collection | Pinned commit | Preserved contents |
| --- | --- | --- |
| Current 26-case hosted dossier, before lean cleanup | `3840fd7bac8489d31f57210ee8022080c179ca2f` | Every submitted input, 53 hosted attempt manifests, downloaded ZIPs, extracted model/STAR/NEF output, reports, diagnostics, partial captures, P0 runner files, and superseded standalone examples |
| Earlier acquisition and manual-review packet trees | `46ba5d14245dd686fc7b67e2f81b53d4763b7e96` | 185 source-packet originals and 777 manual-review originals, all ordinary files |

The first snapshot has the branch [`archive/pre-lean-corpus-20261119`](https://github.com/gyromagnet/bmrb-extract-evaluation/tree/archive/pre-lean-corpus-20261119). The earlier collection is at [`archive/packet-evidence-originals-20261119`](https://github.com/gyromagnet/bmrb-extract-evaluation/tree/archive/packet-evidence-originals-20261119). Pinned commit hashes are authoritative even if branch names subsequently move.

## Case identity and recoverability

Every current `scientific-review/cases/<case>/manifest.json` records the original full repository path, byte count, original Git blob SHA-1, and archive identity for all recorded inputs and outputs. The case's `records/submission.json` holds original submitted input SHA-256s, and `records/attempts/<service>/<conversion-id>.json` retains SHA-256s of captured output and diagnostic objects. `records/provenance.json` and `records/feedback.json` preserve historical source and service context. Original conversion JSONL files remain in the active case directory.

Original files are accessible in the pinned Git tree. For example:

```sh
git show 3840fd7bac8489d31f57210ee8022080c179ca2f:scientific-review/cases/nef-1pqx/inputs/1pqx.nef
git show 3840fd7bac8489d31f57210ee8022080c179ca2f:scientific-review/cases/amber-6nom/outputs/pdbj/C_8000321/manifest.json
git show 46ba5d14245dd686fc7b67e2f81b53d4763b7e96:source-packets/2026-11-19/file-detail-manifest.csv
```

A checkout with archived Git objects can independently verify every indexed original file, its exact archived path, byte count, and recorded SHA-256 with `just archive-verify`. This is a read-only, network-free check distinct from scientific qualification. If the pinned commit's objects are absent from a shallow clone, the archive branch/history must be fetched first.

Some provenance JSON fields still name historical `source-packets/` and `review-packets/` paths. These are provenance at capture time, and resolve against the earlier archive, not against the current checkout.

## Limits

Preserving archived Git commits retains the original evidence and attempt identities but does not move it into an independent, externally administered artifact store. It reduces the active working tree, **not** full Git object history or necessarily full-clone size. Neither a copied SHA-256, a Git commit, nor a hosted conversion-completed status establishes scientific correctness. Local build, test, and archive integrity gates must be executed before a release or merge decision.
