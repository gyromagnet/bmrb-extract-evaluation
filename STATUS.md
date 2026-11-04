# Evaluation status

## Local stage code qualified; pinned PDBj image absent (November 4, 2026)

The latest `just fix` completed Ruff formatting and lint,
`ty`, and the full test suite: **373 passed, one skipped**
with 75% aggregate coverage. This includes both added
correlation-applicability regressions. The `just check`
architecture/scope gates were not shown in that run, so
the latest changes have not yet passed the full gate.

The runtime has recovered: `docker context show` selected
`orbstack`; Docker client and Linux daemon both report
version `29.8.2`. The server platform is `linux/arm64`.
However, `docker image inspect
bmrb-extract/utils-nmr:pdbj-2026-10-14` returned
**No such image**. This pinned local PDBj converter image
is **not installed in the selected OrbStack context**.
It is not evidence that the actual PDBj hosted image
or converter has this version.

For `e03`, the local converter requests the NMR image
but does not need a MAXIT image, since its coordinate
input is already mmCIF. No local conversion or
source-to-generated-output scientific validation has
yet succeeded. The next operation is to inventory
installed NMR images and their image IDs/digests, not
blindly retag or pull a different image as
`pdbj-2026-10-14`. If an authorized alternative
image is available, use the explicit
`BMRB_EXTRACT_PDBJ_UTILS_NMR_IMAGE` override and
record its exact identity as a **different experimental
profile**. `bmrb_local` can also be used for a
separately identified local-fork comparison if its
configured NMR image exists.

See [STAGED_FILE_CONVERSION_QUALIFICATION.md](docs/STAGED_FILE_CONVERSION_QUALIFICATION.md)
for the bounded image discovery and preflight checks.

## Staged qualification: source correspondence passes, synthesis still pending (November 4, 2026)

The `peak-xeasy` staged local source audit (case `e03`, coordinates
plus chemical shifts) passed the **bounded, explicit-label**
coordinate–shift join: 191/191 shift records uniquely matched
340 coordinate atom identities, with zero incomplete,
ambiguous or unmatched identities. Both CIF and NMR-STAR
sources passed their supported lexical/loop checks and
packet input hashes matched. This **does not** establish
full producer syntax, experimental validity, deposition
dictionary compliance, or successful output synthesis.
The auditor returned `unverified` with exit 2 as designed,
because no generated outputs had been supplied.

Following the matrix planner refactor, `just stage-test`
passed 18 tests. A subsequent `just fix` ran Ruff format
and lint, `ty`, and the full test suite successfully:
**371 passed, one skipped, 75% project coverage**.
`just check` after that formatting fix (including
architecture and scope gates) has **not yet been observed**.
New regression tests now distinguish genuinely absent peak
and restraint inputs (`not_applicable`) from unsupported
correlation semantics and reject using the original model
as purported converted-coordinate output. Those latest
changes also await local qualification.

The prior `e03` Docker attempt failed before conversion:
`RuntimeError: Docker daemon is not reachable`. An
attempted subsequent Docker diagnostic command had no
captured output from the user's terminal history; whether
Docker is currently running is therefore **unknown**.
Do not classify this as an NMR converter failure.
Review the selected Docker context, daemon and the pinned
`pdbj` local image tag before running e03 into a fresh
evidence directory. No successful generated NMR-STAR
or mmCIF output has yet been examined.

## Stage matrix first run: offline tests pass; native conversion blocked (November 4, 2026)

The generated `peak-xeasy` plan contains six expected cases:
model-only, shifts-only, model+shifts (`e03`),
add CNS restraints (`e04`), add XEASY peaks (`e05`),
and combined synthesis (`e06`).
The new stage tests passed 18/18. Full `just check`
was blocked by two Ruff structural limits on `build_matrix`
(complexity 15 vs 10; 16 locals vs 15); formatting was
also dirty after autofix. The planner has now been split
into smaller methods rather than suppressing those rules.
This new refactor is **not yet locally qualified**.

The first `pdbj_local` execution of `e03` stopped at
`environment.images` because the local Docker daemon
was unreachable. `execution_status` and
`validation_status` are both unknown; **no actual NMR
conversion or output-preservation experiment ran**.
The attempt must not be counted as converter failure.
Next check Docker context/daemon and configured image
availability before rerunning in a fresh evidence directory.
See [STAGED_FILE_CONVERSION_QUALIFICATION.md](docs/STAGED_FILE_CONVERSION_QUALIFICATION.md).

## Local staged file/conversion qualification (November 4, 2026)

A new **local-only** workflow targets the next scientific questions
without depending on the broken hosted NMR validation presentation
endpoint. `staged_matrix.py` plans bounded single-file and
minimum-support conversion experiments, then incremental
coordinate/shifts + restraint/peak/topology additions and full
synthesis; it materializes packet subsets with the parent manifest
hash and never submits remotely. Docker execution requires
`--execute --allow-local-execution --only eNN`, and only explicit
local profiles are accepted.

`stage_qualification.py` separates independent per-file source
checks, source coordinate/restraint consistency, explicit
chemical-shift/coordinate atom correspondence, and generated
output preservation using the existing semantic checker. Missing
hydrogens or undefined chain/assembly mappings remain unverified
for ordinary source packets; generated synthetic reference atoms
may be checked strictly. Unsupported peak-to-shift assignment
semantics do not receive a false pass. The source-vs-output
stage requires real generated files and may bind them to retained
attempt artifacts; original source files are rejected as
purported outputs.

See [STAGED_FILE_CONVERSION_QUALIFICATION.md](docs/STAGED_FILE_CONVERSION_QUALIFICATION.md)
for the staged tests, CLI commands, baseline/addition comparisons
and stopping criteria. The new modules and hermetic regression tests
have been committed but **have not yet been qualified by the
user's local Ruff/ty/pytest check or a Docker conversion**.
No positive scientific deposition is claimed.

## Isolated PDBj NMR validation API failure (November 4, 2026)

The existing negative session returns HTTP **500** from
`GET /api/nmr_validation` but HTTP **200** from
`/api/progress`, `/api/nmr_preview` (available),
`/api/output_statistics` (available), `/api/output_files`
and `/api/log`. This isolates the server issue to validation
diagnostic presentation rather than a missing complete report.
Upstream `_nmr_describe` tests for `'Syntax error'` but calls
`desc.index('[Syntax error]')`: unbracketed syntax-error text
causes a deterministic `ValueError`. This matches a phrase
observed in the case's NMR log, but the deployed exception
and exact serialized report row remain unconfirmed.
See [PDBJ-0003](docs/findings/PDBJ-0003-nmr-validation-500.md)
for the minimal upstream correction and regression cases.
Do not resubmit the packet to investigate this read-only failure.

## Three-site version check and browser runner qualification (November 4, 2026)

All three sites returned HTTP 200 for public `/api/health` and
`/api/versions`. PDBj and BMRB development advertise
`utils_nmr=5.4.5` and `ccd_co/ccd_nmr=2026-10-31`.
BMRB production advertises `utils_nmr=5.4.4` and
`ccd_co/ccd_nmr=2026-10-24`; maxit 11.400,
cs_stat 2026-10-28 and PDBx dictionary 5.418 match
everywhere. These labels do not pin runtime image digests
or prove functional health. Development still asks users
not to submit and had failed to issue a consent token
during capture. No new scientifically comparable conversion
has been performed.

The consent-navigation/maintenance runner changes qualified
locally: `just check` 353 passed, one skipped (75% coverage),
27 browser smoke/packet tests passed and 17 runner unit
tests passed; Ruff, `ty`, architecture and all 137 scope
requirements passed. The next operation is a read-only
PDBj diagnostic endpoint comparison for the existing
`nmr_validation` HTTP 500, not another hosted submission.
See [docs/TIERED_QUALIFICATION.md](docs/TIERED_QUALIFICATION.md).

## BMRB development cross-instance attempt blocked before upload (November 4, 2026)

A first BMRB development browser attempt ended `automation_error`
before uploading or initiating processing. The development frontend
`0.8.9` provides a consent-page `Proceed to file upload`
button rather than the observed PDBj `0.8.10` sidebar flow.
The runner's sidebar click opened a `Consent Required` modal.
More importantly, the HAR recorded `POST /api/new_consent`
without an HTTP response before capture ended; no session token
was observed. This is not a converter result or scientific
cross-instance comparison. The development site explicitly warns
that the service is under maintenance and asks visitors to refrain
from using it. The runner now handles the consent-button path,
waits for token issuance and blocks maintenance-site submissions
unless separately overridden. No further BMRB development
conversion should be initiated while that notice persists.
The navigation and maintenance safeguards now pass local qualification. See
[docs/TIERED_QUALIFICATION.md](docs/TIERED_QUALIFICATION.md).

## Failed-session report retrieval boundary (November 4, 2026)

The completed negative session's `GET /api/download` returned HTTP
409: the upstream server expressly forbids ZIP downloads from failed
sessions. The same endpoint is state-changing when successful, marking
the session downloaded and locked; it is not suitable for read-only
diagnostic probes. Instead, the upstream `GET /api/nmr_validation`
is read-only and returns grouped NMR report errors and warnings.
The hosted collector now includes these validation tables and adds
a regression test for failed-result retrieval without an official ZIP.
The updated collector awaits local tests. Raw report ZIP preservation
on a failed session remains unavailable through the documented
download endpoint.

## Completed negative session: review-page access (November 4, 2026)

A separate read-only revisit of the prior negative session successfully
opened both `/summary` and `/download`; each reported
`/api/progress done=true` without a visible `Working…` overlay.
The `/download` page displayed validation counts including
**five shift mapping errors** and **one unparsed distance-restraint
error**, plus the deployed NMR utility versions. These page counts
are not directly interchangeable with the three errors summarized
by the task reporter. Readable per-error attribution and downloadable
machine-report integrity remain unqualified. The original browser's
automatic modal transition is still unverified. See
[docs/TIERED_QUALIFICATION.md](docs/TIERED_QUALIFICATION.md).

## Negative browser validation and UI qualification (November 4, 2026)

The retry of `negative-peak-malformed-xml` completed both hosted
conversion tasks with NMR validation `error` (three reported errors).
The server persisted all four expected file types, including
`nm-pea-any`. The log describes a malformed peak-list syntax
error under TOPSPIN auto-detection and separate restraint errors.
Yet `/api/progress` still returned `done=false`, the session
reported `failed`, and the original browser screenshot remained in
`Processing… / Working…`. A later read-only *reopened page*
observed `done=true`, the same failed session with validation
`Error`, and no visible working indicator. The earlier
`done=false` was transient, but this does not prove the original
page dismissed the modal automatically. The browser **error-journey**
gate remains inconclusive; it correctly reports missing captured
server completion and terminal UI evidence. The stronger gate
passed local qualification (352 passed, one skipped; 13 runner
unit tests). See
[docs/TIERED_QUALIFICATION.md](docs/TIERED_QUALIFICATION.md).

## Hosted browser conversion regression (November 4, 2026)

The first expected-success browser submission for `bmrbdep-nmrstar-shifts`
reached PDBj processing (HTTP 202) but failed in deployed
`BmrbAnnTasks.perform` on the absent
`Experimental_data_reported` column. The local fork previously repaired
this exact failing code path; the deployed converter's source identity
remains unverified. The intended success smoke therefore **failed**;
the negative candidate's first browser attempt uploaded files but stopped before processing: the `nm-pea-any` dropdown mapping was missing. Its visible auto-detection label is now mapped provisionally and requires an exact server code check. Raw navigation diagnostic URLs are now token-redacted. See
[findings/PDBJ-0002-bmrb-ann-missing-column.md](docs/findings/PDBJ-0002-bmrb-ann-missing-column.md).
Task JSONL framing and download router-link handling were also fixed in
the browser runner and await local retesting.

## Current browser/CLI qualification (November 4, 2026)

Upload-only browser A01 is verified for consent, `onedep` target, three
HTTP 201 uploads, final ordinals and file-type selections; no conversion
was initiated. Multipart payload hashes are unavailable from Chromium's
request capture, so strict byte-level equivalence remains inconclusive.
The browser-smoke work now captures authoritative server task progress,
records process acceptance separately from validation reports, and adds
offline upload/success/failure evidence gates with explicit UI-text and
download assertions. These changes are pending local qualification and
representative known-positive/negative hosted browser runs. The full
scientific corpus remains backend-centered; no hosted-vs-extracted
scientific equivalence is claimed. See
[docs/TIERED_QUALIFICATION.md](docs/TIERED_QUALIFICATION.md).

The official scope still contains 137 requirements and 66 packet candidates;
17 selected interactions remain required. Its candidates are **not scientifically
qualified positive depositions**. The [fixture review](docs/FIXTURE_QUALIFICATION.md)
documents producer contracts, repaired inputs and unresolved consistency gaps.

Local qualification repaired nine confirmed defects in the converter fork:
missing experiment-method initialization, the standalone XEASY translator,
empty parent list identities, self-alignment of the wrong sequence and nullable
unknown content in diagnostic reports, discarded translation report paths,
absent optional assembly annotation columns, empty required shift lists, and
unavailable output-statistics metadata rejected by the report schema. The backend schema is synchronized.
Original user edits and seed tools were archived before integration.

Current focus is the [matched CNS baseline](docs/MATCHED_CNS_BASELINE.md), extending
the [explicit shift core](docs/SHIFT_CORE_QUALIFICATION.md).
Two separate constructed seeds pass `explicit-shifts-v1`, each with two distinct,
byte-identical native attempts. They account for six STAR and three NEF shift
observations, relationships, precision, uncertainty, missingness and metadata.
These are scoped scientific conversion controls, not full dictionary/deposition
certificates or replacements for the 66 official candidates. Two unavailable
archival calibration/condition references remain explicitly unknown.

The 2L9R/BMRB 17484 direct CNS hydrogen-bond profile now has immutable public
sources, an independently checked shift-view extraction and all-model geometry.
Two v16 attempts preserve 806 shifts, 38 pairs/bounds/weights and all 23,780
coordinate records, with byte-identical outputs. All 760 distances are retained:
129 raw violations, three at 0.1–0.2 Å and none above 0.2 Å. Five aggregated native
warnings retain explicit dispositions; full parent force/NOE/torsion/RDC semantics
and experimental assignment correctness remain open. Evaluation passes 297 tests,
74% coverage and the architecture/scope/build/isolated-wheel checks.
The v16 fork repairs author-label loss and randomized extension-tag ordering;
its full suite passes 137 tests without failures or skips and admits all 43 native
accelerators. The tested v16 image is active as `local-fork`.

The v10 fork repairs generated dangling shift metadata references and validation
of NEF-derived molecular tables without redundant Seq_ID. Its full suite passes
135 tests with no skips and admits all 43 native accelerators. The v10 results remain retained. Evaluation previously passed 277 tests with no skips,
architecture/scope/build gates and 73% coverage; isolated wheels build identical
core packets and qualify the retained native evidence.

The last full official campaign remains v9: 52 conversions completed (seven
native OK, 37 warnings, eight errors), and 14 blocked. There were no runtime or
report-analysis failures and no native outcome changes from hash-identical v8
inputs. All 50 separate shift inputs pass bounded 13-field accounting.

The [per-packet v9 review](docs/CORPUS_QUALIFICATION_V9.md) records all 66 verdicts:
38 failed, 28 unverified, zero fully qualified. All 38 failed source audits have
coordinate/restraint conflicts; one also contains intentionally malformed XML.
Unsupported CNS/XPLOR selections now remain unverified instead of being mislabeled
as invalid source syntax, explaining the change from 43 failed / 23 unverified.
That audit correction does not repair input bytes or close scientific gaps.

Source checks now expose geometric contradictions and unsupported dialects.
The current geometry remains an atom-inventory control. AMBER/GROMACS/CHARMM
mapping prerequisites, PIPP peak-reader support and selected dialects stay
blocked. Full dictionary, original-program, ambiguity and physical qualification
remain open. Source/output subset matches never substitute for those properties.

[PDBJ-0001](docs/findings/PDBJ-0001-atom-chem-shift-missing.md) retains its historical
input hash and artifact-access limits. A malformed modern source fixture is now
confirmed; the failed hosted session is still not proven to be a converter bug.
No new hosted submissions have been performed.

Repository consolidation and historical recovery evidence remain documented in
[REPOSITORY_CONSOLIDATION.md](docs/REPOSITORY_CONSOLIDATION.md). Current local run
artifacts are under analysis/qualification-20261030-v9-full/; matched-source
evidence is under analysis/baseline-2mtx-stage1/. Historical snapshots remain
separate.


Stage 1 now has an offline matched 2MTX/BMRB 25190 candidate, immutable source
preparation and independent bounded correspondence/BIOSYM geometry tools.
All 134 shifts have explicit atom correspondence (133 exact names, one archived
terminal-H alias); 162 archived naming-map coordinates agree. Of 143 BIOSYM
records, 86 support exact-atom measurements: 49 within bounds and 37 violations.
The other 57 remain unverified. Full producer semantics and fidelity remain open;
the official scientific positives have not been replaced.

Final-phase inspection exposed an additional nullable-output-statistics schema
mismatch, now repaired in the fork and backend. Backend validation retains both
initial-input and final-output diagnostics with repeated-item deduplication;
otherwise rejected input could disappear from the final report. The full backend
gates pass. Intermediate final-only campaigns remain separate from the new
multiphase campaign; retained-report reanalysis is not fresh native acceptance.

Packet checks now fail for incomplete, unchecked, non-submittable or empty
selections. Both installed wheels pass the isolated official-build and selected
client dry-run check with the correct evaluation repository root.
