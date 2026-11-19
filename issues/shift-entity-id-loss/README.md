# Chemical-shift Entity_ID becomes missing

**Classification:** observed historical identifier loss; output bytes external.

PDBj 8000222 and BMRB-development 8900013 each retained six chemical-shift observations but changed all source Entity_ID values from 1 to '.' in downloaded NMR-STAR.

## Minimal reproduction / evidence replay

```sh
python issues/reproduce.py shift-entity-id-loss
```

**Expected:** A supplied original hosted output has six rows whose Entity_ID is '.' rather than 1.

**Limits:** The six-row repository fixture is a later corrected control, not byte-identical to the historical hosted input. Original downloaded outputs are not checked into this repository; the default replay cannot independently reproduce the transformation.

**Source:** [docs/HOSTED_DOWNLOAD_FINDINGS_20261105.md](../../docs/HOSTED_DOWNLOAD_FINDINGS_20261105.md).
