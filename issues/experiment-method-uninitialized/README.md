# Experiment-method metadata not initialized

**Classification:** historical local fork fix.

Experiment-method initialization was absent in a locally tested converter workflow.

## Minimal reproduction / evidence replay

```sh
python issues/reproduce.py experiment-method-uninitialized
```

**Expected:** Experiment-method state is initialized before downstream operations read it.

**Limits:** No synthetic input has been invented to stand in for missing evidence.

**Source:** [STATUS.md](../../STATUS.md).
