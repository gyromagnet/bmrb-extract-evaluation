# PIPP peak assignment mapping conflicts

**Classification:** observed warnings; not confirmed parser bug.

PDBj 5JYT conversion 8000338 ran the PIPP reader but logged many conflicting peak assignments that could not be mapped to coordinates.

## Minimal reproduction / evidence replay

```sh
python issues/reproduce.py pipp-peak-mapping
```

**Expected:** Replay finds PIPP assignment conflicts in the actual conversion log.

**Limits:** The earlier suggestion that native PIPP parsing was absent was inaccurate: this conversion demonstrably invoked the PIPP reader. Mapping conflicts could reflect input, atom nomenclature, or converter behavior.

**Source:** [scientific-review/cases/pipp-30091/README.md](../../scientific-review/cases/pipp-30091/README.md).
