# Translation report path discarded

**Classification:** historical local fork fix.

The converter did not retain the translation report path in a locally tested workflow.

## Minimal reproduction / evidence replay

```sh
python issues/reproduce.py lost-translation-report-path
```

**Expected:** The translation report path survives into the resulting diagnostics.

**Limits:** The repository documents the fix but not a minimal standalone trigger.

**Source:** [STATUS.md](../../STATUS.md).
