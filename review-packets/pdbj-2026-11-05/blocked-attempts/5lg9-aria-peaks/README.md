# 5lg9-aria-peaks

Well-formed deposited ARIA N-NOESY spectrum XML. The PDB and BMRB constructs differ by one residue.

Input provenance class **context_unverified**. Scientific review is pending.

## PDBj run

PDBj conversion **8000239** at `https://bmrb-extract.pdbj.org` was recorded on 2026-11-05 14:18:28 EST.
The workflow was `onedep` and the reported software versions were maxit 11.400, utils_nmr 5.4.5.
The session status was **failed**. The task summary reported **error** and the detailed NMR report status was **Warning**.

| Exact input | Upload code |
| --- | --- |
| `5LG9.cif` | `co-cif` |
| `bmr34022_3.str` | `nm-shi` |
| `1_nnoesy_xpk.xml` | `nm-pea-ari` |

## Outputs and findings

Official download was **ConversionNotCompleted**. The available findings are in `work/validation-findings.json`.

- NMR warning, Missing data (1).
- NMR warning, Anomalous chemical shift (270).
- NMR warning, Conflicted data (1).
- Geometry, close_contact (16).
- Geometry, torsion (73).

Found total 1 errors in NMR data Missing mandatory content: Deposition of restraints used for the structure determination is mandatory. Please verify uploaded restraint file, '3_1_nnoesy_xpk.xml', is consistent with the coordinates and re-upload valid restraint file(s). Found total 271 warnings in NMR data Total of 270 Anomalous chemical shift found. Total of 1 Conflicted data found.

See `work/manifest.json` for the recorded run and `work/validation-findings.json` for the retained findings.
