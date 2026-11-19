# 6NOM/30561 · AMBER

**Partial · derivative control**

1-based AMBER atom indices and r1/r2/r3/r4 in Å with rk2/rk3.

Native AMBER restraint and exact prmtop or depositor atom-order map are unavailable. The generated topology and restraint subset only support a derivative control.

Verify indexed pairs against topology and compare r2/r3 with the GROMACS low/up1 after exact nm→Å conversion. Check force-function differences separately.

## Submitted inputs

| Input | Selector | Role |
| --- | --- | --- |
| [`6NOM.cif`](inputs/6NOM.cif) | `co-cif` | coordinates |
| [`bmr30561_3-without-peaks.str`](inputs/bmr30561_3-without-peaks.str) | `nm-shi` | assigned_chemical_shifts |
| [`6nom-amber14.prmtop`](inputs/6nom-amber14.prmtop) | `nm-aux-amb` | auxiliary_assignment_or_topology |
| [`6nom-study-distance-subset.RST`](inputs/6nom-study-distance-subset.RST) | `nm-res-amb` | restraints_or_prediction |

## Source provenance

[File origins, archive members, transformations and SHA-256 hashes](../../supporting-records/amber-6nom/provenance.json). The [source corpus](../../../source-packets/2026-11-19/) retains original acquisition evidence.

## Hosted conversion results

| Service | Conversion ID | Execution | Output capture | Record |
| --- | --- | --- | --- | --- |
| PDBj | 8000321 | conversion_completed | downloaded | [log](pdbj-conversion.jsonl) |
| BMRB | 8900029 | conversion_failed | unavailable | [log](bmrb-conversion.jsonl) |

**BMRB server error:** `++ERROR - Read chemical component dictionary failed.` ([original log](outputs/bmrb/C_8900029/diagnostics/log-convert_model.json)).
[Captured outputs](outputs/) · [Full server feedback and warnings](../../supporting-records/amber-6nom/feedback.json).

Conversion completion is not a scientific equivalence verdict. No local validation results are included.
