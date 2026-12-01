# 6NOM/30561 · CCPN peak

Native CCPN peak positions, volumes, nullable heights and stereochemical assignment labels, with a weighted XPLOR companion.

**Evidence limits:** Peak ingestion is isolated from the shift companion. The meaning of `None`, Haa/Hab stereochemical aliases, and selected NOE and weight mappings remain scientifically unqualified.

## Submitted inputs

| Input | Selector | Role |
| --- | --- | --- |
| [`6NOM.cif`](inputs/6NOM.cif) | `co-cif` | coordinates |
| [`bmr30561_3-without-peaks.str`](inputs/bmr30561_3-without-peaks.str) | `nm-shi` | assigned_chemical_shifts |
| [`6nom-unambig.tbl`](inputs/6nom-unambig.tbl) | `nm-res-xpl` | restraints_or_prediction |
| [`6nom-ccpn.txt`](inputs/6nom-ccpn.txt) | `nm-pea-ccp` | spectral_peak_list |

## Hosted results

| Service | Conversion ID | Execution | Retrieval | Record |
| --- | --- | --- | --- | --- |
| PDBj | 8000380 | conversion_completed | downloaded | [log](pdbj-conversion.jsonl) |
| BMRB | 8900093 | conversion_completed | downloaded | [log](bmrb-conversion.jsonl) |

[Source provenance](../../../supporting-records/ccpn-6nom/provenance.json) · [Captured service feedback](../../../supporting-records/ccpn-6nom/feedback.json) · [Hosted artifacts](outputs/)
