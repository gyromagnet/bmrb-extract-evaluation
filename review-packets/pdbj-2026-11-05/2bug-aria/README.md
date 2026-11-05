# 2bug-aria

Complete deposited ARIA text extracted from the 2BUG archive. The PDB and BMRB constructs differ by one residue.

Input provenance class **context_unverified**. Scientific review is pending.

## PDBj run

PDBj conversion **8000240** at `https://bmrb-extract.pdbj.org` was recorded on 2026-11-05 14:18:41 EST.
The workflow was `onedep` and the reported software versions were maxit 11.400, utils_nmr 5.4.5.
The session status was **completed**. The task summary reported **warning** and the detailed NMR report status was **Warning**.

| Exact input | Upload code |
| --- | --- |
| `2BUG.cif` | `co-cif` |
| `bmr6696_3.str` | `nm-shi` |
| `2bug-aria-native.mr` | `nm-res-ari` |

## Outputs and findings

PDBj returned `C_8000240_model.cif`, `C_8000240_nmr-data.str`, `C_8000240_nmr-data.nef`, `C_8000240_report.pdf`, `C_8000240_report.json`.

The original archive and the recorded submission command are in `work/`.

- NMR warning, Missing data (1).
- NMR warning, Anomalous chemical shift (14).
- NMR warning, Unusual/rare data (3).
- Geometry, close_contact (36).
- Geometry, rmsd_bond (3).
- Geometry, torsion (100).
- Geometry, planes (1).

See `work/manifest.json` for the recorded run and `work/validation-findings.json` for the retained findings.
