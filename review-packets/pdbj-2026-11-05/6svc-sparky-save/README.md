# nm-pea-sps

PDB 6SVC coordinates, BMRB 34432 STAR, and CYANA restraints extracted from the 6SVC archive. The save-format derivative preserves 1,411 three-dimensional positions from the experimental ARTINA peak table and adds sequential IDs and zero offsets. Assignments remain in the original table and derivation ledger. The save file covers peak positions only.

## PDBj run

PDBj conversion **8000233** at `https://bmrb-extract.pdbj.org` was recorded on 2026-11-05 13:52:20 EST.
The workflow was `onedep` and reported software versions were maxit 11.400, utils_nmr 5.4.5.
Execution status was **completed**. Scientific review is **pending**.

| Exact input | Upload code |
| --- | --- |
| `6SVC.cif` | `co-cif` |
| `bmr34432_3.str` | `nm-shi` |
| `4_bundleShort.upl` | `nm-res-cya` |
| `6svc-C13NOESY-position-only.save` | `nm-pea-sps` |

## Outputs and findings

PDBj returned `C_8000233_model.cif`, `C_8000233_nmr-data.nef`, `C_8000233_nmr-data.str`, `C_8000233_report.json`, `C_8000233_report.pdf`.

The task summary reported **warning** and the detailed NMR report status was **Warning**.

- NMR warning, Unusual chemical shift (5).
- NMR warning, Unusual/rare data (4).
- Geometry, torsion (150).

The command used for submission is retained in `work/submission-command.sh`.

