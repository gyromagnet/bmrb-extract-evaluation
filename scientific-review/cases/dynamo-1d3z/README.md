# 1D3Z/5387 · DYNAMO

**Partial · native producer**

DYNAMO D_LO/D_HI, ambiguity, nomenclature and grouping.

The 76-residue sequence is consistent. The STAR lacks explicit reciprocal links and chain identifiers for the strict check. Reconcile historical atom-name findings before upload.

Reconcile atom names and group counts, and distinguish same-residue anchor selections from repeated restraints.

## Submitted inputs

| Input | Selector | Role |
| --- | --- | --- |
| [`1D3Z.cif`](inputs/1D3Z.cif) | `co-cif` | coordinates |
| [`bmr5387_3.str`](inputs/bmr5387_3.str) | `nm-shi` | assigned_chemical_shifts |
| [`noes.tab`](inputs/noes.tab) | `nm-res-dyn` | restraints_or_prediction |

## Source provenance

[File origins, archive members, transformations and SHA-256 hashes](../../supporting-records/dynamo-1d3z/provenance.json). The [source corpus](../../../source-packets/2026-11-19/) retains original acquisition evidence.

## Hosted conversion results

| Service | Conversion ID | Execution | Output capture | Record |
| --- | --- | --- | --- | --- |
| PDBj | 8000333 | conversion_completed | downloaded | [log](pdbj-conversion.jsonl) |
| BMRB | 8900039 | conversion_failed | unavailable | [log](bmrb-conversion.jsonl) |

**BMRB server error:** `++ERROR - Read chemical component dictionary failed.` ([original log](outputs/bmrb/C_8900039/diagnostics/log-convert_model.json)).
[Captured outputs](outputs/) · [Full server feedback and warnings](../../supporting-records/dynamo-1d3z/feedback.json).

Conversion completion is not a scientific equivalence verdict. No local validation results are included.
