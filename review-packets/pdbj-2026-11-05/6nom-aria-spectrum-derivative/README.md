# 6nom-aria-spectrum-derivative

Replacement for 5LG9 using experimental 6NOM peak positions and volumes and same-study restraints. The generated ARIA XML carries 1153 measured two-dimensional positions and volumes. Assignments and any unsupported metadata remain in the original CCPN table. The XML reliable flag is set to no and unprovided intensity and uncertainties are empty.

Input provenance class **prepared**. Scientific review is pending.

## PDBj run

PDBj conversion **8000263** at `https://bmrb-extract.pdbj.org` was recorded on 2026-11-05 14:52:08 EST.
The workflow was `onedep` and the reported software versions were maxit 11.400, utils_nmr 5.4.5.
The session status was **completed**. The task summary reported **warning** and the detailed NMR report status was **Warning**.

| Exact input | Upload code |
| --- | --- |
| `6NOM.cif` | `co-cif` |
| `bmr30561_3.str` | `nm-shi` |
| `6nom-unambig.tbl` | `nm-res-xpl` |
| `6nom-noesy-position-volume.xml` | `nm-pea-ari` |

## Outputs and findings

PDBj returned `C_8000263_model.cif`, `C_8000263_nmr-data.str`, `C_8000263_nmr-data.nef`, `C_8000263_report.pdf`, `C_8000263_report.json`.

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
`ARIA_2D_spectral_peak_list_2` has 1,153 peak rows.
1,153 of 1,153 input ARIA position-and-volume tuples match numerically in the ARIA saveframe.
The input STAR also contains the source CCPN peak list. PDBj emitted a separate saveframe for the explicit peak input.
Distance-restraint loop counts in the returned STAR are 870.

See `work/content-check.json` for the content inventory.
