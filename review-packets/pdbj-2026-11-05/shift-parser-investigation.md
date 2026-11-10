# Assigned-shift parser investigation (2026-11-10)

**Purpose:** select authentic pre-review candidates for the five blocked
assigned-shift `upload_code` values without interpreting the failed hosted
sessions as proof of scientific invalidity.

## Source and version limits

- Blocked packets and their PDBj results are preserved under
  `blocked-attempts/`. The affected hosted sessions reported
  `utils_nmr 5.4.5` on November 5, 2026.
- Inspected `yokochi47/py-wwpdb_utils_nmr` main source as available on
  November 10. The inspected `NmrDpRemediationCs.py` identifies itself as
  `5.4.6`, and the repository does not expose an obvious 5.4.5 tag in its
  tag-ref list. **Do not infer deployed 5.4.5 behavioral identity from
  current main.** The exact image/source revision remains unpinned.
- Primary upstream files:
  `wwpdb/utils/nmr/NmrDpRemediationLegacyCs.py`,
  `wwpdb/utils/nmr/cs/*CSReader.py`,
  `wwpdb/utils/nmr/cs/*CSParser.py` and
  `wwpdb/utils/nmr/cs/*CSParserListener.py`.
- This is source inspection, not a successful execution of the ANTLR
  parsers, nor a new hosted submission.

## Explicit legacy-shift dispatch

Current `NmrDpRemediationLegacyCs.py` defines
`LEGACY_CS_READERS` with:

| Upload code | Reader | Main entry rule |
| --- | --- | --- |
| `nm-shi-ari` | `AriaCSReader` | XML `document`, interpreted by `AriaCSParserListener` |
| `nm-shi-npi` | `NmrPipeCSReader` | `nmrpipe_cs` |
| `nm-shi-vie` | `NmrViewCSReader` | `nmrview_cs` |
| `nm-shi-pip` | `PippCSReader` | `pipp_cs` |
| `nm-shi-xea` | `XeasyCSReader` | XEASY PROT grammar, `xeasy_prot` |

The table also maps `nm-aux-xea` to the XEASY reader. This source
provides direct evidence of reader implementation in the inspected
upstream tree, beyond frontend dropdown labels.

## Source-file findings

| Route | 6NOM candidate file | Source-level result | Next safe action |
| --- | --- | --- | --- |
| `nm-shi-ari` | `6nom-shifts-aria.xml` | Uses `chemical_shift_list/shift_assignment/spin_system/atom/chemical_shift`, paths explicitly handled by current ARIA listener; no obvious top-level syntax mismatch shown | Execute exact ARIA reader offline with pinned dependencies and inspect listener warnings/errors; do not rewrite values speculatively |
| `nm-shi-npi` | `6nom-backbone-nmrpipe.tab` | `DATA FIRST_RESID`, `DATA SEQUENCE`, `VARS RESID RESNAME ATOMNAME SHIFT` and `FORMAT` match the corresponding current NMRPipe grammar structure at the header level | Reproduce full parse, especially residue/sequence and FORMAT-field handling |
| `nm-shi-vie` | `6nom-ppm.out` | **Demonstrable structural mismatch:** file begins `1.C 172.522 0` (flat rows), but current parser's `res_def_list` requires `RES_ID`, `RES_TYPE`, `SPIN_SYSTEM_ID`, `HETEROGENEITY`, shift rows and `END_RES_DEF` | Derive a separately named candidate in the documented residue-block grammar using original numerical tokens and deposited residue identities, retain source and transformation ledger, then parser-test offline |
| `nm-shi-pip` | `6nom-shifts.pipp` | `SHIFT_FL_FRMT RES_SIAD` and `FIRST_RES_IN_SEQ` match current parser's `pipp_format` prefix; precise row acceptance untested | Run PIPP reader and compare output records before any changes |
| `nm-shi-xea` | `6nom-exact-shifts.prot` | Looks like five-column XEASY PROT data. Current listener returns without making shift rows when `hasPolySeq` is false; this **may** require validated companion sequence context, not necessarily new data | Test reader with and without matched sequence/structure context; inspect exact five-column grammar and error handling |

### Important interpretation

The NMRView mismatch is sufficient to reject the **current derived file as
a faithful example of the grammar accepted by the inspected upstream parser**,
but does not establish that a different native NMRView export cannot be
read. For the other four routes, a hosted `convert_nmr_data` failure without
a detailed report does not distinguish syntax failure from listener
validation, missing topology, runtime exception, or version drift.

Some shift-only BMRBdep trials reported a missing `_Atom_chem_shift`
loop. That is a server-side postconversion symptom, **not** independent
evidence that the source grammar was rejected.

## Proposed offline verification

1. Identify the deployed `utils_nmr 5.4.5` source/image digest and pin
   dependencies and CCD resources; compare dispatch/parser code to current
   main before relying on it.
2. In a scratch staging directory, call the exact five `*CSReader.parse`
   methods with original candidate bytes. Record lexer and parser errors,
   listener row counts, and row identities.
3. For NMRView, construct a traceable **candidate derivative**, not an
   overwrite: group the 158 original shift records by residue; use deposited
   BMRB 30561/6NOM residue identities and explicitly derived required
   metadata. Preserve original decimals exactly; record why any metadata
   fields are filled. Test before claiming coverage.
4. Add independent comparisons that the accepted candidate contains the
   same source (residue, atom, shift-value) triples and no unbacked data.
5. Preserve original failures. Only after offline acceptance consider an
   explicitly authorized hosted confirmation and review-bundle assembly.

No parser execution, bundle repair, or remote hosted submission is claimed
by this report.
