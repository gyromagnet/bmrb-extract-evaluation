# 2n7h-aria-xml

Well-formed native ARIA data_set XML with restraint lists extracted from the 2N7H archive. The PDB and BMRB constructs differ by one residue.

Input provenance class **context_unverified**. Scientific review is pending.

## PDBj run

PDBj conversion **8000241** at `https://bmrb-extract.pdbj.org` was recorded on 2026-11-05 14:19:53 EST.
The workflow was `onedep` and the reported software versions were maxit 11.400, utils_nmr 5.4.5.
The session status was **completed**. The task summary reported **warning** and the detailed NMR report status was **Warning**.

| Exact input | Upload code |
| --- | --- |
| `2N7H.cif` | `co-cif` |
| `bmr25334_3.str` | `nm-shi` |
| `archived-native.xml` | `nm-res-arx` |

## Outputs and findings

PDBj returned `C_8000241_model.cif`, `C_8000241_nmr-data.str`, `C_8000241_nmr-data.nef`, `C_8000241_report.pdf`, `C_8000241_report.json`.

The original archive and the recorded submission command are in `work/`.

- NMR warning, Anomalous chemical shift (3).
- NMR warning, Sequence mismatch (1).
- NMR warning, Insufficient data (1).
- NMR warning, Disordered index (1).
- Geometry, torsion (691).

See `work/manifest.json` for the recorded run and `work/validation-findings.json` for the retained findings.
