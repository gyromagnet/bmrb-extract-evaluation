# Generated links to absent metadata frames

**Classification:** confirmed historical converter defect; repaired in local v10 fork.

Annotation generated chemical-shift references to sample-condition or reference frames that did not exist.

## Minimal reproduction / evidence replay

```sh
python issues/reproduce.py dangling-shift-metadata-links
```

**Expected:** No output reference may point to an absent saveframe; unknown calibration and conditions must remain missing.

**Limits:** The present STAR qualification fixture is a regression starting point, not an independently verified minimal trigger.

**Source:** [docs/SHIFT_CORE_QUALIFICATION.md](../../docs/SHIFT_CORE_QUALIFICATION.md).
