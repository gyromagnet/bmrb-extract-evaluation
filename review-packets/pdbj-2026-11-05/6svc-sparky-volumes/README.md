# 6svc-sparky-volumes

Restores all 1,411 signed volume tokens from the companion ARTINA XEASY export. Each source row matched by order, all three coordinates, and all three residue/atom labels. Positions and assignments are unchanged and the two original files are retained.

Follow-up to `6svc-sparky-cyana`. Scientific review is pending.

## PDBj run

PDBj conversion **8000252** at `https://bmrb-extract.pdbj.org` was recorded on 2026-11-05 14:29:59 EST.
The workflow was `onedep` and the reported software versions were maxit 11.400, utils_nmr 5.4.5.
The session status was **completed**. The task summary reported **warning** and the detailed NMR report status was **Warning**.

| Exact input | Upload code |
| --- | --- |
| `6SVC.cif` | `co-cif` |
| `bmr34432_3.str` | `nm-shi` |
| `4_bundleShort.upl` | `nm-res-cya` |
| `C13NOESY_with_ARTINA_volumes.list` | `nm-pea-spa` |

## Outputs and findings

PDBj returned `C_8000252_model.cif`, `C_8000252_nmr-data.str`, `C_8000252_nmr-data.nef`, `C_8000252_report.pdf`, `C_8000252_report.json`.

The original archive and the recorded submission command are in `work/`.

- NMR warning, Unusual chemical shift (5).
- NMR warning, Unusual/rare data (4).
- Geometry, torsion (150).

See `work/manifest.json` for the recorded run and `work/validation-findings.json` for the retained findings.

