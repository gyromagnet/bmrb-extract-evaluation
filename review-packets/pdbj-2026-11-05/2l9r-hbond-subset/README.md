# 2L9R / BMRB 17484 — real-data hydrogen-bond subset

PDBj conversion **8000225**, target **onedep**.
Execution: completed; server validation: warning.
Scientific validity: **not reviewed**.

Explicitly a subset, not the complete original deposition. The original coordinate CIF is unchanged. The shift view excludes two RDC frames (91 observations) and their declaration, retaining 806 shifts. The 38 hydrogen-bond records are exactly lines 1856–1893 of the complete original restraint archive. Full original coordinates, STAR and MR archive plus provenance are included under reference-only/complete-originals. No numerical shift values or restraint bounds were changed.

## File pairing

`inputs/` contains the exact submitted files. `outputs/` contains the exact
PDBj-produced deposition files, PDF/JSON report, and original downloaded ZIP.
`reference-only/` contains unsubmitted supporting sources; do not count these
as converter inputs. `manifest.json` binds every uploaded file and output to
its SHA-256 and records endpoint, conversion ID, upload types, and versions.

## Validation findings

NMR warnings (including level 0 findings reported as remediated):
- Missing content: 1 finding(s), level 4.
- Unusual chemical shift: 2 finding(s), level 1.

Geometry tables:
- torsion: 51 finding(s).

See `validation-findings.json` for full rows and the PDBj PDF/JSON reports.

