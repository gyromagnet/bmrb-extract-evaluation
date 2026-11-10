# 6NOM NMRView residue-block candidate (unvalidated)

This is an **automatically prepared pre-review input candidate**, not a
qualified positive packet and not a downloaded input/output pair.

## Sources

- Original 158-row `6nom-ppm.out` under
  `blocked-attempts/6nom-nmrview-shifts/inputs/`
  (Git blob `55f583ed6af29740d74c3bda2033bc3e700a6957`).
- Original 6NOM one-letter 47-residue sequence in
  `blocked-attempts/6nom-nmrpipe-shifts/inputs/6nom-backbone-nmrpipe.tab`
  (Git blob `b5831e4deded937c68b96764b4a14d8efdaf841c`).
- Study accessions: PDB 6NOM and BMRB 30561, as documented in the
  original blocked-packet READMEs.

## Transformation

The original flat `residue.atom value flag` input is not in the
residue-block syntax required by the inspected upstream
`NmrViewCSParser.res_def_list` rule. The generated file
`6nom-nmrview-residue-blocks.out` groups original records by
residue and emits `RES_ID`, `RES_TYPE`, `SPIN_SYSTEM_ID`,
`HETEROGENEITY`, atom/shift rows and `END_RES_DEF`.

- All **158 original (residue index, atom name, decimal shift) triples**
  were copied verbatim (no added, discarded or duplicate triples).
- The **47 three-letter residue names** derive deterministically from
  the one-letter deposited sequence.
- `SPIN_SYSTEM_ID` is set to the residue index as format metadata,
  **not** a newly observed experimental spin-system assignment.
- `HETEROGENEITY 0` is a default format placeholder. Its scientific
  meaning has not been independently established. The original
  flat-file trailing flag was `0` for all 158 rows, but it has **not**
  been assumed to represent the same semantic field.
- No uncertainty measurements were introduced.

## Verification still required

1. Run the NMRView assigned-shift parser in the exact deployed-compatible
   `utils_nmr 5.4.5` runtime or a pinned equivalent, and inspect lexer
   errors, parser errors and returned shift records.
2. Compare all returned `(residue, atom, value)` triples to the source.
3. Confirm `SPIN_SYSTEM_ID` and `HETEROGENEITY` are harmless parser
   metadata in this format and accepted for the selected workflow.
4. If offline parsing succeeds, use the original 6NOM coordinate and
   restraint companions to assemble a new review submission candidate.
   Hosted tests remain separately authorization-gated.

The original failed PDBj conversion (8000264) and its evidence are
unchanged. The current upstream source can differ from deployed 5.4.5.
