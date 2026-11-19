# Sequence aligned against the wrong sequence

**Classification:** historical local fork fix.

A local converter workflow self-aligned an incorrect sequence.

## Minimal reproduction / evidence replay

```sh
python issues/reproduce.py wrong-sequence-self-alignment
```

**Expected:** Source and coordinate sequences align against the intended distinct entities.

**Limits:** Minimization requires the erroneous sequence-selection branch.

**Source:** [STATUS.md](../../STATUS.md).
