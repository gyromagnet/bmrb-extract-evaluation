# amber-dna-control

Official AMBER DNA regression control with the accompanying 632-atom topology and coordinates. An experimental deposition and matching assigned-shift file remain unverified.

Input provenance class **developer_control**. Scientific review is pending.

## PDBj run

PDBj conversion **8000248** at `https://bmrb-extract.pdbj.org` was recorded on 2026-11-05 14:21:37 EST.
The workflow was `onedep` and the reported software versions were maxit 11.400, utils_nmr 5.4.5.
The session status was **failed**. The task summary reported **unknown** and the detailed NMR report status was **unavailable**.

| Exact input | Upload code |
| --- | --- |
| `gcg.pdb` | `co-pdb` |
| `RST.dip` | `nm-res-amb` |
| `prmtop` | `nm-aux-amb` |

## Outputs and findings

Official download was **ConversionNotCompleted**. The available findings are in `work/validation-findings.json`.

- Geometry, close_contact (10).
- Geometry, rmsd_angle (4).
- Geometry, planes (3).

Failed stages reported by PDBj: convert_nmr_data. PDBj did not return a detailed NMR report.

See `work/manifest.json` for the recorded run and `work/validation-findings.json` for the retained findings.
