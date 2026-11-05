# 8ep5-native-bare-peaks

Study-backed replacement for the SPARKY file previously sent to the bare reader. The deposited table has the original Index/1Dim/2Dim/Intensity/Workbook fields. The full STAR and coordinates agree across 15 polymer residues. The distance restraint subfile is an exact archive extraction.

Input provenance class **prepared**. Scientific review is pending.

## PDBj run

PDBj conversion **8000272** at `https://bmrb-extract.pdbj.org` was recorded on 2026-11-05 14:55:38 EST.
The workflow was `onedep` and the reported software versions were maxit 11.400, utils_nmr 5.4.5.
The session status was **completed**. The task summary reported **warning** and the detailed NMR report status was **Warning**.

| Exact input | Upload code |
| --- | --- |
| `8EP5.cif` | `co-cif` |
| `bmr31045_3.str` | `nm-shi` |
| `8ep5-distance_constraints_unambig` | `nm-res-xpl` |
| `8ep5-native-bare-peaks.txt` | `nm-pea-bar` |

## Outputs and findings

PDBj returned `C_8000272_model.cif`, `C_8000272_nmr-data.str`, `C_8000272_nmr-data.nef`, `C_8000272_report.pdf`, `C_8000272_report.json`.

The original archive and the recorded submission command are in `work/`.

- NMR warning, Conflicted peak list (2).
- NMR warning, Unusual/rare data (12).
- Geometry, torsion (5).

See `work/manifest.json` for the recorded run and `work/validation-findings.json` for the retained findings.

## Downloaded STAR content

`2D_spectral_peak_list_1` has 352 peak rows.
`2D_spectral_peak_list_2` has 352 peak rows.
All 352 input position-and-height tuples match numerically in 2 output saveframes. The full input STAR also contains the submitted table.
Distance-restraint loop counts in the returned STAR are 649.

See `work/content-check.json` for the content inventory.
