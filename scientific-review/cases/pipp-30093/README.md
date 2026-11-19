# 5JYV/30093 · PIPP native peak

**Blocked · native extract**

Two-entity PIPP 3D/4D spectra, isotope selection and independent CikA +612 / KaiB +200 author offsets.

All eight native tables and original STAR, CIF and MR are retained. Confirm actual PIPP grammar support and resolve spectrum-specific chain and atom notation before choosing upload files.

Assign each spectrum to its documented sample and isotope scheme. Validate intra- and intermolecular assignments with per-frame numbering; a single global offset is invalid.

## Hosted diagnostic scope

PIPP shared-selector diagnostic. Deposited same-study companions and one native 3D peak table. The 5JYV CikA table uses its source-local numbering; all numbering and atom names are supplied as deposited.

## Submitted inputs

| Input | Selector | Role |
| --- | --- | --- |
| [`5JYV.cif`](inputs/5JYV.cif) | `co-cif` | coordinates |
| [`bmr30093_3-without-peaks.str`](inputs/bmr30093_3-without-peaks.str) | `nm-shi` | assigned_chemical_shifts |
| [`n15noe-square_cika.tbl`](inputs/n15noe-square_cika.tbl) | `nm-res-xpl` | restraints_or_prediction |
| [`n15noesy_v8.PCK`](inputs/n15noesy_v8.PCK) | `nm-pea-pip` | spectral_peak_list |

## Source provenance

[File origins, archive members, transformations and SHA-256 hashes](../../supporting-records/pipp-30093/provenance.json). The [source corpus](../../../source-packets/2026-11-19/) retains original acquisition evidence.

## Hosted conversion results

| Service | Conversion ID | Execution | Output capture | Record |
| --- | --- | --- | --- | --- |
| PDBj | 8000339 | conversion_completed | downloaded | [log](pdbj-conversion.jsonl) |
| BMRB | 8900043 | conversion_failed | unavailable | [log](bmrb-conversion.jsonl) |

**BMRB server error:** `++ERROR - Read chemical component dictionary failed.` ([original log](outputs/bmrb/C_8900043/diagnostics/log-convert_model.json)).
[Captured outputs](outputs/) · [Full server feedback and warnings](../../supporting-records/pipp-30093/feedback.json).

Conversion completion is not a scientific equivalence verdict. No local validation results are included.
