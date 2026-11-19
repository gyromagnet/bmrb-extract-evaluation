# Required chemical-shift list emitted empty

**Classification:** historical local fork fix.

A converter workflow emitted or mishandled an empty required chemical-shift list.

## Minimal reproduction / evidence replay

```sh
python issues/reproduce.py empty-required-shift-list
```

**Expected:** Required shift lists contain observations or yield an explicit blocking diagnostic.

**Limits:** The six-shift positive fixture is a control, not a known trigger.

**Source:** [STATUS.md](../../STATUS.md).
