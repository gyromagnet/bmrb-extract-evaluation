# NEF-derived assembly missing optional Seq_ID

**Classification:** confirmed historical converter defect; repaired in local v10 fork.

Validation accessed absent Chem_comp_assembly.Seq_ID rather than canonical Comp_index_ID.

## Minimal reproduction / evidence replay

```sh
python issues/reproduce.py nef-missing-redundant-seq-id
```

**Expected:** NEF-derived tables without Seq_ID validate using Comp_index_ID.

**Limits:** The NEF fixture is a scoped positive control, not a proven delta-minimal trigger.

**Source:** [docs/SHIFT_CORE_QUALIFICATION.md](../../docs/SHIFT_CORE_QUALIFICATION.md).
