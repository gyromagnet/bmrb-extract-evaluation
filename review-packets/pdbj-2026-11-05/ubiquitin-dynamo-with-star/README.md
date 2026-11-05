# ubiquitin-dynamo-with-star

Isolates native experimental DYNAMO NOEs using deposited 1D3Z coordinates and BMRB 5387 shifts. All 998 shift atoms and the 76-residue sequence match exactly. Restraint residue identities match, and 5180 of 23034 restraint atom references need nomenclature reconciliation. The restraint bytes are unchanged.

Follow-up to `ubiquitin-dynamo`. Scientific review is pending.

## PDBj run

PDBj conversion **8000258** at `https://bmrb-extract.pdbj.org` was recorded on 2026-11-05 14:31:53 EST.
The workflow was `onedep` and the reported software versions were maxit 11.400, utils_nmr 5.4.5.
The session status was **completed**. The task summary reported **warning** and the detailed NMR report status was **Warning**.

| Exact input | Upload code |
| --- | --- |
| `1D3Z.cif` | `co-cif` |
| `bmr5387_3.str` | `nm-shi` |
| `noes.tab` | `nm-res-dyn` |

## Outputs and findings

PDBj returned `C_8000258_model.cif`, `C_8000258_nmr-data.str`, `C_8000258_nmr-data.nef`, `C_8000258_report.pdf`, `C_8000258_report.json`.

The original archive and the recorded submission command are in `work/`. 

- NMR warning, Anomalous chemical shift (7).
- NMR warning, Unusual/rare data (5).
- Geometry, close_contact (18).
- Geometry, torsion (2).
- Geometry, planes (37).

See `work/manifest.json` for the recorded run and `work/validation-findings.json` for the retained findings.

The downloaded STAR contains 998 assigned shifts and three distance-restraint loops referencing noes.tab. The loops contain 10,876, 609 and 27 rows, compared with 11,517 source table rows. The difference needs group-level reconciliation before claiming preservation. See `work/content-check.json`.
