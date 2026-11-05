# gromacs-expanded-topology

Same developer control with an expanded topology using ParmEd preprocessor and no user defines, consistent with the producer MDP. Reloaded original and expanded versions have identical ordered residue and atom names, atom types, charges, and masses for 168 atoms. The restraints are random.

Follow-up to `gromacs-distance-control`. Scientific review is pending.

## PDBj run

PDBj conversion **8000255** at `https://bmrb-extract.pdbj.org` was recorded on 2026-11-05 14:30:47 EST.
The workflow was `onedep` and the reported software versions were maxit 11.400, utils_nmr 5.4.5.
The session status was **failed**. The task summary reported **unknown** and the detailed NMR report status was **unavailable**.

| Exact input | Upload code |
| --- | --- |
| `conf.pdb` | `co-pdb` |
| `distance-restraints.itp` | `nm-res-gro` |
| `topol-expanded.top` | `nm-aux-gro` |

## Outputs and findings

Official download was **ConversionNotCompleted**. The available findings are in `work/validation-findings.json`.

- Geometry, rmsd_bond (1).
- Geometry, torsion (1).

Failed stages reported by PDBj: convert_nmr_data. PDBj did not return a detailed NMR report.

See `work/manifest.json` for the recorded run and `work/validation-findings.json` for the retained findings.
