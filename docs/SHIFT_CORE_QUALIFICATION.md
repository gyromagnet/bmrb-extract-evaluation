# Explicit-assignment chemical-shift qualification core

Two constructed controls now qualify under **explicit-shifts-v1**. This is a
purpose-scoped scientific conversion result, not an experimentally measured
sample, archive-ready deposition, full dictionary certificate, or qualification
of the 66 historical official candidates. Machine-readable reports retain
`profile_qualified` separately from `full_deposition_qualified=false`.

The sources and transformations are under
[`test_files/qualification/shifts`](../test_files/qualification/shifts/).
The original synthetic NMR-STAR and restraint-containing NEF files remain
unchanged. The NEF derivative removes only its final distance-restraint frame;
all retained metadata, sequence and shift facts are unchanged. The STAR
source retains all six observations, names and molecular identities, while
adding declared entry/frame serialization identifiers, a diamagnetic state and
explicit missing markers for unavailable calibration/condition references.
All original and derivative hashes are in `provenance.json`.

## Profile contract

The profile admits one ALA/GLY peptide chain A and one chemical-shift list:

- Exact chain, residue, author-numbering, entity/assembly and list correspondence.
  Entry identifiers and frame serialization IDs may be normalized only while
  preserving the checked parent relationships. Dangling IDs are rejected.
- Explicit canonical atom assignments in the closed ALA/GLY atom vocabulary,
  matching element and NMR isotope, and unambiguous assignments. Unsupported
  ambiguity, pseudoatoms, wildcard names, additional lists or molecular systems
  do not receive a certificate under this profile.
- Authored ppm values with finite decimals, nonnegative uncertainties when
  present, and distinct `.` / `?` / numerical-zero states. Value and uncertainty
  decimal precision are retained. Alternative units or frequency-to-ppm
  conversions are outside this profile.
- Complete observation accounting, including identity, assignment, value,
  uncertainty and duplicate multiplicity. STAR observation IDs are retained;
  NEF has no source observation-ID column, so generated unique STAR row IDs
  may be renumbered. Molecular facts and multiplicities establish correspondence.
- Retained source metadata, sequence linking and variants, source-format/version,
  authored software/date/UUID metadata where provided, and derived isotope/list
  counts. Unexpected output data categories or populated unchecked shift fields
  prevent a pass.
- Two distinct completed native attempts with matching inputs and environment,
  native OK with zero warnings/errors, no internal-error diagnostics and intact
  generated artifacts. Each output must independently match the source profile.
  Bytewise repeatability is reported separately.

The checker uses an independent STAR tokenizer and frame/loop relationships;
converter reports are execution evidence, never the scientific oracle. Explicit
unknown calibration or condition metadata is not replaced with invented values.
Physical structure, protonation/terminal-state determination, experimental
calibration, sample preparation and whole-entry archival requirements are not
certified by these constructed conversion controls.

## Dictionary evidence and applicability

`data/shift-profile-references.json` in the installed evaluation package records
immutable official NEF and NMR-STAR dictionary URLs, Git blobs, byte lengths and
SHA-256 identities. The consulted NEF 1.1 blob is
`e2944ee6a735a072a3d623af3cc61c59fc6bd062`; the BMRB production dictionary
3.2.14.1 blob is `4316ffd4a0a9494fb050dfbde3dc9746e207afe3`.
No third-party dictionary redistribution is assumed.

The independent Spinbrycg dictionary audits check declared requiredness and
integer lexical types. The NEF derivative passes that bounded audit with no
issues. The corrected STAR fragment retains **two unresolved archival required
values**: `Sample_condition_list_ID` and `Chem_shift_reference_ID` are explicitly
missing because their underlying information is unavailable. Ten other missing
serialization fields in the original specimen were supplied in the derivative.
These remaining archival requirements are not waived for a deposition claim.
They are an explicit applicability boundary of this interchange-conversion
profile. No calibration or sample-condition observations were fabricated to
make an archive audit pass.

Full dictionary types/enumerations, complete archive categories and wider
scientific cases remain unqualified. The reference audit must not be described
as a full standard validator. The native runtime's resource versions are
recorded separately from these independently pinned documentation snapshots.

## Fresh evidence

`analysis/shift-core-v1-qualified/shift-core-qualification.json` contains the
source/output/manifest/checker/reference identities, all retained source fields,
execution environment and repeatability results for both seeds. Each passed
two distinct attempts; outputs were byte-identical within each packet.
There are six explicit STAR shifts and three explicit NEF shifts.

The tested converter image is
`sha256:99801e53d00e031de908a3fbb427ea25563be170f8cfb55b941939554255a6dd`
(`bmrb-extract/utils-nmr:qualification-20261030-v10`). It repairs two defects
found by this work:

1. Annotation generated foreign keys to absent sample-condition/reference
   frames. Missing metadata now remains missing.
2. Validation of NEF-derived molecular tables accessed a redundant absent
   `Chem_comp_assembly.Seq_ID`. It now uses the available canonical
   `Comp_index_ID` when that column is absent or missing, preserving the existing
   behavior when a sequence ID is explicitly present.

The guarded Python build verifies the exact admitted v9 base and byte-identical
native sources before reusing accelerators. It overlays the complete current
package and retains all science resources. V9 and the complete v9 campaign
remain available. No resource updater or hosted submission was used.

## Running the core

From the evaluation repository, choose a **new** output directory:

```sh
just shift-core build --evaluation-root . --out analysis/my-shift-core
BMRB_EXTRACT_BMRB_UTILS_NMR_IMAGE=bmrb-extract/utils-nmr:qualification-20261030-v10 \
  DOCKER_DEFAULT_PLATFORM=linux/amd64 just shift-core run --out analysis/my-shift-core
BMRB_EXTRACT_BMRB_UTILS_NMR_IMAGE=bmrb-extract/utils-nmr:qualification-20261030-v10 \
  DOCKER_DEFAULT_PLATFORM=linux/amd64 just shift-core run --out analysis/my-shift-core
just shift-core qualify --out analysis/my-shift-core
```

The two executions append distinct attempts. Qualification returns nonzero for
missing evidence, a single attempt, unsupported/contradictory facts, changed
input/output identities, environment differences, warnings or internal errors.
The official corpus and its 137 obligations retain their existing denominator.
These two seeds do not silently replace or qualify historical official packets.

## Tests and next exit

Corruption tests cover value/precision/uncertainty loss, missingness changes,
isotope/residue/atom reassignment, broken list/entity/frame/entry links,
observation loss and duplication, source-unit/ambiguity extensions, changed
metadata and derived counts. Positive metamorphic controls permit observation
reordering and renumbering of generated NEF observation IDs. Evidence tests
reject reused attempt IDs, changed images/inputs, tampered outputs, warnings and
hidden internal diagnostics.

The next structural milestone remains one independently justified, complete
matched source bundle with documented restraint semantics. The unresolved
BIOSYM producer settings in the 2MTX candidate must not delay choosing a
better-documented CNS/CYANA baseline. No shared synthetic geometry has been
promoted by this shift-only result.


Validation for this checkpoint: evaluation `just fix`, `just check` and
`just build` pass, with 277 tests, no skips and 73% coverage. An isolated wheel
installation outside the checkout builds byte-identical seed manifests and
qualifies the retained native evidence. This installed check is reanalysis of
those recorded native attempts, not an additional native conversion campaign.
The fork's full 135-test run has no failures or skips, and its focused/native
admission gate passes. No dependency was added to either project.
