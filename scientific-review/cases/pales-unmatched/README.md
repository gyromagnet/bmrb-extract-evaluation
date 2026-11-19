# unmatched · PALES diagnostic

**Blocked · unmatched diagnostic**

RDC signs and values in Hz, alignment media, experimental weights and uncertainty.

The ubiquitin syntax specimen contradicts its own sequence at positions 5–7. Retrieved 1P7F corrects the experimental lead to GB3 in five media, but its archive is not native PALES and lacks a verified same-study shift/PALES bundle.

Verify exact construct, bond-vector names and medium before accepting couplings. Distinguish measured RDCs from back-calculations.

## Hosted diagnostic scope

Intentional mismatch test. The table declares ubiquitin but has contradictory measured-row residue labels. The 1D3Z/5387 companions are the ubiquitin reference for this negative test.

## Submitted inputs

| Input | Selector | Role |
| --- | --- | --- |
| [`1D3Z.cif`](inputs/1D3Z.cif) | `co-cif` | coordinates |
| [`bmr5387_3.str`](inputs/bmr5387_3.str) | `nm-shi` | assigned_chemical_shifts |
| [`ubiquitin_rdc.tbl`](inputs/ubiquitin_rdc.tbl) | `nm-res-dyn` | restraints_or_prediction |

## Source provenance

[File origins, archive members, transformations and SHA-256 hashes](../../supporting-records/pales-unmatched/provenance.json). The [source corpus](../../../source-packets/2026-11-19/) retains original acquisition evidence.

## Hosted conversion results

| Service | Conversion ID | Execution | Output capture | Record |
| --- | --- | --- | --- | --- |
| PDBj | 8000340 | conversion_completed | downloaded | [log](pdbj-conversion.jsonl) |
| BMRB | 8900044 | conversion_failed | unavailable | [log](bmrb-conversion.jsonl) |

**BMRB server error:** `++ERROR - Read chemical component dictionary failed.` ([original log](outputs/bmrb/C_8900044/diagnostics/log-convert_model.json)).
[Captured outputs](outputs/) · [Full server feedback and warnings](../../supporting-records/pales-unmatched/feedback.json).

Conversion completion is not a scientific equivalence verdict. No local validation results are included.
