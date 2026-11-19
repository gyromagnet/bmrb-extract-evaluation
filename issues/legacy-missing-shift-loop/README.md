# PDBj reports missing shifts from legacy fixture

**Classification:** historical discrepancy; invalid fixture; not confirmed upstream bug.

PDBj conversion 8000200 reported the required Atom_chem_shift loop missing; the original 4-row fixture used legacy unqualified saveframe metadata and lacked modern required links.

## Minimal reproduction / evidence replay

```sh
python issues/reproduce.py legacy-missing-shift-loop
```

**Expected:** Replay confirms four source rows and legacy saveframe metadata, not the server's internal conversion behavior.

**Limits:** The raw hosted output is unavailable. Modernized local fixtures no longer trigger the diagnostic; this is not a proven converter defect.

**Source:** [docs/findings/PDBJ-0001-atom-chem-shift-missing.md](../../docs/findings/PDBJ-0001-atom-chem-shift-missing.md).
