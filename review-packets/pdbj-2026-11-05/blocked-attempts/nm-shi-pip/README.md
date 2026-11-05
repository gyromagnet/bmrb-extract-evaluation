# nm-shi-pip

The original PIPP V4 HPr/EI assignment table was extracted unchanged from the publisher’s XIPP example installer without running it. Its originating experimental study is unverified.

## PDBj run

PDBj conversion **8000236** at `https://bmrb-extract.pdbj.org` was recorded on 2026-11-05 13:53:11 EST.
The workflow was `bmrbdep` and reported software versions were maxit 11.400, utils_nmr 5.4.5.
Execution status was **failed**. Scientific review is **pending**.

| Exact input | Upload code |
| --- | --- |
| `hpr_3dn.shifts` | `nm-shi-pip` |

## Outputs and findings

PDBj download status was **ConversionNotCompleted**. The retained evidence is in `work/`.

The task summary reported **error** and the detailed NMR report status was **Error**.

- NMR error, Missing mandatory content (1).

Found total 2 errors in NMR data Missing mandatory content: The mandatory loop '_Atom_chem_shift' is missing. Deposition of assigned chemical shifts is mandatory. Please re-upload the NMR-STAR file. Missing mandatory content: Deposition of restraints used for the structure determination is mandatory. Please verify uploaded restraint file, None, is consistent with the coordinates and re-upload valid restraint file(s).

See `work/manifest.json` and `work/validation-findings.json` for the run and report details.
