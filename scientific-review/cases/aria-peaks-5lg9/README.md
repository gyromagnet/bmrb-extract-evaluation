# 5LG9/34022 · ARIA peak XML

**Blocked · native extract**

Native ARIA spectrum XML, shifts, volume, intensity and assignment alternatives.

The XML extraction and original archive are verified, and 1,925 shift atoms map exactly with the current CIF. The archive contains peak XML and no usable restraint companion. The second XML payload is damaged. Obtain the original paired spectrum and signed-off same-study restraints.

Trace parsed peaks to XML peak IDs and verify assignment alternatives, undefined values and errors.

## Submitted inputs

| Input | Selector | Role |
| --- | --- | --- |
| [`5LG9.cif`](inputs/5LG9.cif) | `co-cif` | coordinates |
| [`bmr34022_3.str`](inputs/bmr34022_3.str) | `nm-shi` | assigned_chemical_shifts |
| [`1_nnoesy_xpk.xml`](inputs/1_nnoesy_xpk.xml) | `nm-pea-ari` | spectral_peak_list |

## Source provenance

[File origins, archive members, transformations and SHA-256 hashes](../../supporting-records/aria-peaks-5lg9/provenance.json). The [source corpus](../../../source-packets/2026-11-19/) retains original acquisition evidence.

## Hosted conversion results

| Service | Conversion ID | Execution | Output capture | Record |
| --- | --- | --- | --- | --- |
| PDBj | 8000337 | conversion_completed | partially_downloaded | [log](pdbj-conversion.jsonl) |
| BMRB | 8900034 | conversion_failed | unavailable | [log](bmrb-conversion.jsonl) |

**BMRB server error:** `++ERROR - Read chemical component dictionary failed.` ([original log](outputs/bmrb/C_8900034/diagnostics/log-convert_model.json)).
[Captured outputs](outputs/) · [Full server feedback and warnings](../../supporting-records/aria-peaks-5lg9/feedback.json).

Conversion completion is not a scientific equivalence verdict. No local validation results are included.
