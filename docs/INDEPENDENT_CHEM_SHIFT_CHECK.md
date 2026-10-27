# Independent assigned chemical-shift preservation check

This is a narrow, independent **source-to-output observation check**, not a
replacement for NMR-STAR dictionary validation, a complete deposition
validator, or an assertion that two converter versions are equivalent.

The source of expected observations is the original NMR-STAR file,
**not** the converter's own error counts, progress API, output statistics,
or validation result.

The checked category and tag meanings are documented by the
[BMRB Atom_chem_shift dictionary](https://bmrb.io/dictionary/tag.php?tagcat=Atom_chem_shift)
and the [PDBj assigned-shift FAQ](https://bmrbj.pdbj.org/en/faq.html).

## Verify the previously captured four-row local attempt

Use the checkout containing `scripts/corpus_shift_preservation.py` and the
same adjacent evaluation fixture that was submitted. **This command does
not create a new conversion, contact a hosted service, or require Docker.**

```sh
uv run python -m bmrb_extract_evaluation.corpus_shift_preservation \
  --summary /tmp/bmrb-explicit-cli-smoke.json \
  --source ../bmrb-extract-evaluation/test_files/synthetic/positive/chemical_shifts/nmr_star/assigned_shifts.str \
  --output analysis/corpus-evidence/independent-shifts-58cc3712.json
```

The command verifies the original file's SHA-256 against the submission
manifest, locates exactly one retained `C_8000001_nmr-data.str` output
from each **local** profile's run ledger, and verifies each saved output
against its size and SHA-256 evidence. It then inventories all
`_Atom_chem_shift` rows in the source and in each output.

The result is printed as JSON. Exit status 0 means both local profiles
have complete accounting for all *compared* source columns. Exit 1 means
at least one profile has unaccounted, uncertain or unsupported data.
The JSON is also retained under `--output`.

**Do not re-run the converter just to retry this checker.** Preserve the
existing attempt ID, original bytes and output artifacts.

## Interpretation

| Result | Meaning |
| --- | --- |
| `preserved` | All source rows and duplicate counts match across the checked fields; no decimal precision change |
| `normalized` | Checked values match after explicitly defined integer/numeric normalization |
| `needs_review` | Numeric values are equal, but textual precision (significant trailing digits) changed |
| `unaccounted` | Source rows/columns are absent or changed, or additional output observations are present; review possible remapping/rejection |
| `inconclusive` | A source format, tokenization, list identity, artifact, or unsupported field prevents a defensible decision |

The focused lexer supports quoted values, comments, semicolon-delimited
STAR text, explicit `loop_`/`stop_` and arbitrary loop column order.
It compares row *multisets*, not positional row order. `.` (not
applicable), `?` (unknown), and `0` remain distinct. Decimal arithmetic
uses `Decimal`, not binary floating-point tolerances.

It accounts for the core named residue/atom fields, assigned values,
uncertainty, ambiguity, element/isotope and other explicitly listed
fields.
The official `_Atom_chem_shift.ID` is a unique integer row identifier,
not a disposable formatting detail. If present in the source it is checked
in the output, and duplicate, missing or altered IDs are reported rather
than silently ignored. ID remapping may be valid only when the new IDs
and all references to them can be independently traced; this checker
**does not** infer such remappings. Decimal, scientific-notation or text
values in integer fields are rejected as structurally inconclusive.
The dictionary types `Occupancy` as a code, not a floating-point number,
so it is compared literally. Original source fields outside the supported set yield
`inconclusive`; unexamined **output-only** fields are listed as
`output_unchecked_fields`. Multiple chemical-shift loops also yield
`inconclusive` until assigned-list identity mapping is implemented.
It does not assert complete preservation of saveframe-level metadata,
assignment list relationships, units/conditions, or other NMR content.

Even `preserved` means **only that the compared source observations
were accounted for in the checked outputs**. It does not establish
input validity, independent output validity, equivalence to deployed
PDBj/BMRB hosted instances, or resolution of PDBj session `8000200`.

## Qualification and evidence

Tests are in `tests/test_corpus_shift_preservation.py` and include
known-preserved, deliberately deleted, duplicated, changed, reordered,
truncated and precision-reformatted rows; identifier loss, invalid IDs,
invalid integer syntax, duplicate IDs and ID-preserving row permutations. They exercise input and output
inventory logic independently of upstream conversion code.

Run the repository's local gate:

```sh
just fix
just check
```

Check and review the **actual output report**, and then record its
attempt ID, source/output hashes and any omitted rows or unresolved
tags in the PDBj discrepancy finding. Keep the native validation
outcome and the independent preservation outcome separate.
