# 8sg2-native-nmrpipe-peaks

Study-backed native NMRPipe table from BMRB 31080 with PDB 8SG2 coordinates and archived hydrogen-bond restraints. The deposited polymer residue identities agree across 188 residues. This covers the shared NMRPipe/PIPP selector via NMRPipe.

Input provenance class **prepared**. Scientific review is pending.

## PDBj run

PDBj conversion **8000273** at `https://bmrb-extract.pdbj.org` was recorded on 2026-11-05 14:57:21 EST.
The workflow was `onedep` and the reported software versions were maxit 11.400, utils_nmr 5.4.5.
The session status was **completed**. The task summary reported **warning** and the detailed NMR report status was **Error**.

| Exact input | Upload code |
| --- | --- |
| `8SG2.cif` | `co-cif` |
| `bmr31080_3.str` | `nm-shi` |
| `8sg2-distance_H-bond.upl` | `nm-res-cya` |
| `8sg2-nmrpipe-peaks.tab` | `nm-pea-pip` |

## Outputs and findings

PDBj returned `C_8000273_model.cif`, `C_8000273_nmr-data.str`, `C_8000273_nmr-data.nef`, `C_8000273_report.pdf`, `C_8000273_report.json`.

The original archive and the recorded submission command are in `work/`.

- NMR error, Unparsed data (1).
- NMR warning, Missing data (2).
- NMR warning, Anomalous chemical shift (29).
- NMR warning, Encouragement (1).
- NMR warning, Conflicted peak list (9).
- NMR warning, Unusual data (11).
- NMR warning, Inconsistent mr data (1).
- NMR warning, Unusual/rare data (9).
- Geometry, close_contact (1).
- Geometry, torsion (233).

See `work/manifest.json` for the recorded run and `work/validation-findings.json` for the retained findings.

## Downloaded STAR content

`NMRPIPE_2D_spectral_peak_list_1` has 30 peak rows.
`NMRPIPE_3D_spectral_peak_list_2` has 375 peak rows.
`NMRPIPE_3D_spectral_peak_list_3` has 313 peak rows.
`NMRPIPE_3D_spectral_peak_list_4` has 179 peak rows.
`NMRPIPE_2D_spectral_peak_list_5` has 191 peak rows.
`NMRPIPE_2D_spectral_peak_list_6` has 3 peak rows.
`NMRPIPE_2D_spectral_peak_list_7` has 5 peak rows.
`NMRPIPE_2D_spectral_peak_list_8` has 473 peak rows.
`NMRPIPE_3D_spectral_peak_list_9` has 550 peak rows.
`NMRPIPE_3D_spectral_peak_list_10` has 265 peak rows.
`NMRPIPE_2D_spectral_peak_list_11` has 23 peak rows.
`NMRPIPE_3D_spectral_peak_list_12` has 375 peak rows.
All 375 input position-and-volume tuples match numerically in 2 output saveframes. The full input STAR also contains the submitted table.
The detailed NMR report is marked Error because five companion distance restraints could not be converted. The peak comparison does not cover those restraints.
Distance-restraint loop counts in the returned STAR are 5171, 253, 95, 3.

See `work/content-check.json` for the content inventory.
