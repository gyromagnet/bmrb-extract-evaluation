# 6SVC/34432 · CYANA

**Partial · native producer**

CYANA upper bounds in Å, residue identity, atom naming and NOE provenance annotations.

Pending exact atom and group review.

Compare the restraint without peaks to the XEASY workflow with the same restraint bytes. Check bound precision and endpoint identity.

## Submitted inputs

| Input | Selector | Role |
| --- | --- | --- |
| [`6SVC.cif`](inputs/6SVC.cif) | `co-cif` | coordinates |
| [`bmr34432_3.str`](inputs/bmr34432_3.str) | `nm-shi` | assigned_chemical_shifts |
| [`4_bundleShort.upl`](inputs/4_bundleShort.upl) | `nm-res-cya` | restraints_or_prediction |

## Source provenance

[File origins, archive members, transformations and SHA-256 hashes](../../supporting-records/cyana-6svc/provenance.json). The [source corpus](../../../source-packets/2026-11-19/) retains original acquisition evidence.

## Hosted conversion results

| Service | Conversion ID | Execution | Output capture | Record |
| --- | --- | --- | --- | --- |
| PDBj | 8000316 | conversion_completed | downloaded | [log](pdbj-conversion.jsonl) |
| BMRB | 8900021 | conversion_failed | unavailable | [log](bmrb-conversion.jsonl) |

**BMRB server error:** `++ERROR - Read chemical component dictionary failed.` ([original log](outputs/bmrb/C_8900021/diagnostics/log-convert_model.json)).
[Captured outputs](outputs/) · [Full server feedback and warnings](../../supporting-records/cyana-6svc/feedback.json).

Conversion completion is not a scientific equivalence verdict. No local validation results are included.
