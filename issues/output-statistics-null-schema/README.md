# Unavailable output statistics rejected by schema

**Classification:** historical local fork and backend fix.

A report schema rejected unavailable output-statistics metadata; converter and backend schemas were synchronized.

## Minimal reproduction / evidence replay

```sh
python issues/reproduce.py output-statistics-null-schema
```

**Expected:** Missing or unavailable statistics remain representable without rejecting the report.

**Limits:** This is distinct from loss of scientific observations.

**Source:** [STATUS.md](../../STATUS.md).
