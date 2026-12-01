# 6NOM/30561 · AMBER

Derivative AMBER control: 1-based atom indices, r1–r4 bounds in Å, and rk2/rk3 force constants.

**Evidence limits:** Native AMBER restraints and the depositor atom-order map are unavailable. The generated topology and subset do not establish native equivalence; correspondence with GROMACS bounds and force functions remains unverified.

## Submitted inputs

| Input | Selector | Role |
| --- | --- | --- |
| [`6NOM.cif`](inputs/6NOM.cif) | `co-cif` | coordinates |
| [`bmr30561_3-without-peaks.str`](inputs/bmr30561_3-without-peaks.str) | `nm-shi` | assigned_chemical_shifts |
| [`6nom-amber14.prmtop`](inputs/6nom-amber14.prmtop) | `nm-aux-amb` | auxiliary_assignment_or_topology |
| [`6nom-study-distance-subset.RST`](inputs/6nom-study-distance-subset.RST) | `nm-res-amb` | restraints_or_prediction |

## Hosted results

| Service | Conversion ID | Execution | Retrieval | Record |
| --- | --- | --- | --- | --- |
| PDBj | 8000375 | conversion_completed | downloaded | [log](pdbj-conversion.jsonl) |
| BMRB | 8900073 | conversion_completed | downloaded | [log](bmrb-conversion.jsonl) |

[Source provenance](../../../supporting-records/amber-6nom/provenance.json) · [Captured service feedback](../../../supporting-records/amber-6nom/feedback.json) · [Hosted artifacts](outputs/)
