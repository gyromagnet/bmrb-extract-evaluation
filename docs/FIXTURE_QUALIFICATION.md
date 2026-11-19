# Fixture qualification and converter regressions

The official scope is a set of obligations, not a certificate that all candidate
packets are valid depositions. Qualification remains incomplete. A source-format
check, successful conversion, native validation, output preservation and physical
consistency are separate observations. In particular, the common synthetic model
is an atom inventory with constructed geometry. Adding polymer metadata does not
make that geometry a scientifically acceptable structure.

## Confirmed converter defects repaired in the fork

The fork is `gyromagnet/py-wwpdb_utils_nmr`, local branch
`fix/peak-parser-exptl-method`. Each repair has a regression test.

| Trigger | Defect | Repair |
| --- | --- | --- |
| Coordinates omit an NMR `_exptl.method` | Peak listener uses an undefined `exptlMethod` | Define the unknown default before reading metadata; retain actual NMR methods |
| Construct standalone XEASY reader without a translator | Default dependency is a tuple; `.set_remediation_mode` fails | Construct `NefTranslator` |
| Empty/all-missing saveframe list-ID column | Parent-tag repair indexes an empty Counter and crashes | Record `missing_data` and return failure without inventing an identity |
| Coordinate sequence has no author residue-name array | Coordinate/NMR comparison aligns the test sequence against itself | Use the coordinate reference sequence; reject false chain matches instead of clamping coverage |
| Rejected source has an unidentified content subtype | Native `null` violates its own required-object schema and hides the actual diagnostics | Represent unknown explicitly as nullable; retain object validation and count constraints |
| Required chemical-shift input is an empty list | An omitted-input check is bypassed and later source/type assumptions fail | Reject the empty required list at the same public input boundary as an omitted list; guard unidentified types in legacy validators |
| Minimal Entity_assembly loop omits nullable Experimental_data_reported | Annotation indexes an absent column and crashes | Add the nullable annotation column; mark only assemblies with observed experimental data |
| NEF/STAR translation uses `setLog()` without an output-report override | Translation clears the report path; later stages reload stale original-format metadata and may replace converted data | Retain the configured path in both translation directions; honor explicit overrides |

The backend's bundled v5 schema matches the fork's nullable-content correction.
The previously skipped `test_nmr_str2str_deposit_cleaned` now runs: its historical
input contains anomalous chemical shifts, so it asserts rejection, retained
anomaly diagnostics, no internal error and an available generated artifact.
An artifact is deliberately not treated as a valid deposition.

The fork's `Dockerfile.qualification` freezes the installed science-resource base
by digest and installs pinned test tools. `just image-source-check` rejects a stale
runtime before tests run. `just build-docker` includes the complete current NMR
package, replacing the earlier single-file overlay. It tags the result
`bmrb-extract/utils-nmr:local-fork`, the evaluation checkout's local default.
This is local qualification on Python 3.14 and Linux amd64, not certification of
all supported Python versions or hosted deployments.

## Producer contracts reviewed

Original malformed or misleading examples are preserved under
`test_files/synthetic/negative/`; historical packet directories are immutable.
Rebuild a fresh directory after changing fixture bytes or the case catalog.
Documentation-derived examples remain synthetic, not actual producer runs.

| Family | Review and repair | Remaining qualification |
| --- | --- | --- |
| XEASY peaks | Required dimension header; 3D rows have all three assignment-number columns; zero means unassigned | Producer execution, axis metadata and assignment correspondence |
| NMRView peaks | Six-line header, per-dimension columns and separate volume/intensity fields | Original-program acceptance and independent record extraction |
| ARIA spectrum XML | Nested volume, intensity, proton and heteronuclear shift elements replace invented flat fields | XML schema, assignment relationships and producer execution |
| CCPN peaks | Documented table header and column ordering replace invented F1/F2 labels | Exact assignment dialect and producer execution |
| NMRPipe peaks | VARS/FORMAT declarations, row widths and numeric types independently checked | Peak units, assignment and producer execution |
| DYNAMO restraints | Documented `RESID_I`, `ATOMNAME_I`, GROUP, bounds and weights replace invented columns | Ambiguous-group preservation and physical geometry |
| PALES RDCs | Documented two-atom columns, Hz couplings, errors and weights replace invented names | A matched alignment medium/tensor, geometry and original-program acceptance |
| TALOS predictions | Full original-version summary columns, sequence, interior residues and Good classifications | Actual prediction provenance, torsion consistency and prediction-to-restraint semantics |
| NMR-STAR shifts | Modern saveframe category/framecode, entity/assembly definitions and explicit list pointers; ALA methyl specified as three equivalent explicit protons with ambiguity code 1 | Complete entry/deposition metadata and broader ambiguity/list preservation |
| CNS / XPLOR | Bounded assign/OR selection checks; unsupported selections fail closed | Pseudoatoms, all ambiguity semantics, weights, bounds and physical geometry |
| CYANA | Bounded upper-distance row checks | Lower/upper pairing, weights, naming, NOA dialect and physical geometry |
| SPARKY | Native text candidates retained | Independent producer syntax/assignment checks; ornament candidate remains blocked |
| ARIA restraints | Existing `.assign` is a CNS-style table. Three complete archived 2BUG `p/a/c` groups are now retained and accepted in matching context | Full report, assignments, naming, warnings and physical consistency remain unqualified; do not broaden the parser to accept the mislabeled fixture |
| PONDEROSA | Candidate retained with uncertain producer dialect | Original producer documentation and a genuine output example |
| PIPP | No dedicated peak reader or selector has been established | Retained required-but-blocked; `nm-pea-pip` identifies NMRPipe, not proof of PIPP support |
| AMBER / GROMACS / CHARMM | Numeric atom references and topology prerequisites retained | Complete matching topology/index mappings; no unrelated model substitution |
| BIOSYM / ISD / SYBYL | Simplified candidates are rejected by the pinned native readers | Original producer syntax and genuine source bundles; parser rejection alone does not prove a converter bug |
| ROSETTA | Documented constraint-file concepts inspected; parent-list crash reproduced and repaired | Units, residue mapping, torsion and physical consistency |
| NEF | Add required potential, weight and metadata fields to the modern synthetic input; pinned independent requiredness/integer checks pass | Full dictionary relationships, sequence/assignment/restraint semantics and deposition qualification |

Primary references:

- [XEASY format](https://www.cyana.org/wiki/XEASY_peak_list_file),
  [NMRView example](https://www.cyana.org/wiki/NMRView_peak_list_file), and
  [CYANA distance restraints](https://www.cyana.org/wiki/Distance_restraint_file).
- [ARIA spectrum](https://aria.pasteur.fr/documentation/input-format/version-2.3-1/spectrum)
  and [ARIA output types](https://aria.pasteur.fr/documentation/use-aria/version-2.1/results-analysis).
- [CCPN peak table](https://sites.google.com/site/ccpnwiki/home/documentation/ccpnmr-analysis/popup-reference/peaks-peak-lists).
- [NMRPipe tables](https://spin.niddk.nih.gov/bax-apps/NMRPipe/table/),
  [DYNAMO](https://spin.niddk.nih.gov/bax-apps/NMRPipe/newdocs/dynamo/),
  [PALES](https://spin.niddk.nih.gov/bax/software/PALES/), and
  [original TALOS](https://spin.niddk.nih.gov/bax/software/TALOSORIG/).
- [NEF 1.1 specification](https://github.com/NMRExchangeFormat/NEF/tree/master/specification/v1_1),
  [NMR-STAR dictionary](https://bmrb.io/dictionary/tag.php),
  [XPLOR distance restraints](https://nmr.cit.nih.gov/xplor-nih/xplorMan/node389.html),
  [Rosetta constraints](https://docs.rosettacommons.org/docs/latest/rosetta_basics/file_types/constraint-file), and
  [GROMACS restraints](https://manual.gromacs.org/2022/reference-manual/functions/restraints.html).

The independent NEF audit used the pinned consortium dictionary blob
`e2944ee6a735a072a3d623af3cc61c59fc6bd062` and checked declared requiredness
and integer lexical types. It passes for the repaired fixture. Category
relationships, other scalar types/enumerations, scientific atom semantics and
full deposition acceptance remain outside that profile. Its optional global
required-category mode is not a complete oracle for an entry without spectra.

## Independent checks and evidence

`just packet-source-audit` verifies source hashes and selected documentation-based
syntax contracts, and checks direct unambiguous distance upper bounds against the
supplied coordinates. It refuses unsafe paths. Ambiguous averaging, unknown
nomenclature, unsupported source dialects, full dictionaries and physical chemistry
remain unverified. It never promotes this bounded audit to full qualification.

`just packet-semantics` compares an implemented subset of shifts, 3D XEASY peaks,
CNS/CYANA distances and coordinate atom inventories against actual output. It
reports unchecked properties explicitly. `pass` refers to that subset;
`qualified` remains false. With `--evidence`, it additionally requires the exact
attempt's input roles/hashes and output artifact hashes, clean conversion events
and clean native validation. The shift accounting oracle can recover a redundant missing Entity_ID only through a unique Entity_assembly link in one data block; conflicting explicit values and unknown `?` remain unchanged. It preserves `.` and `?` separately and does not use
file suffixes alone as producer-format evidence. Other peak formats, normalized
pseudoatoms and ambiguous group transformations need additional independent
oracles. Differences there are findings, not automatically converter defects.

```sh
cd /Users/josephcourtney/code/py-wwpdb_utils_nmr
just build-docker
just fix
just test

cd /Users/josephcourtney/code/bmrb-extract-evaluation
just corpus-build analysis/my-qualification-packets
just packet-source-audit --out analysis/my-qualification-packets \
  --report analysis/my-qualification-packets/source-audit.json
DOCKER_DEFAULT_PLATFORM=linux/amd64 just packets run \
  --out analysis/my-qualification-packets --instances bmrb_local
```

The source audit exits nonzero for unqualified inputs. The native runner exits
nonzero for blocked cases or failed validation. Inspect each packet's
`runs.jsonl`, source audit and actual retained outputs. Neither exit status nor
`run-results.json` alone proves scientific correctness. No hosted submissions
are part of these commands.

## Archived source probes

`just collect-packets --only 2MTX 6YEG --out analysis/real-source-packets`
retains matching RCSB coordinates, BMRB entries and the vendored extracted
BIOSYM/ISD restraint specimens. These remain candidates. The archival Grid
extractions are not claimed byte-identical to original uploaded files.

A local v7 2MTX probe with its BMRB entry finished with zero native errors and
four warnings. Direct inspection now establishes that the original BMRB 25190
entry has 134 shifts and no restraint loops. The previous claim that it contained
processed restraints came from converter-merged content and was incorrect. The
probe remains a reader/workflow observation pending independent qualification.
A 6YEG probe finished without a runtime failure but reported sequence mismatches
and other native errors. The NMR and coordinate sequences have different terminal
tags and numbering; correspondence requires explicit review before qualification.
Neither outcome justifies replacing a synthetic positive automatically.

The complete 455-row `5NIQ_Peptide14_restraints.txt` table is now retained under
`scraped/restraints/sybyl/`, with a companion provenance JSON. Two archive
responses contain the same table through the explicit mapping-section boundary;
both responses truncate later in that mapping section. The v8 workflow reports
a SYBYL syntax error at `GLU1'.HA`. Its modified-residue interpretation and
original producer validity remain unresolved. The identifier has not been
rewritten, and the parser has not been broadened to guess its meaning.

The first three complete `p/a/c` groups from the 2BUG archive are retained under
`scraped/restraints/aria/2BUG_first_three_complete_groups.mr`, with extraction
provenance. The archive response truncates later; this is an intentional excerpt,
not the complete uploaded file. With 2BUG coordinates and BMRB 6696, the v8
workflow completed with zero native errors and 18 warnings. The warnings and
assignment/physical relationships still need review.

## Completed local checkpoints

The v7 and latest v8 campaigns (`analysis/qualification-20261029-v8/`) each executed 52 packets
and retained 14 blocked candidates: 33 native OK, 11 warnings and 8 errors.
Two native errors belong to intentional negative controls. There were no runtime
or report-analysis failures. All 50 separately supplied shift inputs matched the
13-field accounting profile; nine packets matched the broader implemented record
subset. The source audit still reports 43 failed and 23 unverified candidates;
none is fully scientifically qualified. Both campaigns retain separate immutable input snapshots and per-attempt artifacts.
The v8 campaign used one recorded converter image,
`sha256:f81281661d60d9c93c7636fc7fa5881d36e12abf2fa01d8cf844e5b18aac20b9`.
Its dialect-aware independent syntax pass accepted 232 STAR/CIF files; the
CHARMM .str script was correctly excluded from STAR interpretation. Syntax
acceptance does not certify dictionaries, producer semantics or physical validity.

The v7 full fork suite passed 126 tests with no skips. The current v8 suite has
128 tests, including explicit empty-required-input and unknown-restraint rejection
checks. The full v8 suite passed all 128 tests with no skips (717.590 seconds). The evaluation checkout passed 155 tests,
its architecture/scope gates and package build. The backend schema checkpoint
passed 43 tests. Expanded Spinbrycg tests passed 494 tests with two optional
reference-version tests skipped; both pinned reference-oracle workflows passed
separately. These are local results, not hosted or original-program certification.

The original malformed XEASY probe, run with the repaired supporting inputs,
reports exactly three expected missing-height/volume errors and no auxiliary
input errors. Its harness now uses the final attempt ledger row and exact native
error count; changing file mtimes or adding unrelated errors cannot select a
stale success. Evaluation test coverage increased from 67% at starting commit
`54b1e2c` (120 tests) to 68% (155 tests), measured in separate checkouts.

## Remaining corpus work

Replace the common geometry with provenance-linked, scientifically matched source
bundles before treating these candidates as valid positive depositions. The
current model has direct restraints that span tens of angstroms but impose upper
bounds around 5 angstroms. Do not fix that contradiction by silently changing
restraint values, weakening validation or teaching parsers invented dialects.

Acquire original producer examples for unverified dialects; establish topology
mappings; certify full dictionaries and numerical/ambiguity preservation; and
isolate negative controls from unrelated auxiliary-input errors. All missing and
blocked obligations stay in the official denominator. Unit-suite success does
not close these scientific gaps.


## Matched-source stage 1

The offline [2MTX candidate](../test_files/matched/2mtx/README.md) now retains the
original coordinate and BMRB source bytes, the complete archival naming display,
and the BMRB nomenclature table with hashes and URLs. `just matched-bundle`
verifies source identities, a bounded identity shifts/metadata view, reciprocal
PDB/BMRB cross-references and explicit molecular links before preparing a new
immutable candidate. Unsupported data categories are rejected rather than
silently stripped. Its 134 shifts resolve to 133 exact names plus the archival
MET 1 H-to-H1 correspondence. All 162 archived map positions match the deposited
model within the documented combined printed-rounding tolerance.

`just biosym-geometry` independently reads the documented Wattos Discover numeric
layouts and BMRB residue-specific prochiral correlations. For these source bytes,
it retains 143 records: 102 distances, 19 torsions, 21 chirality records and one
mixing-time record. Of 86 supported exact-atom observations, 49 lie within bounds
and 37 violate them: 22 distance violations (maximum 0.3967 angstrom) and 15
torsion violations (maximum 0.8356 degree). The other 57 records remain
unverified: 35 wildcard distances, 21 chirality records and one mixing-time row.
No bounds or shifts were changed. These observations do not establish the
producer's averaging, force functions, absolute chirality or physical fit.

The numeric layout reference is the independently maintained
[Wattos Discover grammar](https://github.com/bmrb-io/wattos/blob/a0f81655796df5a9d1961fee4ee924cef0d4e2ac/wattos/src/Wattos/Converters/Discover/DiscoverParserAll.jj);
atom correlations use the retained [BMRB table](https://bmrb.io/ref_info/atom_nom.tbl).
Neither reference establishes every BIOSYM producer/version behavior.
Stage 1 remains open until unresolved semantics and native warning dispositions
are independently justified. The official synthetic packets have not been
replaced or promoted to qualified positives.

Reading the final conversion phase exposed two diagnostic defects: the backend
previously analyzed an earlier phase, and the fork's report schema rejected
unknown output titles, unavailable analysis summaries and unknown assembly
metadata. The backend now aggregates initial-input and final-output diagnostics,
deduplicating identical items. Final-only analysis was also insufficient: the
intentional ambiguous-restraint rejection disappeared after its input was
excluded from the final output. A final-only campaign was explicitly interrupted
and retained rather than mixed with a changed client. The fork and bundled client
schema represent those observed unknown informational fields as null, retaining
all existing constraints on present values. Required scientific input failures
remain errors. The first final-report campaign is retained as a failed analysis
checkpoint; corrected-schema reanalysis is distinct from fresh native execution.


The fresh matched-source native attempt completed with zero errors. Each phase
reports the same four visible rare assignments plus the documented terminal H/H1
naming warning. Aggregation retains eight visible phase occurrences because
the report items name different source/output files; these are four assignment
issues, not eight distinct observations. Only exactly identical diagnostic items
are deduplicated, without guessing cross-file identity. The 134 shift observations and 322 coordinate atoms
match the bounded inventory profile. The strict 13-field checker is inconclusive
because the original entry includes additional author/identifier columns. A
molecular-key comparison (not row order) also finds 24 methyl-proton author names
normalized from grouped MB/MG/MD forms to individual canonical names. This needs
an explicit preservation/normalization contract, not an assumption of full
fidelity. Restraint preservation remains outside the implemented profile.


The repaired malformed-XEASY negative regression also passes against the
multiphase backend: conversion reaches validation, all three missing-height/volume
errors are attributed to the preserved malformed peak input, and no unrelated
auxiliary-input errors occur. This remains a single-cause negative check, not a
qualification of its supporting model.

The available original Discover manual is release 95.0/3.00 (October 1995),
whereas the archival upload does not establish its producer release. Its
[restraint command](https://www.uoxray.uoregon.edu/local/manuals/biosym/discovery/Btcl/Commands/restraint.html)
documents several force functions, and its
[pseudoAtom command](https://www.uoxray.uoregon.edu/local/manuals/biosym/discovery/Btcl/Commands/pseudoAtom.html)
supports centroid and weighted constructions. Those capabilities do not identify
the settings used for this submitted file; no averaging formula or force model
has been inferred from the mere presence of a wildcard.


## Fresh multiphase campaign

`analysis/qualification-20261030-multiphase/campaign-summary.json` binds the final
52 executable attempts and 14 capability/prerequisite blockers to packet hashes,
actual output evidence, checker sources and the unchanged v8 converter image.
There are seven native OK, 37 warning and eight error outcomes, with zero runtime
or report-analysis failures. Both phases contribute diagnostics; final-only and
earlier initial-only campaigns are retained as separate historical checkpoints.
All 50 separate shift inputs match the bounded 13-field profile. The broader
checker requires native OK as well as supported record subsets, so only one
packet meets its combined pass criterion after final-phase warnings are retained.
That change must not be interpreted as newly lost shift data.

Six error packets are positive-intent reader/fixture candidates (ARIA, BIOSYM,
ISD and SYBYL); two are intentional negatives. Source qualification remains
43 failed, 23 unverified and zero qualified. No positive scientific packet has
been replaced from this incomplete baseline.

A subsequent harness repair makes skipped/incomplete checks and empty selections
fail rather than exit successfully. The campaign's 52 conversions all completed;
its 14 blockers already returned failure. This exit-status repair does not change
its native results. A first isolated-wheel check used the data subdirectory in
place of the repository root and exposed the false-success skip; the corrected
root produced a real successful dry-run, and skipped-check regressions now guard
against repeating that acceptance mistake.


## Full rebased v9 campaign

The [v9 packet-by-packet review](https://github.com/gyromagnet/bmrb-extract-evaluation/blob/3840fd7bac8489d31f57210ee8022080c179ca2f/docs/CORPUS_QUALIFICATION_V9.md) supersedes the native
full-campaign counts as current evidence. It retains all historical snapshots.
All 66 candidates were selected: 52 executed and 14 blocked. The seven OK,
37 warning and eight error outcomes are unchanged from v8; six errors belong to
positive-intent reader candidates and two to intentional negative controls.
There were no runtime/report-analysis failures. All 50 separately supplied shift
inputs pass the bounded 13-field accounting profile.

Independent review reports 38 failed / 28 unverified / zero qualified candidates.
The former 43/23 classification conflated unsupported CNS/XPLOR constructs with
invalid source syntax. The repaired audit preserves those constructs as unknown
and continues checking other files. Independent entity-safe XML parsing confirms
the deliberately malformed XML control. Native rejection is correctly attributed
to that input, but its supporting geometry still has an unrelated conflict.
Neither negative control has been promoted to a positive scientific fixture.

Evaluation validation: 235 tests, no skips with the fresh packet directory
explicitly configured, 71% coverage, architecture and official-scope checks, and
package build. These checks do not establish original-program or full scientific
qualification. The report records per-packet actions and source/output limits.
