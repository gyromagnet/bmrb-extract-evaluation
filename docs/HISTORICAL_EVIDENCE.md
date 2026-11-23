# Historical experiment records retained outside the active tree

The active review collection is `scientific-review/` (26 November 19 paired PDBj/BMRB production cases). Older experiment records have distinct scientific and deployment conditions and must not be silently merged into the current corpus.

The complete pre-cleanup Git tree is pinned on branch `archive/review-evidence-before-cleanup-20261123` at commit `ee0e5b56dc0f32e4b090df61a0e348f4edc8402b`. Its object identity is stable and the branch must not be deleted while referenced as the evidence archive.

| Archived path | Contents and reason for archival |
| --- | --- |
| `review-packets/pdbj-2026-11-05/` | 15 earlier downloaded PDBj reviewer pairs, blocked attempts, reports, validation findings, source extracts and original ZIPs. These are *distinct historical runs*, not duplicates of the November 19 records. |
| `source-packets/2026-11-19/` | 27 acquisition-candidate folders, source files, leads and acquisition manifests. Unique original bytes have also been migrated into `test_files/original_sources/2026-11-19/`; the original full inventory and old file paths remain in the archive. |
| `p0_suite/` | Retired Playwright/P0 runner, candidate-packet builders, and original staging manifests |
| `p0_scientific_review_runner.zip` and `complete_verified_packets.py` | Obsolete packaged runner and duplicated historical helper |

To inspect a historical file from a checkout:

```sh
git show archive/review-evidence-before-cleanup-20261123:review-packets/README.md
git ls-tree -r --name-only archive/review-evidence-before-cleanup-20261123 -- review-packets/
```

The archive branch preserves original bytes without requiring them in every current checkout. This is **archival retention**, not reproducible regeneration of historical hosted sessions. Source acquisition provenance retained in the active tree is described in `supporting-records/acquisition-20261119/README.md`.

Do not interpret a historical completion flag, API status, or locally generated validation result as independent proof of scientific accuracy. The original session identities, hashes and output artifacts remain the evidence for each claim.
