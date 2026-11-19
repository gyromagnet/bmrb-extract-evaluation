# 1PQX · Unified NEF

**Ready · PDBStat regression**

NEF sequence and anonymous atom/group representation across shifts, distances and torsions.

Ready to reproduce the negative regression with the pinned source fixture. PDBStat NEF is a derivative exchange fixture. Review any ambiguous names against the NEF specification.

Recover 954 shifts, 1,544 distance rows and 178 torsion rows. Preserve chain codes, wildcard/ambiguity semantics and member grouping. Investigate any zero-loop output.

## Submitted inputs

| Input | Selector | Role |
| --- | --- | --- |
| [`1pqx.pdb`](inputs/1pqx.pdb) | `co-pdb` | coordinates |
| [`1pqx.nef`](inputs/1pqx.nef) | `nm-uni-nef` | unified_data |

## Source provenance

[File origins, archive members, transformations and SHA-256 hashes](../../supporting-records/nef-1pqx/provenance.json). The [source corpus](../../../source-packets/2026-11-19/) retains original acquisition evidence.

## Hosted conversion results

| Service | Conversion ID | Execution | Output capture | Record |
| --- | --- | --- | --- | --- |
| PDBj | 8000317 | conversion_completed | downloaded | [log](pdbj-conversion.jsonl) |
| BMRB | 8900020 | conversion_failed | unavailable | [log](bmrb-conversion.jsonl) |

**BMRB server error:** `++ERROR - Read chemical component dictionary failed.` ([original log](outputs/bmrb/C_8900020/diagnostics/log-convert_model.json)).
[Captured outputs](outputs/) · [Full server feedback and warnings](../../supporting-records/nef-1pqx/feedback.json).

Conversion completion is not a scientific equivalence verdict. No local validation results are included.
