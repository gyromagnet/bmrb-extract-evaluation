# 6vlj-rosetta-control

Rosetta integration control using a structure from the 6VLJ study and the four constraints shipped with the same test. The source of those constraints and a shift companion are unverified.

Input provenance class **developer_control**. Scientific review is pending.

## PDBj run

PDBj conversion **8000247** at `https://bmrb-extract.pdbj.org` was recorded on 2026-11-05 14:21:23 EST.
The workflow was `onedep` and the reported software versions were maxit 11.400, utils_nmr 5.4.5.
The session status was **failed**. The task summary reported **unknown** and the detailed NMR report status was **unavailable**.

| Exact input | Upload code |
| --- | --- |
| `6VLJ.pdb` | `co-pdb` |
| `6VLJ.cst` | `nm-res-ros` |

## Outputs and findings

Official download was **ConversionNotCompleted**. The available findings are in `work/validation-findings.json`.

- Geometry, torsion (6).

Failed stages reported by PDBj: convert_nmr_data. PDBj did not return a detailed NMR report.

See `work/manifest.json` for the recorded run and `work/validation-findings.json` for the retained findings.
