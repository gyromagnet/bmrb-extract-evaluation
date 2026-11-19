# Unstable ordering of extension STAR tags

**Classification:** historical reproducibility defect; locally mitigated.

PyNMRSTAR produced randomized ordering for tags absent from its schema, making output bytes nondeterministic.

## Minimal reproduction / evidence replay

```sh
python issues/reproduce.py extension-tag-ordering
```

**Expected:** Equivalent runs produce deterministic serialization without changing scientific facts.

**Limits:** The source alone does not trigger serializer ordering behavior.

**Source:** [docs/MATCHED_CNS_BASELINE.md](../../docs/MATCHED_CNS_BASELINE.md).
