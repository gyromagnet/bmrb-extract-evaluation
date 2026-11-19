# 2N7H/25334 · ARIA restraint XML

**Partial · native extract**

ARIA restraint XML grouping and bounds.

Coordinate-to-STAR sequence and shift atom identities agree. Resolve the missing reverse PDB reference and audit native contribution identities and source context.

Account for each restraint contribution, ambiguous assignment and source bound.

## Submitted inputs

| Input | Selector | Role |
| --- | --- | --- |
| [`2N7H.cif`](inputs/2N7H.cif) | `co-cif` | coordinates |
| [`bmr25334_3.str`](inputs/bmr25334_3.str) | `nm-shi` | assigned_chemical_shifts |
| [`archived-native.xml`](inputs/archived-native.xml) | `nm-res-arx` | restraints_or_prediction |

## Source provenance

[File origins, archive members, transformations and SHA-256 hashes](../../supporting-records/aria-restraint-xml-2n7h/provenance.json). The [source corpus](../../../source-packets/2026-11-19/) retains original acquisition evidence.

## Hosted conversion results

| Service | Conversion ID | Execution | Output capture | Record |
| --- | --- | --- | --- | --- |
| PDBj | 8000332 | conversion_completed | downloaded | [log](pdbj-conversion.jsonl) |
| BMRB | 8900032 | conversion_failed | unavailable | [log](bmrb-conversion.jsonl) |

**BMRB server error:** `++ERROR - Read chemical component dictionary failed.` ([original log](outputs/bmrb/C_8900032/diagnostics/log-convert_model.json)).
[Captured outputs](outputs/) · [Full server feedback and warnings](../../supporting-records/aria-restraint-xml-2n7h/feedback.json).

Conversion completion is not a scientific equivalence verdict. No local validation results are included.
