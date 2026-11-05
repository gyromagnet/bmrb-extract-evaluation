# gromacs-distance-control

GROMACS developer control with explicitly random restraints. The restraint block is the exact topology byte range [15124, 15517). ParmEd serialized the original 168-atom GRO coordinates to PDB. The complete topology and forcefield includes are retained. There is no assigned-shift companion.

Input provenance class **developer_control**. Scientific review is pending.

## PDBj run

PDBj conversion **8000249** at `https://bmrb-extract.pdbj.org` was recorded on 2026-11-05 14:21:45 EST.
The workflow was `onedep` and the reported software versions were maxit 11.400, utils_nmr 5.4.5.
The session status was **failed**. The task summary reported **unknown** and the detailed NMR report status was **unavailable**.

| Exact input | Upload code |
| --- | --- |
| `conf.pdb` | `co-pdb` |
| `distance-restraints.itp` | `nm-res-gro` |
| `topol.top` | `nm-aux-gro` |

## Outputs and findings

Official download was **ConversionNotCompleted**. The available findings are in `work/validation-findings.json`.

- Geometry, rmsd_bond (1).
- Geometry, torsion (1).

Failed stages reported by PDBj: convert_nmr_data. PDBj did not return a detailed NMR report.

See `work/manifest.json` for the recorded run and `work/validation-findings.json` for the retained findings.
