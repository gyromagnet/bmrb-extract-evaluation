# 8SG2/31080 · NMRPipe peak

**Partial · native extract**

NMRPipe 375-row 3D table and five unparsed CYANA companion restraints.

Do not filter the companion UPL. Resolve its five historical parser findings or locate an independently matched cleaner companion.

Preserve VARS order, ppm positions and signed volumes. Compare the five failed historical companion restraint records with the intact source.

## Submitted inputs

| Input | Selector | Role |
| --- | --- | --- |
| [`8SG2.cif`](inputs/8SG2.cif) | `co-cif` | coordinates |
| [`bmr31080_3-without-peaks.str`](inputs/bmr31080_3-without-peaks.str) | `nm-shi` | assigned_chemical_shifts |
| [`8sg2-distance_H-bond.upl`](inputs/8sg2-distance_H-bond.upl) | `nm-res-cya` | restraints_or_prediction |
| [`8sg2-nmrpipe-peaks.tab`](inputs/8sg2-nmrpipe-peaks.tab) | `nm-pea-pip` | spectral_peak_list |

## Source provenance

[File origins, archive members, transformations and SHA-256 hashes](../../supporting-records/nmrpipe-8sg2/provenance.json). The [source corpus](../../../source-packets/2026-11-19/) retains original acquisition evidence.

## Hosted conversion results

| Service | Conversion ID | Execution | Output capture | Record |
| --- | --- | --- | --- | --- |
| PDBj | 8000326 | conversion_completed | downloaded | [log](pdbj-conversion.jsonl) |
| BMRB | 8900027 | conversion_failed | unavailable | [log](bmrb-conversion.jsonl) |

**BMRB server error:** `++ERROR - Read chemical component dictionary failed.` ([original log](outputs/bmrb/C_8900027/diagnostics/log-convert_model.json)).
[Captured outputs](outputs/) · [Full server feedback and warnings](../../supporting-records/nmrpipe-8sg2/feedback.json).

Conversion completion is not a scientific equivalence verdict. No local validation results are included.
