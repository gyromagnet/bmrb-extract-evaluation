# 6NOM/30561 · AMBER

Derivative AMBER control: 1-based atom indices, r1–r4 bounds in Å, and rk2/rk3 force constants.

**Evidence limits:** Native AMBER restraints and the depositor atom-order map are unavailable. The generated topology and subset do not establish native equivalence; correspondence with GROMACS bounds and force functions remains unverified.

## Submitted inputs

| Input | Selector | Role |
| --- | --- | --- |
| [`6NOM.cif`](https://github.com/gyromagnet/bmrb-extract-evaluation/blob/3840fd7bac8489d31f57210ee8022080c179ca2f/scientific-review/cases/amber-6nom/inputs/6NOM.cif) | `co-cif` | coordinates |
| [`bmr30561_3-without-peaks.str`](https://github.com/gyromagnet/bmrb-extract-evaluation/blob/3840fd7bac8489d31f57210ee8022080c179ca2f/scientific-review/cases/amber-6nom/inputs/bmr30561_3-without-peaks.str) | `nm-shi` | assigned_chemical_shifts |
| [`6nom-amber14.prmtop`](https://github.com/gyromagnet/bmrb-extract-evaluation/blob/3840fd7bac8489d31f57210ee8022080c179ca2f/scientific-review/cases/amber-6nom/inputs/6nom-amber14.prmtop) | `nm-aux-amb` | auxiliary_assignment_or_topology |
| [`6nom-study-distance-subset.RST`](https://github.com/gyromagnet/bmrb-extract-evaluation/blob/3840fd7bac8489d31f57210ee8022080c179ca2f/scientific-review/cases/amber-6nom/inputs/6nom-study-distance-subset.RST) | `nm-res-amb` | restraints_or_prediction |

## Hosted results

| Service | Conversion ID | Execution | Retrieval | Record |
| --- | --- | --- | --- | --- |
| PDBj | 8000321 | conversion_completed | downloaded | [log](pdbj-conversion.jsonl) |
| BMRB | 8900029 | conversion_failed | unavailable | [log](bmrb-conversion.jsonl) |

[Source provenance](records/provenance.json) · [Captured service feedback](records/feedback.json) · [Hosted artifacts](https://github.com/gyromagnet/bmrb-extract-evaluation/tree/3840fd7bac8489d31f57210ee8022080c179ca2f/scientific-review/cases/amber-6nom/outputs)

[Evidence manifest](manifest.json) · [Scientific findings](findings.json) · [Captured attempt SHA-256 manifests](records/attempts/)
