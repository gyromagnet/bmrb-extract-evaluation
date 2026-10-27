# External evaluation corpus

The backend **does not own or vendor** scientific test-corpus data. All
fixtures, source provenance and intended-positive/negative annotations live in
the adjacent `bmrb-extract-evaluation` checkout.

## Local layout

```text
~/code/
  bmrb_extract_backend/
  bmrb-extract-evaluation/
    test_files/
      scraped/manifest.tsv
      scraped/sources.tsv
      synthetic/positive/manifest.tsv
      synthetic/negative/manifest.tsv
```

By default, the backend resolves the evaluation checkout as the sibling of its
repository root, regardless of the current working directory. Override it when
using nonadjacent worktrees:

```sh
export BMRB_EXTRACT_EVALUATION_ROOT=/path/to/bmrb-extract-evaluation
```

Set the variable to the *repository root*, which contains `test_files/`.
There are **no implicit downloads, git clones or fallback vendored fixtures**.
Missing manifests or files are errors. Manifests contain paths relative to
their respective fixture group directories. The backend reads all three
manifests; `sources.tsv` is provenance metadata, not a fixture.

Run this from `bmrb_extract_backend` to verify the external inventory:

```sh
just corpus-inventory
just corpus-evidence test_files/synthetic/positive/chemical_shifts/nmr_star/assigned_shifts.str
```

The normal unit-test and integration-test suite remains in `tests/test_*.py`.
Only the duplicated source corpus previously committed under
`tests/fixtures/nmr_formats/` was removed.

## Historical case IDs

Earlier conversion reports use backend case IDs. Those remain stable for
comparability with earlier results, while reading bytes exclusively from the
evaluation checkout:

| Internal case ID | Authoritative location under `test_files/` |
| --- | --- |
| `real/restraints/cyana/hbond.upl` | `scraped/restraints/cyana/hbond.upl` |
| `chemical_shifts/nmr_star/assigned_shifts.str` | `synthetic/positive/chemical_shifts/nmr_star/assigned_shifts.str` |
| `negative/truncated_nef.nef` | `synthetic/negative/unified/nef/truncated_nef.nef` |

Negative IDs resolve by unique basename within the negative fixture group;
duplicate basenames produce an error rather than selecting an arbitrary input.
The single-file evidence CLI accepts paths in the evaluation layout and records
the requested path alongside the historical case ID and SHA-256.

Do not commit copied scientific fixtures to the backend to repair a missing
checkout. Update source fixtures or manifests in `bmrb-extract-evaluation`,
then use this harness to collect new evidence against that revision. Capture
both repository commit IDs for reproducibility whenever possible.
