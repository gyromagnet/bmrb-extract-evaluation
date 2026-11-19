# Missing parent-list identities

**Classification:** historical local fork fix.

Locally qualified converter output omitted required parent-list identities.

## Minimal reproduction / evidence replay

```sh
python issues/reproduce.py missing-parent-list-identities
```

**Expected:** Each chemical-shift observation references an existing parent list.

**Limits:** The source fixture contains parent-list IDs; it does not reproduce the old failure.

**Source:** [STATUS.md](../../STATUS.md).
