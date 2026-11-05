# 6vlj-rosetta-with-shifts

Original Rosetta control plus the public BMRB 30718 shift file. All 159 assigned atom labels and the entire 19-residue sequence match the model. The four Rosetta restraints still have developer-test provenance. Prefix matches for ambiguous atom groups were verified.

Follow-up to `6vlj-rosetta-control`. Scientific review is pending.

## PDBj run

PDBj conversion **8000254** at `https://bmrb-extract.pdbj.org` was recorded on 2026-11-05 14:30:33 EST.
The workflow was `onedep` and the reported software versions were maxit 11.400, utils_nmr 5.4.5.
The session status was **failed**. The task summary reported **error** and the detailed NMR report status was **Error**.

| Exact input | Upload code |
| --- | --- |
| `6VLJ.pdb` | `co-pdb` |
| `6VLJ.cst` | `nm-res-ros` |
| `bmr30718_3.str` | `nm-shi` |

## Outputs and findings

Official download was **ConversionNotCompleted**. The available findings are in `work/validation-findings.json`.

- NMR error, Hydrogen not instantiated (2).
- NMR error, Unparsed data (1).
- NMR warning, Conflicted data (2).
- NMR warning, Hydrogen not instantiated (8).
- Geometry, torsion (6).

Found total 2 errors in NMR data Hydrogen not instantiated: [Hydrogen not instantiated] [Check the 1th row of distance restraints] A:9:DAL:HB3 is not properly instantiated in the coordinates. Please re-upload the model file. [Hydrogen not instantiated] [Check the 1th row of distance restraints] A:13:DAL:HB3 is not properly instantiated in the coordinates. Please re-upload the model file. Hydrogen not instantiated: [Hydrogen not instantiated] [Check the 2th row of distance restraints] A:13:DAL:HB3 is not properly instantiated in the coordinates. Please re-upload the model file. Found total 7 warnings in NMR data Total of 4 Missing data found. Total of 2 Conflicted data found. Total of 1 Redundant data found.

See `work/manifest.json` for the recorded run and `work/validation-findings.json` for the retained findings.
