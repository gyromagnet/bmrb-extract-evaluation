# 5JYT/30091 · PIPP native peak

Native KaiB PIPP 3D peak table with header fields, signed intensity, ambiguity and peak IDs.

**Evidence limits:** The original 5JYT STAR, CIF and restraint archive are retained, with 1,324 shifts mapping to the 106-residue construct. Native PIPP grammar support and complete assignment-group mapping remain unverified; the hosted diagnostic used the NMRPipe-shared selector.

## Submitted inputs

| Input | Selector | Role |
| --- | --- | --- |
| [`5JYT.cif`](inputs/5JYT.cif) | `co-cif` | coordinates |
| [`bmr30091_3-without-peaks.str`](inputs/bmr30091_3-without-peaks.str) | `nm-shi` | assigned_chemical_shifts |
| [`n15c13noe-square.tbl`](inputs/n15c13noe-square.tbl) | `nm-res-xpl` | restraints_or_prediction |
| [`c13noesy_v25.PCK`](inputs/c13noesy_v25.PCK) | `nm-pea-pip` | spectral_peak_list |

## Hosted results

| Service | Conversion ID | Execution | Retrieval | Record |
| --- | --- | --- | --- | --- |
| PDBj | 8000390 | conversion_completed | downloaded | [log](pdbj-conversion.jsonl) |
| BMRB | 8900088 | conversion_completed | downloaded | [log](bmrb-conversion.jsonl) |

[Source provenance](../../../supporting-records/pipp-30091/provenance.json) · [Captured service feedback](../../../supporting-records/pipp-30091/feedback.json) · [Hosted artifacts](outputs/)
