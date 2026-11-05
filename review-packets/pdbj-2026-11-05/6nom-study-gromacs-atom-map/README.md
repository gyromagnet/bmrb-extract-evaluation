# 6nom-study-gromacs-atom-map

GROMACS atom-index topology variant for BMRB Extract. PDBj rejected the full topology at [ defaults ]. This input retains only the unchanged [ moleculetype ] and [ atoms ] sections for interpreting the same 263 restraints. All 715 atom indices are preserved. Full simulation parameters remain in the parent topology in work/sources.

Input provenance class **prepared**. Scientific review is pending.

## PDBj run

PDBj conversion **8000274** at `https://bmrb-extract.pdbj.org` was recorded on 2026-11-05 14:56:52 EST.
The workflow was `onedep` and the reported software versions were maxit 11.400, utils_nmr 5.4.5.
The session status was **completed**. The task summary reported **warning** and the detailed NMR report status was **Warning**.

| Exact input | Upload code |
| --- | --- |
| `6NOM.cif` | `co-cif` |
| `bmr30561_3.str` | `nm-shi` |
| `6nom-study-distance-subset.itp` | `nm-res-gro` |
| `6nom-atom-map.top` | `nm-aux-gro` |

## Outputs and findings

PDBj returned `C_8000274_model.cif`, `C_8000274_nmr-data.str`, `C_8000274_nmr-data.nef`, `C_8000274_report.pdf`, `C_8000274_report.json`.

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
0 of 263 selected input restraint atom pairs and bounds match exactly, allowing pair reversal.
All 263 atom pairs match. The returned bounds match only after rounding the input bounds to whole ångströms. This is a precision-loss example.
Distance-restraint loop counts in the returned STAR are 263.

See `work/content-check.json` for the content inventory.
