# 5niq-sybyl-exact-atom-subset

Study-backed literal-atom subset. Copies 311 of 455 SYBYL restraint rows byte-for-byte where both residue and atom labels occur in all 10 PDB models and the residue identities match the BMRB table. Excludes 144 unmapped or ambiguous rows, including GLU1 prime. No labels or bounds were changed. This does not represent the full restraint set.

Follow-up to `5niq-sybyl`. Scientific review is pending.

## PDBj run

PDBj conversion **8000257** at `https://bmrb-extract.pdbj.org` was recorded on 2026-11-05 14:31:23 EST.
The workflow was `onedep` and the reported software versions were maxit 11.400, utils_nmr 5.4.5.
The session status was **completed**. The task summary reported **warning** and the detailed NMR report status was **Warning**.

| Exact input | Upload code |
| --- | --- |
| `5NIQ.cif` | `co-cif` |
| `bmr34119_3.str` | `nm-shi` |
| `Peptide14_exact_atoms_subset.txt` | `nm-res-syb` |

## Outputs and findings

PDBj returned `C_8000257_model.cif`, `C_8000257_nmr-data.str`, `C_8000257_nmr-data.nef`, `C_8000257_report.pdf`, `C_8000257_report.json`.

The original archive and the recorded submission command are in `work/`.

- NMR warning, Anomalous chemical shift (4).
- NMR warning, Exactly overlaid model (1).
- NMR warning, Unusual/rare data (3).
- Geometry, close_contact (7).
- Geometry, rmsd_angle (17).
- Geometry, torsion (14).

See `work/manifest.json` for the recorded run and `work/validation-findings.json` for the retained findings.

All 311 input subset restraints have an exact match in the downloaded STAR for residue number, residue name, atom pair and both bounds, allowing reversal of the pair. The 144 excluded original rows remain outside this check. See `work/content-check.json`.
