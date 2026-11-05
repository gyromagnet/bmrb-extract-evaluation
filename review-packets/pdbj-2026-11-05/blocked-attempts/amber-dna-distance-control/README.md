# amber-dna-distance-control

Same AMBER developer control with its original &rst distance/angle table in place of the &align RDC table. Parsed atom references are within the 632-atom topology. A matching measured shift set is unavailable.

Follow-up to `amber-dna-control`. Scientific review is pending.

## PDBj run

PDBj conversion **8000256** at `https://bmrb-extract.pdbj.org` was recorded on 2026-11-05 14:31:11 EST.
The workflow was `onedep` and the reported software versions were maxit 11.400, utils_nmr 5.4.5.
The session status was **failed**. The task summary reported **unknown** and the detailed NMR report status was **unavailable**.

| Exact input | Upload code |
| --- | --- |
| `gcg.pdb` | `co-pdb` |
| `RST.allang` | `nm-res-amb` |
| `prmtop` | `nm-aux-amb` |

## Outputs and findings

Official download was **ConversionNotCompleted**. The available findings are in `work/validation-findings.json`.

- Geometry, close_contact (10).
- Geometry, rmsd_angle (4).
- Geometry, planes (3).

Failed stages reported by PDBj: convert_nmr_data. PDBj did not return a detailed NMR report.

See `work/manifest.json` for the recorded run and `work/validation-findings.json` for the retained findings.
