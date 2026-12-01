# 6NOM/30561 · GROMACS

Derivative GROMACS control with 1-based atom indices and low/up1/up2 distance bounds in nm.

**Evidence limits:** The original topology, includes and producer atom mapping are unavailable. Historical outputs rounded Å bounds; equivalence with AMBER bounds, averaging, plateau and weights remains unverified.

## Submitted inputs

| Input | Selector | Role |
| --- | --- | --- |
| [`6NOM.cif`](inputs/6NOM.cif) | `co-cif` | coordinates |
| [`bmr30561_3-without-peaks.str`](inputs/bmr30561_3-without-peaks.str) | `nm-shi` | assigned_chemical_shifts |
| [`6nom-atom-map.top`](inputs/6nom-atom-map.top) | `nm-aux-gro` | auxiliary_assignment_or_topology |
| [`6nom-study-distance-subset.itp`](inputs/6nom-study-distance-subset.itp) | `nm-res-gro` | restraints_or_prediction |

## Hosted results

| Service | Conversion ID | Execution | Retrieval | Record |
| --- | --- | --- | --- | --- |
| PDBj | 8000385 | conversion_completed | downloaded | [log](pdbj-conversion.jsonl) |
| BMRB | 8900083 | conversion_completed | downloaded | [log](bmrb-conversion.jsonl) |

[Source provenance](../../../supporting-records/gromacs-6nom/provenance.json) · [Captured service feedback](../../../supporting-records/gromacs-6nom/feedback.json) · [Hosted artifacts](outputs/)
