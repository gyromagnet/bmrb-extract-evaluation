# 7UV4/31016 · NMRView peak

Native aromatic NMRView 2D peak table with axis labels, assignments, volumes, intensities and status fields.

**Evidence limits:** Peak ingestion uses a shift companion without embedded peak frames. XPLOR wildcard semantics and nullable fields remain unqualified; the PONDEROSA spectrum is a different experiment.

## Submitted inputs

| Input | Selector | Role |
| --- | --- | --- |
| [`7uv4.cif`](inputs/7uv4.cif) | `co-cif` | coordinates |
| [`bmr31016_3-without-peaks.str`](inputs/bmr31016_3-without-peaks.str) | `nm-shi` | assigned_chemical_shifts |
| [`noe.tbl`](inputs/noe.tbl) | `nm-res-xpl` | restraints_or_prediction |
| [`spectral_peak_list_1.txt`](inputs/spectral_peak_list_1.txt) | `nm-pea-vie` | spectral_peak_list |

## Hosted results

| Service | Conversion ID | Execution | Retrieval | Record |
| --- | --- | --- | --- | --- |
| PDBj | 8000388 | conversion_completed | downloaded | [log](pdbj-conversion.jsonl) |
| BMRB | 8900086 | conversion_completed | downloaded | [log](bmrb-conversion.jsonl) |

[Source provenance](../../../supporting-records/nmrview-7uv4/provenance.json) · [Captured service feedback](../../../supporting-records/nmrview-7uv4/feedback.json) · [Hosted artifacts](outputs/)
