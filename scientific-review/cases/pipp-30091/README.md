# 5JYT/30091 · PIPP native peak

**Blocked · native extract**

KaiB PIPP 3D header, signed intensity, ambiguity and native peak IDs.

Original STAR, CIF and restraint MR are retained. The advertised selector is shared with NMRPipe. Confirm actual PIPP grammar support and complete the native assignment mapping.

Map PIPP assignment residue names and atom combinations to 5JYT, retaining author numbers and native spectrum metadata.

## Hosted diagnostic scope

PIPP shared-selector diagnostic. Deposited same-study companions and one native 3D peak table. The 5JYV CikA table uses its source-local numbering; all numbering and atom names are supplied as deposited.

## Submitted inputs

| Input | Selector | Role |
| --- | --- | --- |
| [`5JYT.cif`](inputs/5JYT.cif) | `co-cif` | coordinates |
| [`bmr30091_3-without-peaks.str`](inputs/bmr30091_3-without-peaks.str) | `nm-shi` | assigned_chemical_shifts |
| [`n15c13noe-square.tbl`](inputs/n15c13noe-square.tbl) | `nm-res-xpl` | restraints_or_prediction |
| [`c13noesy_v25.PCK`](inputs/c13noesy_v25.PCK) | `nm-pea-pip` | spectral_peak_list |

## Source provenance

[File origins, archive members, transformations and SHA-256 hashes](../../supporting-records/pipp-30091/provenance.json). The [source corpus](../../../source-packets/2026-11-19/) retains original acquisition evidence.

## Hosted conversion results

| Service | Conversion ID | Execution | Output capture | Record |
| --- | --- | --- | --- | --- |
| PDBj | 8000338 | conversion_completed | downloaded | [log](pdbj-conversion.jsonl) |
| BMRB | 8900042 | conversion_failed | unavailable | [log](bmrb-conversion.jsonl) |

**BMRB server error:** `++ERROR - Read chemical component dictionary failed.` ([original log](outputs/bmrb/C_8900042/diagnostics/log-convert_model.json)).
[Captured outputs](outputs/) · [Full server feedback and warnings](../../supporting-records/pipp-30091/feedback.json).

Conversion completion is not a scientific equivalence verdict. No local validation results are included.
