# 6nom-study-pdb-topology

Study-backed derivative replacing the prior failed control. Selected 263 complete single-pair restraints from the 6NOM archive and preserved their experimental lower and upper limits. Topology files are newly generated from deposited model 1 and retain the verified order of 715 atoms. The original unambiguous restraint file and selection ledger are retained.

Input provenance class **prepared**. Scientific review is pending.

## PDBj run

PDBj conversion **8000268** at `https://bmrb-extract.pdbj.org` was recorded on 2026-11-05 14:54:29 EST.
The workflow was `onedep` and the reported software versions were maxit 11.400, utils_nmr 5.4.5.
The session status was **completed**. The task summary reported **warning** and the detailed NMR report status was **Warning**.

| Exact input | Upload code |
| --- | --- |
| `6NOM.cif` | `co-cif` |
| `bmr30561_3.str` | `nm-shi` |
| `6nom-study-distance-subset.RST` | `nm-res-amb` |
| `6nom-atom-order.pdb` | `nm-aux-pdb` |

## Outputs and findings

PDBj returned `C_8000268_model.cif`, `C_8000268_nmr-data.str`, `C_8000268_nmr-data.nef`, `C_8000268_report.pdf`, `C_8000268_report.json`.

The original archive and the recorded submission command are in `work/`.

- NMR warning, Missing data (1).
- NMR warning, Anomalous chemical shift (4).
- NMR warning, Conflicted peak list (1).
- NMR warning, Insufficient data (73).
- NMR warning, Hydrogen not instantiated (1).
- NMR warning, Atom nomenclature mismatch (2).
- NMR warning, Auth atom nomenclature mismatch (1).
- Geometry, close_contact (4).
- Geometry, torsion (77).

See `work/manifest.json` for the recorded run and `work/validation-findings.json` for the retained findings.

## Downloaded STAR content

`CCPN_2D_spectral_peak_list_1` has 1,153 peak rows.
263 of 263 selected input restraint atom pairs and bounds match exactly, allowing pair reversal.
Distance-restraint loop counts in the returned STAR are 263.

See `work/content-check.json` for the content inventory.
