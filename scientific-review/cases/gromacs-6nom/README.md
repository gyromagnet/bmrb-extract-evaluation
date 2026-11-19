# 6NOM/30561 · GROMACS

**Partial · derivative control**

GROMACS 1-based atom order, low/up1/up2 in nm and precision-loss regression.

Original topol.top, all ITP includes and producer atom mapping are unavailable. Historical output rounded Å bounds. The generated map is a derivative.

Compare bounds with the AMBER derivative using exact factor 10. Check averaging identity, upper plateau and weights separately.

## Submitted inputs

| Input | Selector | Role |
| --- | --- | --- |
| [`6NOM.cif`](inputs/6NOM.cif) | `co-cif` | coordinates |
| [`bmr30561_3-without-peaks.str`](inputs/bmr30561_3-without-peaks.str) | `nm-shi` | assigned_chemical_shifts |
| [`6nom-atom-map.top`](inputs/6nom-atom-map.top) | `nm-aux-gro` | auxiliary_assignment_or_topology |
| [`6nom-study-distance-subset.itp`](inputs/6nom-study-distance-subset.itp) | `nm-res-gro` | restraints_or_prediction |

## Source provenance

[File origins, archive members, transformations and SHA-256 hashes](../../supporting-records/gromacs-6nom/provenance.json). The [source corpus](../../../source-packets/2026-11-19/) retains original acquisition evidence.

## Hosted conversion results

| Service | Conversion ID | Execution | Output capture | Record |
| --- | --- | --- | --- | --- |
| PDBj | 8000323 | conversion_completed | downloaded | [log](pdbj-conversion.jsonl) |
| BMRB | 8900031 | conversion_failed | unavailable | [log](bmrb-conversion.jsonl) |

**BMRB server error:** `++ERROR - Read chemical component dictionary failed.` ([original log](outputs/bmrb/C_8900031/diagnostics/log-convert_model.json)).
[Captured outputs](outputs/) · [Full server feedback and warnings](../../supporting-records/gromacs-6nom/feedback.json).

Conversion completion is not a scientific equivalence verdict. No local validation results are included.
