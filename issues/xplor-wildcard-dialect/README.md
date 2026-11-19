# XPLOR-NIH wildcard atom selections

**Classification:** unqualified compatibility, not confirmed defect.

Native 7UV4 XPLOR restraints contain atom selections such as HD2* and HA*; compatibility with the bounded CNS parser profile is not established.

## Minimal reproduction / evidence replay

```sh
python issues/reproduce.py xplor-wildcard-dialect
```

**Expected:** Replay identifies native wildcard syntax in the actual submitted input.

**Limits:** A wildcard is not itself a malformed restraint. No parser failure or incorrect scientific result has been isolated to a minimal record.

**Source:** [scientific-review/SOURCES.md](../../scientific-review/SOURCES.md).
