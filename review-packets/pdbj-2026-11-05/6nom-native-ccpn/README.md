# 6nom-native-ccpn

Study-backed replacement for the MED25 specimen. The native CCPN peak table and full shifts are from BMRB 30561. The coordinates and exact extracted unambiguous restraint subfile are from 6NOM. All 47 polymer residue identities agree.

Input provenance class **prepared**. Scientific review is pending.

## PDBj run

PDBj conversion **8000262** at `https://bmrb-extract.pdbj.org` was recorded on 2026-11-05 14:52:08 EST.
The workflow was `onedep` and the reported software versions were maxit 11.400, utils_nmr 5.4.5.
The session status was **completed**. The task summary reported **warning** and the detailed NMR report status was **Warning**.

| Exact input | Upload code |
| --- | --- |
| `6NOM.cif` | `co-cif` |
| `bmr30561_3.str` | `nm-shi` |
| `6nom-unambig.tbl` | `nm-res-xpl` |
| `6nom-ccpn.txt` | `nm-pea-ccp` |

## Outputs and findings

PDBj returned `C_8000262_model.cif`, `C_8000262_nmr-data.str`, `C_8000262_nmr-data.nef`, `C_8000262_report.pdf`, `C_8000262_report.json`.

The original archive and the recorded submission command are in `work/`.

- NMR warning, Missing data (1).
- NMR warning, Anomalous chemical shift (4).
- NMR warning, Conflicted peak list (2).
- NMR warning, Insufficient data (146).
- NMR warning, Hydrogen not instantiated (2).
- NMR warning, Atom nomenclature mismatch (4).
- NMR warning, Auth atom nomenclature mismatch (2).
- Geometry, close_contact (4).
- Geometry, torsion (77).

See `work/manifest.json` for the recorded run and `work/validation-findings.json` for the retained findings.

## Downloaded STAR content

`CCPN_2D_spectral_peak_list_1` has 1,153 peak rows.
`CCPN_2D_spectral_peak_list_2` has 1,153 peak rows.
The input STAR also contains the source CCPN peak list. PDBj emitted a separate saveframe for the explicit peak input.
Distance-restraint loop counts in the returned STAR are 870.

See `work/content-check.json` for the content inventory.
