# 8SG2/31080 · NMRPipe peak

Native NMRPipe 375-row 3D peak table with a CYANA restraint companion.

**Evidence limits:** The original peak column order, ppm values and signed volumes are retained. A historical hosted conversion reported five unparsed companion restraints among 2,910 parsed; the affected source rows remain unidentified.

## Submitted inputs

| Input | Selector | Role |
| --- | --- | --- |
| [`8SG2.cif`](https://github.com/gyromagnet/bmrb-extract-evaluation/blob/3840fd7bac8489d31f57210ee8022080c179ca2f/scientific-review/cases/nmrpipe-8sg2/inputs/8SG2.cif) | `co-cif` | coordinates |
| [`bmr31080_3-without-peaks.str`](https://github.com/gyromagnet/bmrb-extract-evaluation/blob/3840fd7bac8489d31f57210ee8022080c179ca2f/scientific-review/cases/nmrpipe-8sg2/inputs/bmr31080_3-without-peaks.str) | `nm-shi` | assigned_chemical_shifts |
| [`8sg2-distance_H-bond.upl`](inputs/8sg2-distance_H-bond.upl) | `nm-res-cya` | restraints_or_prediction |
| [`8sg2-nmrpipe-peaks.tab`](https://github.com/gyromagnet/bmrb-extract-evaluation/blob/3840fd7bac8489d31f57210ee8022080c179ca2f/scientific-review/cases/nmrpipe-8sg2/inputs/8sg2-nmrpipe-peaks.tab) | `nm-pea-pip` | spectral_peak_list |

## Hosted results

| Service | Conversion ID | Execution | Retrieval | Record |
| --- | --- | --- | --- | --- |
| PDBj | 8000326 | conversion_completed | downloaded | [log](pdbj-conversion.jsonl) |
| BMRB | 8900027 | conversion_failed | unavailable | [log](bmrb-conversion.jsonl) |

[Source provenance](records/provenance.json) · [Captured service feedback](records/feedback.json) · [Hosted artifacts](https://github.com/gyromagnet/bmrb-extract-evaluation/tree/3840fd7bac8489d31f57210ee8022080c179ca2f/scientific-review/cases/nmrpipe-8sg2/outputs)

[Evidence manifest](manifest.json) · [Scientific findings](findings.json) · [Captured attempt SHA-256 manifests](records/attempts/)
