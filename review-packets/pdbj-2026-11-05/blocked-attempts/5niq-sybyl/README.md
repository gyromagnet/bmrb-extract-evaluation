# 5niq-sybyl

Native deposited Peptide14 restraints. PDB and BMRB sequences have equal lengths but differ in content, and restraint-to-atom correspondence remains open.

Input provenance class **context_unverified**. Scientific review is pending.

## PDBj run

PDBj conversion **8000242** at `https://bmrb-extract.pdbj.org` was recorded on 2026-11-05 14:19:15 EST.
The workflow was `onedep` and the reported software versions were maxit 11.400, utils_nmr 5.4.5.
The session status was **failed**. The task summary reported **error** and the detailed NMR report status was **Error**.

| Exact input | Upload code |
| --- | --- |
| `5NIQ.cif` | `co-cif` |
| `bmr34119_3.str` | `nm-shi` |
| `1_Peptide14_restraints.txt` | `nm-res-syb` |

## Outputs and findings

Official download was **ConversionNotCompleted**. The available findings are in `work/validation-findings.json`.

- NMR error, Format issue (1).
- NMR warning, Anomalous chemical shift (4).
- NMR warning, Exactly overlaid model (1).
- NMR warning, Unusual/rare data (3).
- Geometry, close_contact (7).
- Geometry, rmsd_angle (17).
- Geometry, torsion (14).

Found total 2 errors in NMR data Format issue: Could not interpret '1_Peptide14_restraints.txt (3_1_Peptide14_restraints.txt)' as a SYBYL restraint file: [Syntax error] line 123:0 token recognition error at: GLU1'.HA LYS14.ENH 3.57 4.37 ^^^^ [Syntax error] line 123:19 missing Atom_selection at '3.57' GLU1'.HA LYS14.ENH 3.57 4.37 ^^^^ Missing mandatory content: Deposition of restraints used for the structure determination is mandatory. Please verify uploaded restraint file, '3_1_Peptide14_restraints.txt', is consistent with the coordinates and re-upload valid restraint file(s). Found total 6 warnings in NMR data Total of 2 Anomalous chemical shift found. Total of 3 Unusual/rare data found. Total of 1 Exactly overlaid model found.

See `work/manifest.json` for the recorded run and `work/validation-findings.json` for the retained findings.
