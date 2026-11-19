# Methyl author atom labels discarded

**Classification:** confirmed historical converter defect; repaired in local v16 fork.

Canonicalization of matched 2L9R shifts discarded 58 supplied author atom labels, such as source HG22 with author HG21.

## Minimal reproduction / evidence replay

```sh
python issues/reproduce.py methyl-author-label-loss
```

**Expected:** Source replay identifies exactly 58 nonidentical Atom_ID/Auth_atom_ID pairs. Optional --output checks preservation by observation ID.

**Limits:** The pre-fix converter output is not retained in this checkout. The optional comparison assumes stable source observation IDs; the locally repaired v16 image is documented separately.

**Source:** [docs/MATCHED_CNS_BASELINE.md](../../docs/MATCHED_CNS_BASELINE.md).
