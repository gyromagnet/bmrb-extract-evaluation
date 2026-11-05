# 6svc-star-topology-control

Uses the exact topology from the failed XEASY shift case and changes only the shift input to the associated 6SVC BMRB STAR. This is a workflow control.

Follow-up to `6svc-xeasy-shifts`. Scientific review is pending.

## PDBj run

PDBj conversion **8000251** at `https://bmrb-extract.pdbj.org` was recorded on 2026-11-05 14:29:45 EST.
The workflow was `bmrbdep` and the reported software versions were maxit 11.400, utils_nmr 5.4.5.
The session status was **failed**. The task summary reported **error** and the detailed NMR report status was **Warning**.

| Exact input | Upload code |
| --- | --- |
| `bmr34432_3.str` | `nm-shi` |
| `manual_structure.pdb` | `nm-aux-pdb` |

## Outputs and findings

Official download was **ConversionNotCompleted**. The available findings are in `work/validation-findings.json`.

- NMR warning, Anomalous chemical shift (10).
- NMR warning, Unusual/rare data (4).

Found total 1 errors in NMR data Missing mandatory content: Deposition of restraints used for the structure determination is mandatory. Please verify uploaded restraint file, '2_manual_structure.pdb', is consistent with the coordinates and re-upload valid restraint file(s). Found total 14 warnings in NMR data Total of 10 Anomalous chemical shift found. Total of 4 Unusual/rare data found.

See `work/manifest.json` for the recorded run and `work/validation-findings.json` for the retained findings.
