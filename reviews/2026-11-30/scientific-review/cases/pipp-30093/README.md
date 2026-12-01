# 5JYV/30093 · PIPP native peak

Native 5JYV PIPP 3D/4D tables for CikA and KaiB with distinct numbering and isotope schemes.

**Evidence limits:** Eight source tables and the original STAR, CIF and restraint archive are retained. The diagnostic submission contains one 3D table via the NMRPipe-shared selector. CikA PIPP 1–117 maps to author 613–729; KaiB PIPP 201–306 maps to author 1–106 under the deposited offset. Frame-specific chain, sample and assignment semantics remain unqualified.

## Submitted inputs

| Input | Selector | Role |
| --- | --- | --- |
| [`5JYV.cif`](inputs/5JYV.cif) | `co-cif` | coordinates |
| [`bmr30093_3-without-peaks.str`](inputs/bmr30093_3-without-peaks.str) | `nm-shi` | assigned_chemical_shifts |
| [`n15noe-square_cika.tbl`](inputs/n15noe-square_cika.tbl) | `nm-res-xpl` | restraints_or_prediction |
| [`n15noesy_v8.PCK`](inputs/n15noesy_v8.PCK) | `nm-pea-pip` | spectral_peak_list |

## Hosted results

| Service | Conversion ID | Execution | Retrieval | Record |
| --- | --- | --- | --- | --- |
| PDBj | 8000391 | conversion_completed | downloaded | [log](pdbj-conversion.jsonl) |
| BMRB | 8900090 | conversion_completed | downloaded | [log](bmrb-conversion.jsonl) |

[Source provenance](../../../supporting-records/pipp-30093/provenance.json) · [Captured service feedback](../../../supporting-records/pipp-30093/feedback.json) · [Hosted artifacts](outputs/)
