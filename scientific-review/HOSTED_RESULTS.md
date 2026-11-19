# Paired hosted conversion results

On 2026-11-19, 26 staged packets were submitted to [PDBj production](https://bmrb-extract.pdbj.org/) and [BMRB production](https://extract.bmrb.io/) in the OneDep workflow. The recorded file hashes, selectors and ordering match for all 26 pairs. The campaign included complete inputs, archival subsets, derivative controls and deliberately incomplete specimens. The [results ledger](hosted-results.csv) links the conversion IDs to the [case index](review-index.csv). Open a case's feedback record for the service-specific manifests, validation, logs and outputs. The final three pairs ran as targeted PIPP and PALES diagnostics.

| Deployment | Observed outcome |
|---|---|
| PDBj | 25 official ZIPs were retrieved. The 5LG9 ARIA peak-only conversion had a blocking validation result for missing mandatory restraints. Its coordinate preview and service responses are retained. |
| BMRB production | All 26 conversions failed during coordinate conversion. NMR processing aborted and the service returned no official ZIP. The case folders retain task logs and response evidence. |

**Operational parity failed for the staged workflow. Scientific cross-host parity remains untested.** BMRB production's coordinate logs report that MAXIT could not find installed dictionary files under `/opt/maxit/data/binary/` and failed to read the chemical component dictionary. The reported MAXIT and utils_nmr versions match PDBj's. The observed failure occurs before the format-specific NMR tests. The next comparable run needs BMRB production to process the identical staged packets after the dictionary issue is addressed. [2L9R BMRB model task log](cases/cns-2l9r/outputs/bmrb/C_8900019/diagnostics/log-convert_model.json)

## PIPP and PALES follow-up

| Case | PDBj result | BMRB production result |
|---|---|---|
| [5JYT / 30091 PIPP](cases/pipp-30091/feedback.md) | Conversion 8000338 preserved all 1,609 ordered 3D peak positions and signed intensities as STAR heights. The report flags unresolved peak assignments. | Conversion 8900042 failed at the MAXIT coordinate stage. |
| [5JYV / 30093 PIPP](cases/pipp-30093/feedback.md) | Conversion 8000339 preserved all 704 positions and signed heights in split STAR loops. Its NEF contains no peak rows. The report flags unresolved assignments. | Conversion 8900043 failed at the MAXIT coordinate stage. |
| [PALES mismatch](cases/pales-unmatched/feedback.md) | Conversion 8000340 reported sequence mismatches and produced one RDC row from 45 source rows. This was an intentional mismatch test. | Conversion 8900044 failed at the MAXIT coordinate stage. |

The PIPP tests used the shared NMRPipe/PIPP selector, one deposited 3D spectrum per study and same-study coordinate, shift and restraint companions. Equal numerical peak records establish a scoped preservation result. Full assignment and cross-format equivalence remain open.

## Reproducible findings from the PDBj outputs

| Case | Observation |
|---|---|
| 1PQX unified NEF | The new output again contains the 91-row sequence loop and omits **954 shifts, 1,544 distance rows and 178 torsion rows**. [Comparison](cases/nef-1pqx/validation/hosted-comparison.json) |
| 2L9R CNS | All 38 scoped direct restraints and all coordinate atom-site facts match. All 806 STAR shift rows remain, while 58 author methyl atom labels change. [Comparison](cases/cns-2l9r/validation/hosted-comparison.json) |
| 6R28 unified STAR | Counts remain 112 shifts and 701 distance members across 440 groups. The scoped exact comparison matches 111 shift records and 431 grouped restraints. Shift 22 changes HCS atom HCA to HA. Fourteen restraint endpoint atom labels change by literal record comparison. Review the atom aliases and group meaning. [Comparison](cases/star-6r28/validation/hosted-comparison.json) |
| 6NOM AMBER and GROMACS | The generated inputs agree on all 263 atom pairs and on r2/r3/r4 versus 10 × low/up1/up2 in Å. PDBj outputs contain the same 263 atom pairs, with at least one changed bound per interval. For example, an AMBER interval of 1.704–3.222 Å is 2.0–3.0 Å in the GROMACS output. [Record comparison](comparisons/6nom-derived-bounds.json) |
| 6SVC XEASY and SPARKY | All 1,411 XEASY and SPARKY list records match on the ordered ppm coordinates and signed volume. The compared literal residue and atom assignment fields also match. The XEASY result records 731 STAR shifts, while the SPARKY list records 374. The SPARKY save input contains 1,411 positions and its ZIP contains no peak rows. [Representation comparison](comparisons/6svc-peak-representations.json) |
| 8SG2 NMRPipe | The output STAR contains 375 peak rows. The report again identifies five unparsed companion distance restraints. [Feedback](cases/nmrpipe-8sg2/feedback.md) |
| 5LG9 ARIA peak XML | The service recorded a blocking missing-restraints result. This packet tests the response to an incomplete conventional OneDep upload. [Feedback](cases/aria-peaks-5lg9/feedback.md) |

The per-case `validation/hosted-comparison.json` records the submitted bundles, terminal outcomes, output inventories and whichever source comparisons are supported. Entry, list and row identifiers are traced where the comparison profiles map them. Equal counts or a downloaded ZIP do not establish preservation. The record-level issues above are input to the [reviewer decisions](decisions/reviewer-decisions.csv).

The CCPN PDBj attempt encountered a read error during the first upload. Its original session had no conversion ID when checked. A fresh attempt produced conversion 8000334. The collector recovered this conversion and the SPARKY save conversion from their original sessions after polling interruptions. Earlier attempts and recovered observations remain identified independently. Download acknowledgments were applied to reviewed, nonblocking findings for artifact capture. The 5LG9 rejection was left in place.
