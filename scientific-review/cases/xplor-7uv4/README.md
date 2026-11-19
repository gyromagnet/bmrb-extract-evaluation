# 7UV4/31016 · XPLOR-NIH

**Partial · native extract**

XPLOR wildcard selections, ambiguous group boundaries and target-minus/plus in Å.

Document wildcard and pseudoatom expansion before submission. The current bounded CNS parser cannot interpret the native wildcard dialect.

Check wildcard atoms against the producer convention and account for every assign group and distance interval.

## Submitted inputs

| Input | Selector | Role |
| --- | --- | --- |
| [`7uv4.cif`](inputs/7uv4.cif) | `co-cif` | coordinates |
| [`bmr31016_3-without-peaks.str`](inputs/bmr31016_3-without-peaks.str) | `nm-shi` | assigned_chemical_shifts |
| [`noe.tbl`](inputs/noe.tbl) | `nm-res-xpl` | restraints_or_prediction |

## Source provenance

[File origins, archive members, transformations and SHA-256 hashes](../../supporting-records/xplor-7uv4/provenance.json). The [source corpus](../../../source-packets/2026-11-19/) retains original acquisition evidence.

## Hosted conversion results

| Service | Conversion ID | Execution | Output capture | Record |
| --- | --- | --- | --- | --- |
| PDBj | 8000320 | conversion_completed | downloaded | [log](pdbj-conversion.jsonl) |
| BMRB | 8900024 | conversion_failed | unavailable | [log](bmrb-conversion.jsonl) |

**BMRB server error:** `++ERROR - Read chemical component dictionary failed.` ([original log](outputs/bmrb/C_8900024/diagnostics/log-convert_model.json)).
[Captured outputs](outputs/) · [Full server feedback and warnings](../../supporting-records/xplor-7uv4/feedback.json).

Conversion completion is not a scientific equivalence verdict. No local validation results are included.
