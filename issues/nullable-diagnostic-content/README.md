# Nullable diagnostic content rejected

**Classification:** historical local fork fix.

A diagnostic/report schema rejected nullable or unknown fields encountered during conversion.

## Minimal reproduction / evidence replay

```sh
python issues/reproduce.py nullable-diagnostic-content
```

**Expected:** Unavailable optional diagnostic content remains representable without schema failure.

**Limits:** Inventing a null payload would not establish the historical failure.

**Source:** [STATUS.md](../../STATUS.md).
