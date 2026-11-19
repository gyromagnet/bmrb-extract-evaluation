# Optional assembly annotation columns assumed present

**Classification:** historical local fork fix.

Converter annotation accessed optional assembly fields that were absent.

## Minimal reproduction / evidence replay

```sh
python issues/reproduce.py optional-assembly-columns
```

**Expected:** Absent optional assembly fields do not cause validation or annotation failure.

**Limits:** The NEF source does not directly expose the generated intermediate table.

**Source:** [STATUS.md](../../STATUS.md).
