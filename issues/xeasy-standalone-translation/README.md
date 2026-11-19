# Standalone XEASY translator failure

**Classification:** historical local fork fix.

The standalone XEASY translator failed in a local fork qualification workflow.

## Minimal reproduction / evidence replay

```sh
python issues/reproduce.py xeasy-standalone-translation
```

**Expected:** Standalone XEASY conversion produces structured output and a translation report.

**Limits:** The positive XEASY peak list is a candidate input, not a verified trigger.

**Source:** [STATUS.md](../../STATUS.md).
