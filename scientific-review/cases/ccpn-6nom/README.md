# 6NOM/30561 · CCPN peak

**Partial · native extract**

CCPN positions and volumes, None heights, stereochemical assignment labels and XPLOR weight.

Separate peak ingest is isolated. Review CCPN stereochemical aliases and weighted XPLOR companion semantics.

Preserve None as missing, resolve Haa/Hab semantics, and trace assignments and selected NOEs to the archived native source.

## Submitted inputs

| Input | Selector | Role |
| --- | --- | --- |
| [`6NOM.cif`](inputs/6NOM.cif) | `co-cif` | coordinates |
| [`bmr30561_3-without-peaks.str`](inputs/bmr30561_3-without-peaks.str) | `nm-shi` | assigned_chemical_shifts |
| [`6nom-unambig.tbl`](inputs/6nom-unambig.tbl) | `nm-res-xpl` | restraints_or_prediction |
| [`6nom-ccpn.txt`](inputs/6nom-ccpn.txt) | `nm-pea-ccp` | spectral_peak_list |

## Source provenance

[File origins, archive members, transformations and SHA-256 hashes](../../supporting-records/ccpn-6nom/provenance.json). The [source corpus](../../../source-packets/2026-11-19/) retains original acquisition evidence.

## Hosted conversion results

| Service | Conversion ID | Execution | Output capture | Record |
| --- | --- | --- | --- | --- |
| PDBj | 8000334 | conversion_completed | downloaded | [log](pdbj-conversion.jsonl) |
| BMRB | 8900028 | conversion_failed | unavailable | [log](bmrb-conversion.jsonl) |

**BMRB server error:** `++ERROR - Read chemical component dictionary failed.` ([original log](outputs/bmrb/C_8900028/diagnostics/log-convert_model.json)).
[Captured outputs](outputs/) · [Full server feedback and warnings](../../supporting-records/ccpn-6nom/feedback.json).

Conversion completion is not a scientific equivalence verdict. No local validation results are included.
