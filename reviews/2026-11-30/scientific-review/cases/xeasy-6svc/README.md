# 6SVC/34432 · XEASY peak

Native XEASY 3D peaks with ppm axis order, signed volumes, assignments and a PROT mapping file.

**Evidence limits:** The atom.residue assignment convention, assignment indices and restraint correspondence remain unqualified. SPARKY derivatives contain only subsets of the XEASY information.

## Submitted inputs

| Input | Selector | Role |
| --- | --- | --- |
| [`6SVC.cif`](inputs/6SVC.cif) | `co-cif` | coordinates |
| [`bmr34432_3.str`](inputs/bmr34432_3.str) | `nm-shi` | assigned_chemical_shifts |
| [`ARTINA_strong.prot`](inputs/ARTINA_strong.prot) | `nm-aux-xea` | auxiliary_assignment_or_topology |
| [`4_bundleShort.upl`](inputs/4_bundleShort.upl) | `nm-res-cya` | restraints_or_prediction |
| [`C13NOESY_assigned.peaks`](inputs/C13NOESY_assigned.peaks) | `nm-pea-xea` | spectral_peak_list |

## Hosted results

| Service | Conversion ID | Execution | Retrieval | Record |
| --- | --- | --- | --- | --- |
| PDBj | 8000401 | conversion_completed | downloaded | [log](pdbj-conversion.jsonl) |
| BMRB | 8900100 | conversion_completed | downloaded | [log](bmrb-conversion.jsonl) |

[Source provenance](../../../supporting-records/xeasy-6svc/provenance.json) · [Captured service feedback](../../../supporting-records/xeasy-6svc/feedback.json) · [Hosted artifacts](outputs/)
