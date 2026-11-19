# 7UV4/31016 · NMRView peak

Native aromatic NMRView 2D peak table with axis labels, assignments, volumes, intensities and status fields.

**Evidence limits:** Peak ingestion uses a shift companion without embedded peak frames. XPLOR wildcard semantics and nullable fields remain unqualified; the PONDEROSA spectrum is a different experiment.

## Submitted inputs

| Input | Selector | Role |
| --- | --- | --- |
| [`7uv4.cif`](https://github.com/gyromagnet/bmrb-extract-evaluation/blob/3840fd7bac8489d31f57210ee8022080c179ca2f/scientific-review/cases/nmrview-7uv4/inputs/7uv4.cif) | `co-cif` | coordinates |
| [`bmr31016_3-without-peaks.str`](https://github.com/gyromagnet/bmrb-extract-evaluation/blob/3840fd7bac8489d31f57210ee8022080c179ca2f/scientific-review/cases/nmrview-7uv4/inputs/bmr31016_3-without-peaks.str) | `nm-shi` | assigned_chemical_shifts |
| [`noe.tbl`](https://github.com/gyromagnet/bmrb-extract-evaluation/blob/3840fd7bac8489d31f57210ee8022080c179ca2f/scientific-review/cases/nmrview-7uv4/inputs/noe.tbl) | `nm-res-xpl` | restraints_or_prediction |
| [`spectral_peak_list_1.txt`](https://github.com/gyromagnet/bmrb-extract-evaluation/blob/3840fd7bac8489d31f57210ee8022080c179ca2f/scientific-review/cases/nmrview-7uv4/inputs/spectral_peak_list_1.txt) | `nm-pea-vie` | spectral_peak_list |

## Hosted results

| Service | Conversion ID | Execution | Retrieval | Record |
| --- | --- | --- | --- | --- |
| PDBj | 8000322 | conversion_completed | downloaded | [log](pdbj-conversion.jsonl) |
| BMRB | 8900025 | conversion_failed | unavailable | [log](bmrb-conversion.jsonl) |

[Source provenance](records/provenance.json) · [Captured service feedback](records/feedback.json) · [Hosted artifacts](https://github.com/gyromagnet/bmrb-extract-evaluation/tree/3840fd7bac8489d31f57210ee8022080c179ca2f/scientific-review/cases/nmrview-7uv4/outputs)

[Evidence manifest](manifest.json) · [Scientific findings](findings.json) · [Captured attempt SHA-256 manifests](records/attempts/)
