# 5NIQ/34119 · SYBYL

**Blocked · native subset**

SYBYL atom naming, modified residues and selection loss.

Only 311 of 455 parent records were selected by literal atom matching. The archived selection lists all 144 omitted lines. Resolve GLU1 prime names and other unmatched source names, two STAR shift atoms and the entity sequence mismatch before a complete upload.

Compare all excluded source records and distinguish prime-marked atom names from stereospecific aliases.

## Submitted inputs

| Input | Selector | Role |
| --- | --- | --- |
| [`5NIQ.cif`](inputs/5NIQ.cif) | `co-cif` | coordinates |
| [`bmr34119_3.str`](inputs/bmr34119_3.str) | `nm-shi` | assigned_chemical_shifts |
| [`Peptide14_exact_atoms_subset.txt`](inputs/Peptide14_exact_atoms_subset.txt) | `nm-res-syb` | restraints_or_prediction |

## Source provenance

[File origins, archive members, transformations and SHA-256 hashes](../../supporting-records/sybyl-5niq/provenance.json). The [source corpus](../../../source-packets/2026-11-19/) retains original acquisition evidence.

## Hosted conversion results

| Service | Conversion ID | Execution | Output capture | Record |
| --- | --- | --- | --- | --- |
| PDBj | 8000336 | conversion_completed | downloaded | [log](pdbj-conversion.jsonl) |
| BMRB | 8900041 | conversion_failed | unavailable | [log](bmrb-conversion.jsonl) |

**BMRB server error:** `++ERROR - Read chemical component dictionary failed.` ([original log](outputs/bmrb/C_8900041/diagnostics/log-convert_model.json)).
[Captured outputs](outputs/) · [Full server feedback and warnings](../../supporting-records/sybyl-5niq/feedback.json).

Conversion completion is not a scientific equivalence verdict. No local validation results are included.
