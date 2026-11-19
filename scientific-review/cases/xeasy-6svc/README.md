# 6SVC/34432 · XEASY peak

Native XEASY 3D peaks with ppm axis order, signed volumes, assignments and a PROT mapping file.

**Evidence limits:** The atom.residue assignment convention, assignment indices and restraint correspondence remain unqualified. SPARKY derivatives contain only subsets of the XEASY information.

## Submitted inputs

| Input | Selector | Role |
| --- | --- | --- |
| [`6SVC.cif`](https://github.com/gyromagnet/bmrb-extract-evaluation/blob/3840fd7bac8489d31f57210ee8022080c179ca2f/scientific-review/cases/xeasy-6svc/inputs/6SVC.cif) | `co-cif` | coordinates |
| [`bmr34432_3.str`](https://github.com/gyromagnet/bmrb-extract-evaluation/blob/3840fd7bac8489d31f57210ee8022080c179ca2f/scientific-review/cases/xeasy-6svc/inputs/bmr34432_3.str) | `nm-shi` | assigned_chemical_shifts |
| [`ARTINA_strong.prot`](https://github.com/gyromagnet/bmrb-extract-evaluation/blob/3840fd7bac8489d31f57210ee8022080c179ca2f/scientific-review/cases/xeasy-6svc/inputs/ARTINA_strong.prot) | `nm-aux-xea` | auxiliary_assignment_or_topology |
| [`4_bundleShort.upl`](https://github.com/gyromagnet/bmrb-extract-evaluation/blob/3840fd7bac8489d31f57210ee8022080c179ca2f/scientific-review/cases/xeasy-6svc/inputs/4_bundleShort.upl) | `nm-res-cya` | restraints_or_prediction |
| [`C13NOESY_assigned.peaks`](https://github.com/gyromagnet/bmrb-extract-evaluation/blob/3840fd7bac8489d31f57210ee8022080c179ca2f/scientific-review/cases/xeasy-6svc/inputs/C13NOESY_assigned.peaks) | `nm-pea-xea` | spectral_peak_list |

## Hosted results

| Service | Conversion ID | Execution | Retrieval | Record |
| --- | --- | --- | --- | --- |
| PDBj | 8000318 | conversion_completed | downloaded | [log](pdbj-conversion.jsonl) |
| BMRB | 8900022 | conversion_failed | unavailable | [log](bmrb-conversion.jsonl) |

[Source provenance](records/provenance.json) · [Captured service feedback](records/feedback.json) · [Hosted artifacts](https://github.com/gyromagnet/bmrb-extract-evaluation/tree/3840fd7bac8489d31f57210ee8022080c179ca2f/scientific-review/cases/xeasy-6svc/outputs)

[Evidence manifest](manifest.json) · [Scientific findings](findings.json) · [Captured attempt SHA-256 manifests](records/attempts/)
