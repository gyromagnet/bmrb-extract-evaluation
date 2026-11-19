# NEF observations and restraints lost

**Classification:** observed hosted data loss.

PDBj conversion 8000317 retains the 91-residue NEF sequence but drops 954 shifts, 1,544 distance restraints and 178 dihedral restraints.

## Minimal reproduction / evidence replay

```sh
python issues/reproduce.py nef-content-loss
```

**Expected:** Input loops are nonempty; downloaded output has no chemical-shift, distance-restraint or dihedral-restraint loops.

**Limits:** This replays captured input/output bytes, not a fresh conversion. The 1PQX packet is the smallest verified reproducing bundle available here, not a delta-minimized NEF.

**Source:** [scientific-review/cases/nef-1pqx/README.md](../../scientific-review/cases/nef-1pqx/README.md).
