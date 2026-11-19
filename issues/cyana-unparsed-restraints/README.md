# Five CYANA restraints fail conversion

**Classification:** observed error; exact triggering records unknown.

The PDBj 8SG2 conversion 8000326 reports five unparsed restraints in 8sg2-distance_H-bond.upl and an Error validation status.

## Minimal reproduction / evidence replay

```sh
python issues/reproduce.py cyana-unparsed-restraints
```

**Expected:** Replay finds the exact five-restraint error in the captured report.

**Limits:** The service does not identify the five source rows. No genuine five-row minimal triggering input has been isolated; syntax validity versus parser support is unresolved.

**Source:** [scientific-review/cases/nmrpipe-8sg2/README.md](../../scientific-review/cases/nmrpipe-8sg2/README.md).
