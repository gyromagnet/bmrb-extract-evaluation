# 6svc-xeasy-shifts-onedep

Tests the same unchanged XEASY assignment table and topology in OneDep using matched 6SVC coordinates and CYANA restraints. This contrasts with the prior BMRB-only failure.

Follow-up to `6svc-xeasy-shifts`. Scientific review is pending.

## PDBj run

PDBj conversion **8000253** at `https://bmrb-extract.pdbj.org` was recorded on 2026-11-05 14:31:03 EST.
The workflow was `onedep` and the reported software versions were maxit 11.400, utils_nmr 5.4.5.
The session status was **failed**. The task summary reported **unknown** and the detailed NMR report status was **unavailable**.

| Exact input | Upload code |
| --- | --- |
| `6SVC.cif` | `co-cif` |
| `manual_shift_list.prot` | `nm-shi-xea` |
| `4_bundleShort.upl` | `nm-res-cya` |
| `manual_structure.pdb` | `nm-aux-pdb` |

## Outputs and findings

Official download was **ConversionNotCompleted**. The available findings are in `work/validation-findings.json`.

- Geometry, torsion (150).

Failed stages reported by PDBj: convert_nmr_data. PDBj did not return a detailed NMR report.

See `work/manifest.json` for the recorded run and `work/validation-findings.json` for the retained findings.
