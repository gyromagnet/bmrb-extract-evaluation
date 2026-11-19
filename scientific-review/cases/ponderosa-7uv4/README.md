# 7UV4/31016 · PONDEROSA peak

**Partial · native extract**

PONDEROSA 3D axis order, numeric precision, assignments and signed volume.

Separate peak ingest is isolated. Review assignments and XPLOR companion wildcard names and bounds.

Verify CHh axis order and atom identities. This spectrum differs from the aromatic NMRView spectrum.

## Submitted inputs

| Input | Selector | Role |
| --- | --- | --- |
| [`7uv4.cif`](inputs/7uv4.cif) | `co-cif` | coordinates |
| [`bmr31016_3-without-peaks.str`](inputs/bmr31016_3-without-peaks.str) | `nm-shi` | assigned_chemical_shifts |
| [`noe.tbl`](inputs/noe.tbl) | `nm-res-xpl` | restraints_or_prediction |
| [`spectral_peak_list_8.txt`](inputs/spectral_peak_list_8.txt) | `nm-pea-pon` | spectral_peak_list |

## Source provenance

[File origins, archive members, transformations and SHA-256 hashes](../../supporting-records/ponderosa-7uv4/provenance.json). The [source corpus](../../../source-packets/2026-11-19/) retains original acquisition evidence.

## Hosted conversion results

| Service | Conversion ID | Execution | Output capture | Record |
| --- | --- | --- | --- | --- |
| PDBj | 8000324 | conversion_completed | downloaded | [log](pdbj-conversion.jsonl) |
| BMRB | 8900026 | conversion_failed | unavailable | [log](bmrb-conversion.jsonl) |

**BMRB server error:** `++ERROR - Read chemical component dictionary failed.` ([original log](outputs/bmrb/C_8900026/diagnostics/log-convert_model.json)).
[Captured outputs](outputs/) · [Full server feedback and warnings](../../supporting-records/ponderosa-7uv4/feedback.json).

Conversion completion is not a scientific equivalence verdict. No local validation results are included.
