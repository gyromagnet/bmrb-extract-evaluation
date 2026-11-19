# Initial input diagnostics lost from final report

**Classification:** historical backend fix.

The backend previously risked losing initial-input diagnostics when retaining only final-stage reports.

## Minimal reproduction / evidence replay

```sh
python issues/reproduce.py initial-diagnostics-overwritten
```

**Expected:** Final reports retain initial-input and final-output findings with deduplication.

**Limits:** This concerns report aggregation, not scientific conversion itself.

**Source:** [STATUS.md](../../STATUS.md).
