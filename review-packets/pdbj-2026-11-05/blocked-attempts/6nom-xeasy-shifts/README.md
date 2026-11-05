# 6nom-xeasy-shifts

Study-backed 38-row assigned-shift derivative from BMRB 30561 with same-study coordinates and restraints in OneDep. Only unique N, H/HN, CA and C rows with exact deposited atom names are selected. The source ambiguity code is unspecified. XEASY PROT with sequential atom serials. Rows without a source uncertainty are omitted so that no zero uncertainty is invented.

Input provenance class **prepared**. Scientific review is pending.

## PDBj run

PDBj conversion **8000270** at `https://bmrb-extract.pdbj.org` was recorded on 2026-11-05 14:54:56 EST.
The workflow was `onedep` and the reported software versions were maxit 11.400, utils_nmr 5.4.5.
The session status was **failed**. The task summary reported **unknown** and the detailed NMR report status was **unavailable**.

| Exact input | Upload code |
| --- | --- |
| `6NOM.cif` | `co-cif` |
| `6nom-exact-shifts.prot` | `nm-shi-xea` |
| `6nom-unambig.tbl` | `nm-res-xpl` |

## Outputs and findings

Official download was **ConversionNotCompleted**. The available findings are in `work/validation-findings.json`.

- Geometry, close_contact (4).
- Geometry, torsion (77).

Failed stages reported by PDBj: convert_nmr_data. PDBj did not return a detailed NMR report.

See `work/manifest.json` for the recorded run and `work/validation-findings.json` for the retained findings.
