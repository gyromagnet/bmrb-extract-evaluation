# nm-pea-bar

PDB 6SVC coordinates, BMRB 34432 STAR, and CYANA restraints extracted from the 6SVC archive. The original ARTINA SPARKY peak table was submitted through the generic header-table route without edits.

## PDBj run

PDBj conversion **8000234** at `https://bmrb-extract.pdbj.org` was recorded on 2026-11-05 13:52:26 EST.
The workflow was `onedep` and reported software versions were maxit 11.400, utils_nmr 5.4.5.
Execution status was **failed**. Scientific review is **pending**.

| Exact input | Upload code |
| --- | --- |
| `6SVC.cif` | `co-cif` |
| `bmr34432_3.str` | `nm-shi` |
| `4_bundleShort.upl` | `nm-res-cya` |
| `C13NOESY_assigned.list` | `nm-pea-bar` |

## Outputs and findings

PDBj download status was **ConversionNotCompleted**. The retained evidence is in `work/`.

The task summary reported **error** and the detailed NMR report status was **unavailable**.

- Geometry, torsion (150).

Found total 1 errors in NMR data Format issue: The spectral peak list file '4_C13NOESY_assigned.list' looks like a other restraint file. Please re-upload the spectral peak list file. The following issues need to be fixed before re-upload. [Syntax error as a other restraint file] line 1:26 no viable alternative at input: Assignment w1 w2 w3 ^ Found total 9 warnings in NMR data Total of 5 Unusual chemical shift found. Total of 4 Unusual/rare data found.

The detailed NMR endpoint returned HTTP 500.

See `work/manifest.json` and `work/validation-findings.json` for the run and report details.
