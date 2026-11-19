# 6SVC/34432 · XEASY peak

**Partial · native producer**

XEASY 3D axis order, positions in ppm, signed volumes, assignments and PROT map.

Pending exact atom/assignment and restraint checks.

Resolve assignment form atom.residue and preserve signed volume, axis identity and the assignment index semantics. Compare to the SPARKY derivatives only on shared fields.

## Submitted inputs

| Input | Selector | Role |
| --- | --- | --- |
| [`6SVC.cif`](inputs/6SVC.cif) | `co-cif` | coordinates |
| [`bmr34432_3.str`](inputs/bmr34432_3.str) | `nm-shi` | assigned_chemical_shifts |
| [`ARTINA_strong.prot`](inputs/ARTINA_strong.prot) | `nm-aux-xea` | auxiliary_assignment_or_topology |
| [`4_bundleShort.upl`](inputs/4_bundleShort.upl) | `nm-res-cya` | restraints_or_prediction |
| [`C13NOESY_assigned.peaks`](inputs/C13NOESY_assigned.peaks) | `nm-pea-xea` | spectral_peak_list |

## Source provenance

[File origins, archive members, transformations and SHA-256 hashes](../../supporting-records/xeasy-6svc/provenance.json). The [source corpus](../../../source-packets/2026-11-19/) retains original acquisition evidence.

## Hosted conversion results

| Service | Conversion ID | Execution | Output capture | Record |
| --- | --- | --- | --- | --- |
| PDBj | 8000318 | conversion_completed | downloaded | [log](pdbj-conversion.jsonl) |
| BMRB | 8900022 | conversion_failed | unavailable | [log](bmrb-conversion.jsonl) |

**BMRB server error:** `++ERROR - Read chemical component dictionary failed.` ([original log](outputs/bmrb/C_8900022/diagnostics/log-convert_model.json)).
[Captured outputs](outputs/) · [Full server feedback and warnings](../../supporting-records/xeasy-6svc/feedback.json).

Conversion completion is not a scientific equivalence verdict. No local validation results are included.
