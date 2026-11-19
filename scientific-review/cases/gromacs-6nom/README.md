# 6NOM/30561 · GROMACS

Derivative GROMACS control with 1-based atom indices and low/up1/up2 distance bounds in nm.

**Evidence limits:** The original topology, includes and producer atom mapping are unavailable. Historical outputs rounded Å bounds; equivalence with AMBER bounds, averaging, plateau and weights remains unverified.

## Submitted inputs

| Input | Selector | Role |
| --- | --- | --- |
| [`6NOM.cif`](https://github.com/gyromagnet/bmrb-extract-evaluation/blob/3840fd7bac8489d31f57210ee8022080c179ca2f/scientific-review/cases/gromacs-6nom/inputs/6NOM.cif) | `co-cif` | coordinates |
| [`bmr30561_3-without-peaks.str`](https://github.com/gyromagnet/bmrb-extract-evaluation/blob/3840fd7bac8489d31f57210ee8022080c179ca2f/scientific-review/cases/gromacs-6nom/inputs/bmr30561_3-without-peaks.str) | `nm-shi` | assigned_chemical_shifts |
| [`6nom-atom-map.top`](https://github.com/gyromagnet/bmrb-extract-evaluation/blob/3840fd7bac8489d31f57210ee8022080c179ca2f/scientific-review/cases/gromacs-6nom/inputs/6nom-atom-map.top) | `nm-aux-gro` | auxiliary_assignment_or_topology |
| [`6nom-study-distance-subset.itp`](https://github.com/gyromagnet/bmrb-extract-evaluation/blob/3840fd7bac8489d31f57210ee8022080c179ca2f/scientific-review/cases/gromacs-6nom/inputs/6nom-study-distance-subset.itp) | `nm-res-gro` | restraints_or_prediction |

## Hosted results

| Service | Conversion ID | Execution | Retrieval | Record |
| --- | --- | --- | --- | --- |
| PDBj | 8000323 | conversion_completed | downloaded | [log](pdbj-conversion.jsonl) |
| BMRB | 8900031 | conversion_failed | unavailable | [log](bmrb-conversion.jsonl) |

[Source provenance](records/provenance.json) · [Captured service feedback](records/feedback.json) · [Hosted artifacts](https://github.com/gyromagnet/bmrb-extract-evaluation/tree/3840fd7bac8489d31f57210ee8022080c179ca2f/scientific-review/cases/gromacs-6nom/outputs)

[Evidence manifest](manifest.json) · [Scientific findings](findings.json) · [Captured attempt SHA-256 manifests](records/attempts/)
