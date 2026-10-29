# PDBJ-0001 — Four assigned-shift records absent from PDBj output preview

**Status:** Open / suspected scientific content loss; not yet proven as an upstream code defect.
**Recorded:** 2026-10-22
**Primary system:** PDBj (`https://bmrb-extract.pdbj.org`)
**Comparator systems:** BMRB (`https://dev.extract.bmrb.io`), local BMRB and PDBj-candidate profiles
**Category:** Scientific-data preservation / input validation / conversion behavior
**Severity:** Pending independent review. High investigative priority because the output preview appears to contain no assigned shifts for an input that explicitly contains four.

## Reproducibility metadata

- Fixture: `bmrb-extract-evaluation/test_files/synthetic/positive/chemical_shifts/nmr_star/assigned_shifts.str`
- Input size: 612 bytes
- SHA-256: `e60b4f421870ff3a83ecce82fd6239534b2149e8c9d2493861df36cbd50124f3`
- Declared submission mode: `bmrbdep`; uploaded file type `nm-shi`
- PDBj conversion ID: `8000200`
- PDBj reported processing date: 2026-10-21
- PDBj software: `wwpdb.utils.nmr.NmrDpUtility` 5.4.4; reported `NmrVrptUtility` v1.3.3; NMR CCD 2026-10-10; chemical-shift statistics 2026-10-14.
- Exact PDBj deployed container digests, runtime arguments, and worker resource characteristics: **unknown**.

## Independent inspection of the input

The source fixture explicitly contains one `loop_` with `_Atom_chem_shift.*` columns and four data rows:

| Row | Residue | Atom | Val | Val_err | Ambiguity_code |
| --- | --- | --- | --- | --- | --- |
| 1 | ALA 1 | HA | 4.210 | 0.020 | 1 |
| 2 | ALA 1 | HB | 1.390 | . | 2 |
| 3 | GLY 2 | HA2 | 3.850 | 0.020 | 1 |
| 4 | GLY 2 | HA3 | 3.920 | 0.020 | 1 |

These source facts were inspected directly in the checked-in fixture rather than inferred from a converter's report. This inspection **does not establish that the minimal fixture satisfies all mandatory metadata for deposition**.

## PDBj observed result

Read-only `/api/session`, `/api/progress`, `/api/nmr_preview`, `/api/output_files` and `/api/output_statistics` were queried using the saved consented session credential (not stored in this finding).

- Session status: `failed`.
- `convert_nmr_data` task status: `completed`.
- Native validation status: `Error` (not a silent accepted outcome).
- Report summary: `Found total 1 errors in NMR data Missing mandatory content: The mandatory loop '_Atom_chem_shift' is missing. Deposition of assigned chemical shifts is mandatory. Please re-upload the NMR-STAR file.`
- Reported output file: `C_8000200_nmr-data.str` (2,380 bytes), MD5 `68f01c8b69c553761987c862c009ef0a`.
- Reported JSON file: `C_8000200_report.json` (3,516 bytes).
- Output preview: available, assigned-chemical-shift subtype recognized in `sources`, but `chem_shift_saveframes=[]` and inventory entries have `rows=[]`.
- Output statistics: `chem_shift=null` and `chem_shift_summary=null`.
- Raw generated NMR-STAR and complete JSON report bytes: **not yet retrieved**. Ordinary `/api/download` was unavailable for the failed session. The metadata are **not** a substitute for content inspection.

## Comparison observations

| Execution | NMR utility | CS statistics | Native validation | Observed conversion time |
| --- | --- | --- | --- | --- |
| PDBj | 5.4.4 | 2026-10-14 | Error | ~17.23 s |
| BMRB | 5.4.1 | 2026-10-01 | OK | ~57.05 s |
| Local BMRB profile | 5.4.1 | 2026-10-01 | OK, 0 reported errors | 22.052 s |
| Local PDBj candidate | 5.4.4 | 2026-10-09 | OK, 0 reported errors | 38.406 s |

The local candidate is **not** an exact PDBj profile; the chemical-shift statistics release differs. The local and hosted workflows can also differ in supporting inputs, runtime and configuration. The earlier native `OK` results alone did not establish preservation, but the separate later local attempt above now provides independent evidence for the four compared source records. Timings are not controlled benchmarks.

## Independent local scientific preservation (2026-10-22)

A **new explicit-file, local-only** `bmrbdep` attempt
`58cc3712-5c5f-442e-9654-77f4511924c5` used the same
612-byte `assigned_shifts.str` input (`nm-shi`) for both installed
profiles, with no implicit supporting files. This is a **different
execution** from the failed PDBj-hosted session `8000200`.

- CLI conversion completed with native validation `ok` for both local
  profiles, reporting zero native errors and warnings.
- Twelve local artifacts (six per profile), their recorded sizes and
  SHA-256 digests, event stages and linked attempt ledgers were
  independently replayed and verified by the operator.
- The separate `scripts.corpus_shift_preservation` checker compared the
  original input to the retained `C_8000001_nmr-data.str` artifacts.
  Its source hash matched the submission manifest:
  `e60b4f421870ff3a83ecce82fd6239534b2149e8c9d2493861df36cbd50124f3`.

| Independent comparison | PDBj-local candidate | BMRB-local profile |
| --- | --- | --- |
| Input shift records | 4 | 4 |
| Output shift records | 4 | 4 |
| Matched records | 4 | 4 |
| Comparison fields | 12 | 12 |
| Reported numeric-precision changes | None | None |
| Result | `preserved` | `preserved` |

Compared fields were `ID`, `Entity_assembly_ID`, `Entity_ID`,
`Comp_index_ID`, `Seq_ID`, `Comp_ID`, `Atom_ID`, `Atom_type`,
`Atom_isotope_number`, `Val`, `Val_err`, and `Ambiguity_code`.
The output-only `Entry_ID` was listed as **unchecked** rather than
implicitly certified. The checker evaluates source-loop record accounting,
including row multiplicity and numeric precision, not all saveframe
relationships, deposition validity or output dictionary conformance.

The operator's transcript shows the checker exiting 0. The checker source
and its regression tests are being qualified separately on branch
`feature/independent-shift-preservation-20261022`; the latest repository
`just check` was not yet passing at this point because of a code-import
lint issue and a stale unit-test module reference.

**Implication:** The four observations are demonstrably preserved by
*both local profiles* under this explicit workflow. This narrows the
PDBj-hosted discrepancy to hosted deployment differences, workflow/options,
input handling, validation, reporting, or unobserved conditions; it does
**not** establish which cause is responsible. In particular, the
PDBj-local candidate does not exactly reproduce hosted PDBj resources.

## Interpretation and uncertainty

**Established:** The input contains four `_Atom_chem_shift` records, while PDBj reports that the loop is missing from its converted NMR data, and its preview does not expose chemical shifts. Native validation detected and reported a problem, so this observation does **not** establish a *silent* error.

**Unresolved:** Whether the data were discarded by parsing, upstream conversion, canonicalization, workflow configuration, an incomplete input schema, or preview/statistics interpretation. The PDBj raw output must be inspected before asserting that the loop is absent from the file itself. The input may legitimately be rejected as an incomplete deposition; rejection must be accurate, transparent and preserve diagnostic accountability.

**Not established:** Scientific validity of either local output; equivalence between systems; exact upstream source revision used by PDBj; causal role of `CS_STAT_REL`.

## Required resolution evidence

1. Independently validate input structure and required deposition context; classify any missing mandatory metadata.
2. Retrieve PDBj raw generated output and complete report via authorized read-only access, if available. Record HTTP failure/status if not available.
3. Extend the verified local four-record comparison to saveframe-level context, output-only `Entry_ID`, and native driver reports; assess relevant input metadata and validated output semantics independently of conversion status.
4. Trace PDBj input parse/merge/consistency-check operations to the first missing observation. Vary one version/configuration variable at a time using local pinned images.
5. Produce a minimal independently verifiable regression and a root-cause report. Close as confirmed defect, expected rejection, or inconclusive with evidence; never infer resolution from agreement of native status fields.

Related: [DESIGN.md](../../DESIGN.md), [STATUS.md](../../STATUS.md), [TODO.md](../../TODO.md).


## Source review (2026-10-29)

The original 612-byte fixture is now preserved byte-for-byte at
`test_files/synthetic/negative/chemical_shifts/nmr_star/legacy_saveframe_category.str`.
Its SHA-256 remains `e60b4f421870ff3a83ecce82fd6239534b2149e8c9d2493861df36cbd50124f3`.
It uses a legacy unqualified `_Saveframe_category`, omits modern framecode/list
links and represents an ALA methyl as one ambiguous `HB` observation. It is not
an independently qualified modern deposition fixture. The current positive
fixture uses modern saveframe metadata and six explicit atom rows. It is a
new input, not a replay of the historical four-row comparison.

Fresh local testing of modern shift metadata removes the missing-loop diagnostic.
That isolates a fixture defect, but does not prove what happened inside hosted
session 8000200. The source and output access limits above still prevent assigning
that hosted observation to an upstream implementation bug. See
[fixture qualification](../FIXTURE_QUALIFICATION.md) for current scope and limits.
