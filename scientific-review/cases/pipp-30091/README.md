# 5JYT/30091 · PIPP native peak

Native KaiB PIPP 3D peak table with header fields, signed intensity, ambiguity and peak IDs.

**Evidence limits:** The original 5JYT STAR, CIF and restraint archive are retained, with 1,324 shifts mapping to the 106-residue construct. Native PIPP grammar support and complete assignment-group mapping remain unverified; the hosted diagnostic used the NMRPipe-shared selector.

## Submitted inputs

| Input | Selector | Role |
| --- | --- | --- |
| [`5JYT.cif`](https://github.com/gyromagnet/bmrb-extract-evaluation/blob/3840fd7bac8489d31f57210ee8022080c179ca2f/scientific-review/cases/pipp-30091/inputs/5JYT.cif) | `co-cif` | coordinates |
| [`bmr30091_3-without-peaks.str`](https://github.com/gyromagnet/bmrb-extract-evaluation/blob/3840fd7bac8489d31f57210ee8022080c179ca2f/scientific-review/cases/pipp-30091/inputs/bmr30091_3-without-peaks.str) | `nm-shi` | assigned_chemical_shifts |
| [`n15c13noe-square.tbl`](https://github.com/gyromagnet/bmrb-extract-evaluation/blob/3840fd7bac8489d31f57210ee8022080c179ca2f/scientific-review/cases/pipp-30091/inputs/n15c13noe-square.tbl) | `nm-res-xpl` | restraints_or_prediction |
| [`c13noesy_v25.PCK`](inputs/c13noesy_v25.PCK) | `nm-pea-pip` | spectral_peak_list |

## Hosted results

| Service | Conversion ID | Execution | Retrieval | Record |
| --- | --- | --- | --- | --- |
| PDBj | 8000338 | conversion_completed | downloaded | [log](pdbj-conversion.jsonl) |
| BMRB | 8900042 | conversion_failed | unavailable | [log](bmrb-conversion.jsonl) |

[Source provenance](records/provenance.json) · [Captured service feedback](records/feedback.json) · [Hosted artifacts](https://github.com/gyromagnet/bmrb-extract-evaluation/tree/3840fd7bac8489d31f57210ee8022080c179ca2f/scientific-review/cases/pipp-30091/outputs)

[Evidence manifest](manifest.json) · [Scientific findings](findings.json) · [Captured attempt SHA-256 manifests](records/attempts/)
