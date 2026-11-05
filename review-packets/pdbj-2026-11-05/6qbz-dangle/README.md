# nm-res-oth

PDB 6QBZ coordinates and BMRB 27085 STAR. The DANGLE table is an exact byte slice of the archived restraint file with its wrapper and appended hydrogen map removed. PDBj could not identify the DANGLE table. Treat this as a failure example for the restraint route.

## PDBj run

PDBj conversion **8000232** at `https://bmrb-extract.pdbj.org` was recorded on 2026-11-05 13:52:31 EST.
The workflow was `onedep` and reported software versions were maxit 11.400, utils_nmr 5.4.5.
Execution status was **completed**. Scientific review is **pending**.

| Exact input | Upload code |
| --- | --- |
| `6QBZ.cif` | `co-cif` |
| `bmr27085_3.str` | `nm-shi` |
| `dangle.tbl` | `nm-res-oth` |

## Outputs and findings

PDBj returned `C_8000232_model.cif`, `C_8000232_nmr-data.nef`, `C_8000232_nmr-data.str`, `C_8000232_report.json`, `C_8000232_report.pdf`.

The task summary reported **warning** and the detailed NMR report status was **Error**.

- NMR error, Invalid data (14).
- NMR error, Missing data (20).
- NMR warning, Anomalous chemical shift (15).
- NMR warning, Encouragement (1).
- NMR warning, Unsupported mr data (1).
- NMR warning, Insufficient data (8).
- Geometry, close_contact (6).
- Geometry, torsion (48).

The command used for submission is retained in `work/submission-command.sh`.

See `work/manifest.json` and `work/validation-findings.json` for the run and report details.
