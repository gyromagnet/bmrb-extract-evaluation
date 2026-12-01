# 8SG2/31080 · NMRPipe peak

Native NMRPipe 375-row 3D peak table with a CYANA restraint companion.

**Evidence limits:** The original peak column order, ppm values and signed volumes are retained. A historical hosted conversion reported five unparsed companion restraints among 2,910 parsed; the affected source rows remain unidentified.

## Submitted inputs

| Input | Selector | Role |
| --- | --- | --- |
| [`8SG2.cif`](inputs/8SG2.cif) | `co-cif` | coordinates |
| [`bmr31080_3-without-peaks.str`](inputs/bmr31080_3-without-peaks.str) | `nm-shi` | assigned_chemical_shifts |
| [`8sg2-distance_H-bond.upl`](inputs/8sg2-distance_H-bond.upl) | `nm-res-cya` | restraints_or_prediction |
| [`8sg2-nmrpipe-peaks.tab`](inputs/8sg2-nmrpipe-peaks.tab) | `nm-pea-pip` | spectral_peak_list |

## Hosted results

| Service | Conversion ID | Execution | Retrieval | Record |
| --- | --- | --- | --- | --- |
| PDBj | 8000387 | conversion_completed | downloaded | [log](pdbj-conversion.jsonl) |
| BMRB | 8900085 | conversion_completed | downloaded | [log](bmrb-conversion.jsonl) |

[Source provenance](../../../supporting-records/nmrpipe-8sg2/provenance.json) · [Captured service feedback](../../../supporting-records/nmrpipe-8sg2/feedback.json) · [Hosted artifacts](outputs/)
