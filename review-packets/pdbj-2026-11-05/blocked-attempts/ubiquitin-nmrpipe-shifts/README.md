# ubiquitin-nmrpipe-shifts

Isolates the unchanged experimental NMRPipe shift table from the official DYNAMO demo. The shift table carries its own 76-residue sequence.

Follow-up to `ubiquitin-dynamo`. Scientific review is pending.

## PDBj run

PDBj conversion **8000259** at `https://bmrb-extract.pdbj.org` was recorded on 2026-11-05 14:31:28 EST.
The workflow was `bmrbdep` and the reported software versions were maxit 11.400, utils_nmr 5.4.5.
The session status was **failed**. The task summary reported **error** and the detailed NMR report status was **Error**.

| Exact input | Upload code |
| --- | --- |
| `csObs.tab` | `nm-shi-npi` |

## Outputs and findings

Official download was **ConversionNotCompleted**. The available findings are in `work/validation-findings.json`.

- NMR error, Missing mandatory content (1).

Found total 2 errors in NMR data Missing mandatory content: The mandatory loop '_Atom_chem_shift' is missing. Deposition of assigned chemical shifts is mandatory. Please re-upload the NMR-STAR file. Missing mandatory content: Deposition of restraints used for the structure determination is mandatory. Please verify uploaded restraint file, None, is consistent with the coordinates and re-upload valid restraint file(s).

See `work/manifest.json` for the recorded run and `work/validation-findings.json` for the retained findings.
