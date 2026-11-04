# Tiered qualification: BMRB Extract

## Principle

Do not run the full scientific corpus separately through both frontends.
Use the extracted backend for comprehensive scientific correctness; use the
hosted CLI for bounded deployment/differential checks; use the browser for
UI behavior and request construction. Treat protocol equivalence as a
**separate evidence obligation**, not as a substitute for backend validation.

A client sends *semantically equivalent requests* when the server's final
effective submission state agrees, even if HTTP ordering or polling differs.
This does **not** establish that the deployed hosted converters match the
extracted backend's versions, parameters, dictionaries, or reference data.

## Ownership and cadence

| Boundary | Scope | Cadence / trigger | Completion criterion |
| --- | --- | --- | --- |
| Extracted backend, isolated | Full official scientific corpus, known-positive and negative controls, format conversion, NMR-STAR/NEF and restraint semantics | Every converter/parser change and release qualification | Independent assertions on resulting structures and diagnostics |
| CLI, offline | Exact input bundle, file types, target, session configuration, response mapping, failure/timeout handling | Each CLI change | Unit tests and local mocked HTTP tests |
| Browser, offline/mock | File chooser, file-type correction, session options, progress/errors, download handling | Each browser UI change | Focused Playwright/component cases |
| Browser ↔ CLI, offline | Effective session target, upload ordinals/types, hashes/sizes when captured, processing request | Each change to either client's submission construction | Metadata gate; byte gate when independent captured upload evidence exists |
| CLI ↔ deployed server | Consent, upload, process, polling, result retrieval, failure reporting | Version/deployment changes or scheduled manual smoke | Small representative success, validation-failure, and retrieval cases |
| Browser ↔ deployed server | One successful and one failing conversion journey; error/progress display | Relevant UI or deployment release | Small, explicitly bounded smoke tests |
| Extracted ↔ deployed backend | Converter/image identity, input data, options and scientific outputs | Converter image/deployment changes | Differential comparison on representative corpus cases |

No GitHub Actions dependency. Local `just check` remains the primary
offline qualification entrypoint. Live submissions are **never** implicit
in `just check`.

## Current A01 evidence

The existing A01 browser HAR and CLI trace agree on:

- Target `onedep`.
- Three ordinal/type pairs: 1 `co-cif`, 2 `nm-shi`, 3 `nm-res-cya`.
- One `POST /api/process` each, accepted with HTTP 202.

The browser HAR does **not** preserve the three multipart upload bodies.
The CLI records its input hashes and sizes, but those do not prove what
the browser transmitted. The browser's type PATCH is accounted for by
the final upload inventory. Raw HTTP request counts (browser 61, CLI 15)
are not a scientifically meaningful equivalence criterion.

## Offline qualification commands

First generate the effective-state comparison from the existing captures:

```sh
just protocol-compare \
  analysis/p0-sidebar-test/A01/network.har \
  analysis/protocol-cli/A01/attempts/c1506d3f-e426-4fe6-a445-a96b51f4573b/protocol/hosted.jsonl \
  analysis/protocol-comparison-A01-v2.json
```

The comparison returns exit 2 for incomplete evidence. Use the two
different gates explicitly:

```sh
just protocol-gate analysis/protocol-comparison-A01-v2.json metadata
just protocol-gate analysis/protocol-comparison-A01-v2.json bytes
just protocol-qualification-test
just check
```

The metadata gate may pass when **only file hashes and sizes** are
unverified, provided target, final ordinal/type assignments, and processing
initiation agree. The byte gate must remain inconclusive until independent
browser upload digests and sizes are available.

Gate exit codes: **0 passed**, **1 failed**, **2 inconclusive**.
A gate pass proves only its named scope: it is not a scientific-output
or hosted-vs-extracted-backend certificate.

## Evidence requirements before reducing browser scientific E2E coverage

- [x] Normalize CLI traces and Playwright HAR attachment metadata.
- [x] Compare final upload inventory instead of positional requests.
- [x] Match A01 target, file types, and processing initiation.
- [x] Distinguish metadata qualification from upload-byte qualification.
- [x] Implement opt-in browser HTTP-boundary multipart digest capture,
  source-byte checks, and final ordinal mapping in the Playwright runner.
- [x] Qualify the offline recorder (325 tests passed, 1 skipped,
  with Ruff, ty, architecture and scope gates passing in the verification worktree).
- [x] Run a bounded A01 upload-only browser session and preserve HAR,
  server inventory, and explicit missing-body diagnostics.
- [ ] Obtain actual upload-body digests from an independent server-side hash
  or an authorized TLS-intercepting transport capture; Chromium/Playwright
  request inspection did not expose the three uploaded file payloads.
- [x] Implement a fail-closed offline browser journey gate and progress/task
  capture in the Playwright runner, separating execution from validation.
- [x] Qualify the smoke gate locally (350 pytest tests passed, one skipped;
  six runner tests passed; Ruff, ty, architecture and scope passed).
- [x] Qualify the retained A01 upload-only browser capture using the
  offline `browser_smoke` upload gate (passed, no unverified requirements).
- [ ] Obtain one expected-success and one known-negative browser journey
  with task progress, visible UI text and a downloaded success artifact.
  A scientifically qualified positive deposition is not yet available.
- [ ] Verify representative hosted-vs-extracted backend conversion outputs
  under pinned converter and dictionary identities.
- [ ] Expand protocol fixtures to NEF, NMR-STAR, restraints, and alternate
  submission targets before generalizing beyond A01.

These tasks are independent. Do not fill missing browser hashes from the CLI
trace, a presumed common fixture path, or a server inventory that lacks
cryptographic hashes.

## Minimal live smoke suite, explicitly opt-in

Prefer **existing successful and failing official packets** as the two
hosted smoke cases; do not assume A01 is a scientifically valid positive
case (its observed NMR report flagged a missing mandatory
`_Atom_chem_shift` loop). Use the existing `bmrb-evaluate` runner with
explicit `--remote`, instance selection, and
`BMRB_EXTRACT_ALLOW_REMOTE=1`. Keep the default test suite offline.
The browser's live suite should verify UI response interpretation, not
repeat the complete scientific matrix.

Raw HARs may contain session credentials. Reports and tests should retain
only allowlisted metadata and cryptographic hashes.

## Browser upload-byte capture (bounded live operation)

The root-level `run.py` Playwright runner now writes
`<output>/<case>/browser_upload_evidence.json`. Its request callback
hashes file parts from **observed outgoing `POST /api/upload` multipart
bytes** (when available). It never writes those request bodies or token
fields. The derived evidence is marked `complete` only when each observed
request maps unambiguously to a final server ordinal/type and matches
independently hashed selected source bytes. Source hashes alone are
insufficient. If Playwright does not expose the body, the recorder fails
closed as `inconclusive`.

The browser run still creates a live session and uploads files even
**without** `--submit`; `--submit` additionally triggers conversion.
Use a small, explicitly chosen packet and confirm the remote destination
before running. No browser invocation is part of `just check`.

After a fresh browser capture, compare against an independently recorded
CLI trace for the *same input packet*:

```sh
just protocol-compare-with-bytes \
  <browser-output>/A01/network.har \
  <cli-attempt>/protocol/hosted.jsonl \
  <browser-output>/A01/browser_upload_evidence.json \
  analysis/protocol-comparison-with-bytes.json
just protocol-gate analysis/protocol-comparison-with-bytes.json bytes
```

Do not apply the new evidence file to an unrelated or older HAR. The
byte-aware comparator checks the evidence's ordinal/type/name inventory and
final HAR SHA-256 against the selected HAR; deliberately mismatched or incomplete evidence remains
inconclusive. Full provenance requires retaining the paired trace, HAR,
packet identity, and per-case evidence together.

## A01 upload-only qualification: November 4, 2026

The `p0-upload-integrity-retry/A01` capture is a **successful upload
configuration test**. It established consent, `onedep` session target,
three HTTP 201 upload responses, three final server ordinals/types
(`co-cif`, `nm-shi`, `nm-res-cya`), and an enabled processing button.
It deliberately did **not** press Process or perform scientific conversion.

The HAR contains 57 HTTP entries; for all three POST upload requests,
the available request-body representation lacks the file payloads.
`browser_upload_evidence.json` is appropriately `inconclusive`
(`unobserved_upload_request`, `unverifiable_upload_mapping`,
`incomplete_upload_coverage`). Its HAR SHA-256 binding is correct.
This is **missing instrumentation evidence, not a demonstrated corruption
or upload failure**.

Chromium's Network.getRequestPostData protocol documents that multipart
file contents can be omitted. Repeating the same Playwright/HAR upload
without altering the observation mechanism is therefore not a justified
next experiment. For strict byte parity, prefer an authorized server-side
hash of the uploaded file or a controlled TLS-inspecting transport recorder.
A browser JavaScript `File.arrayBuffer()` digest recorded before `fetch`
or `XMLHttpRequest.send` can establish *client-side submission intent*
but **must not** be labeled observed on-wire byte identity.

The upload-only capture is insufficient for the full-submission byte
gate: no process initiation occurred. Continue to retain metadata,
upload-byte integrity, and scientific-output qualifications as distinct
claims. Keep the raw HAR, trace and response archive private; they may
contain reusable session credentials.

## Browser success/failure smoke qualification (offline gate, opt-in live capture)

The root-level `run.py` now polls `GET /api/progress` using the active
browser token (matching the hosted CLI's server task model). Submitted
runs record redacted task/status/report-status transitions, a bounded
progress screenshot and text snapshot, a terminal task summary, the
actual `POST /api/process` HTTP response status, the final browser
view, and downloaded outputs. Neither HTTP 202 nor completed tasks
alone assert scientific validity.

The offline smoke gate has three explicit expectations:

- `upload`: the case was configured, not submitted; consent, target,
  persisted file inventory and configured UI were observed.
- `success`: one accepted process request, terminal completed tasks,
  `ok` or `warning` validation (not `error`), a retained UI download
  with verified SHA-256, and explicitly selected visible progress/final
  text in the captured browser.
- `failure`: one accepted process request, terminal failed execution
  **or** completed execution with validation `error`, and explicitly
  selected visible progress/final text.

A smoke pass proves the corresponding browser journey, not native or
dictionary-based scientific correctness. Missing evidence remains
`inconclusive`; an observed contradictory outcome is `failed`.
The gate reads retained local files only and never contacts the server.

After local qualification, first assess the existing *upload-only*
capture (no new submission). Generated `analysis/` data is often ignored
by Git and is not copied into new worktrees. Locate the actual capture
before passing its case folder:

```sh
just browser-smoke-test
find ~/code/bmrb-extract -type f \
  -path '*/p0-upload-integrity-retry/A01/result.json' -print
```

Run `just browser-smoke-check` on the parent directory of a returned
`result.json` path, or invoke
`uv run python -m bmrb_extract_evaluation.browser_smoke` with that
directory and `--expect upload`. Do not use the literal placeholder
`/absolute/path/to/...`; an absent capture is an input error, not a
browser test result.

For a representative **new** success/failure smoke, use verified
known-positive and known-negative packets. **A01 is not a known
scientific positive.** Do not presume the official corpus has an
already qualified positive without examining its source audit.
The next command is a **live server submission and conversion** and
must be run explicitly, not from `just check`:

```sh
uv run --with playwright python run.py \
  --packets "/absolute/path/to/the/packet-suite" \
  --output analysis/browser-smoke-live \
  --site pdbj --cases KNOWN_POSITIVE KNOWN_NEGATIVE \
  --submit --headless
```

A deliberately invalid negative packet may be excluded by the
runner's scientific-blocker preflight. Only for the explicit negative
smoke experiment, `--allow-blocked` can bypass that *submission*
guard; it must not be used to reclassify the fixture as a scientific
positive. Each case still requires source-file hash verification and
a valid upload workflow.

Then inspect the retained `05_processing_progress.json` and
`after_processing.html` in each case. Supply **actual, verified**
UI phrases, not guessed labels:

```sh
uv run python -m bmrb_extract_evaluation.browser_smoke \
  analysis/browser-smoke-live/KNOWN_POSITIVE --expect success \
  --progress-phrase "OBSERVED_PROGRESS_TEXT" \
  --visible-phrase "OBSERVED_SUCCESS_TEXT"

uv run python -m bmrb_extract_evaluation.browser_smoke \
  analysis/browser-smoke-live/KNOWN_NEGATIVE --expect failure \
  --progress-phrase "OBSERVED_PROGRESS_TEXT" \
  --visible-phrase "OBSERVED_ERROR_TEXT"
```

The runner's `summary.json` and all raw HAR/HTML/API artifacts may
contain session tokens and personal data. Do not publish them. The
smoke gate emits an allowlisted verdict without the raw text.

### Hosted-versus-extracted scientific comparison

This is an independent gate. Use the existing `corpus_differential`
and `corpus_compare_run` evidence rather than interpreting the
browser's terminal state as a scientific verdict. Pair exactly the
same input SHA-256 and submission target, pin the deployed converter
image/version, dictionary/reference-data identity and options, and
compare the saved reports, scientific invariants and resulting artifact
hashes/semantics. Incomplete identity or scientific evidence remains
unverified. No complete hosted-versus-extracted certificate is claimed
by this browser-smoke implementation.

## Smoke qualification evidence: November 4, 2026

On the `verify/browser-smoke` worktree, `just browser-smoke-test`
passed 25 pytest and six root-runner unit tests; `just check`
passed 350 tests with one skipped, strict Ruff/ty, architecture and the
137-requirement scope audit. Overall measured coverage was 75%.
The independent upload-only capture `p0-upload-integrity-retry/A01`
passed the `browser_smoke --expect upload` gate with no contradictions
or unverified fields. This is the **configured UI workflow**, not a
scientific submission or byte-level proof.

Provisional follow-up candidates from `CORPUS_QUALIFICATION_V9.md`:

- `bmrbdep-nmrstar-shifts` had native `ok` with zero errors and
  independently preserved shift records in the local v9 campaign. Its
  source/deposition qualification remains `unverified`. It is an
  *expected-success browser exercise*, not a scientifically qualified
  positive deposition.
- `negative-peak-malformed-xml` had native `error` (two errors) and
  a failed source audit, offering a bounded malformed-input error
  exercise. The selected packet and its workflow still require preflight
  checks before any hosted submission.

Do not assume either result carries over to the deployed converter image.
Confirm that both packet manifests, target workflows, input file hashes and
the negative fixture's expected error are suitable before starting
a live conversion. Run separately if the negative case requires
`--allow-blocked`, so the success case does not bypass its own guard.
Neither live case has been run by this qualification.

## First live browser conversion: hosted annotation crash (November 4, 2026)

The first expected-success journey, `bmrbdep-nmrstar-shifts`, used the
hash-verified 2026-10-30 v9 packet. Its target, upload and process
acceptance were correct, but the deployed converter failed in
`BmrbAnnTasks.perform`, indexing absent
`Experimental_data_reported` in an `Entity_assembly` loop.
The browser displayed the traceback; `convert_nmr_data=failed`,
while `convert_model=completed`. HTTP 202 is not conversion success.
See [PDBJ-0002](findings/PDBJ-0002-bmrb-ann-missing-column.md).

The local fork already has a regression repair for this known defect.
The exact deployed converter revision has not been proven, so the
source-version hypothesis requires confirmation. No downloaded
scientific artifacts exist for this attempt.

The generated task log exposed a **runner-only** bug: literal
`\\n` strings separated records. The recording helper now writes
proper JSONL. Another runner error tried to click the SPA router
`/download?token=...` as though it were a file download; the
collector now ignores that navigation link. The changes require
local qualification before new browser runs.

The negative candidate manifest was checked: `onedep` target,
four verified files including `nm-pea-any` for malformed XML,
and no manifest blockers or build errors. No negative hosted
submission was present in the 2026-11-04 log: the user inspected
an absent output directory with an unset shell `CASE` variable.
The runner now accepts an unmapped file code only when the server
already persisted that exact code; it never guesses a replacement
format. The observed auto-detection option is now mapped provisionally
to `nm-pea-any`, still requiring a matching persisted server code
before proceeding; see the diagnosis below.

The positive case is **an observed failure** and must not be
relabelled as a successful smoke merely because a failure-journey
gate could accept its observed state. Retain the originally selected
expected outcome.

## Negative browser format-selection diagnosis (November 4, 2026)

The first `negative-peak-malformed-xml` browser attempt reached
`onedep` and uploaded all four files. The first three classifications
were persisted (`co-cif`, `nm-shi`, `nm-res-cns`).
The fourth, `03_malformed_xml.xml`, was uploaded with an unset
server file type. The runner stopped before `POST /api/process`
because `nm-pea-any` was absent from its `LABELS` mapping.
This was an instrumentation/selection failure, not an observed
converter or XML-validation result.

The exact live dropdown offered the distinctive option
`Spectral peak lists → any plain text format, auto format detection`.
The runner now maps the packet's `nm-pea-any` to that visible
option **provisionally**, and still requires a subsequent server
inventory observation of precisely `nm-pea-any` before processing.
No assumption is made that choosing auto-detection guarantees XML
parsing or well-formedness diagnostics. If it persists another code,
the runner fails closed and the case is not submitted.

The diagnostic's `upload_navigation_candidates` inadvertently wrote
raw session-token-bearing `href` and `outerHTML` values to
`actions.jsonl`. The runner now strips raw `outerHTML` and redacts
session tokens in diagnostic links before persisting future logs.
Previously saved raw traces, HARs and API bodies may contain active
credentials and should not be published or checked into Git.

This patch is not yet locally qualified. An additional live negative
run is required to establish the selected code, server processing,
actual diagnostics and browser presentation; the previous attempt
provided no conversion verdict.

## Negative browser conversion: generic peak list reports validation errors (November 4, 2026)

The second negative attempt, private archive
`analysis/browser-smoke-negative-20261104-r2.zip`, uses the exact
v9 `negative-peak-malformed-xml` packet. All four uploads and their
codes were confirmed in the final server inventory: `co-cif`
(27,046 bytes), `nm-shi` (8,325), `nm-res-cns` (285), and
`nm-pea-any` (86). The previously provisional UI mapping for
`nm-pea-any` was confirmed by the server inventory.

The browser sent one `POST /api/process`, HTTP 202. The archive
records server tasks `convert_model=completed` and
`convert_nmr_data=completed`, with NMR `report_status=Error`,
three reported validation errors, and no captured scientific output
downloads. The NMR log includes two unrelated CNS-restraint hydrogen
instantiation errors, a malformed-peak-list syntax error
(`line 3:0 mismatched input '<EOF>' expecting '<'`), and a
distance-restraint output-statistics diagnostic. Auto detection
labelled the malformed XML file `TOPSPIN`; this **does not** prove
that the intended XML-specific parser was exercised or that the
format diagnosis is scientifically correct.

**Important evidence boundary:** Every recorded
`GET /api/progress` response reported `done=false`, including the
last response with terminal tasks. The final `GET /api/session`
reported `status=failed`. The final captured screenshot still
displayed a `Processing…` modal with `Working…`. Thus the
backend negative response is observed, but the browser's completed
error/review journey **is not qualified**. It is not yet known
whether the UI later transitioned or stayed stuck; this could be
a capture timing race or a frontend/deployment problem.

The earlier runner incorrectly stopped and labelled a journey
terminal based solely on the task statuses. The runner now
continues for a bounded grace period after terminal tasks when
`done=false`, waits for the visible working indicator to disappear
after an explicit `done=true`, and records the distinction
between terminal task reports and a settled browser UI.
The offline success/failure smoke gate now requires both server
completion and settled UI. Historical captures without those
observations must remain `inconclusive` under the strengthened
browser-journey gate. Raw session URLs, HARs, screenshots and logs
are private; do not commit or publish them.

The stricter completion gate is locally qualified (352 passed,
one skipped; 13 runner unit tests; Ruff, ty, architecture and
the 137-requirement scope audit all passed). Recheck the original
session read-only rather than immediately resubmitting the same
negative packet. Further scientific diagnosis should isolate the
malformed peak from unrelated CNS-restraint errors.

### Read-only late-session result (November 4, 2026)

A subsequent fresh Chromium page navigated to the retained private
`/upload?token=...` session URL. `GET /api/progress` returned HTTP
200, `done=true`, with `convert_model=completed` and
`convert_nmr_data=completed`, `report_status=Error`. The
corresponding `GET /api/session` still reported `status=failed`,
and `Working…` was not visible on the *reopened* page.

This establishes that `done=false` was **transient**; it does not
establish a persistent server state defect. However, a fresh page
does not prove that the original in-flight browser page dismissed
its overlay automatically. Do not retroactively mark the original
UI journey passed: applying the strengthened offline smoke gate
returned `inconclusive` with only
`server_done_not_confirmed` and `terminal_ui_not_settled`.

For further read-only evidence use the existing session's
`/summary` and `/download` SPA routes, discovered in the
retained page HTML. Confirm the visible validation messages
and inspect whether they are accessible/reviewable, without
pressing any conversion, submission or acknowledgment buttons.
The raw session token must remain private; use the local
`result.json` to construct the URL and do not print it.
This is a post-session *revisit*, not proof of automatic
in-flight UI transition.

Further scientific diagnosis should also isolate malformed peak
input from the two unrelated CNS-restraint errors.

### Post-session review routes: read-only browser probe, November 4, 2026

The follow-up Chromium probe opened the *existing* private token
at both `/summary` and `/download`, with no new conversion.
Both returned server `/api/progress` `done=true` and neither
showed the `Working…` indicator. The `/summary` page yielded
**zero lines matching the probe's case-insensitive**
`error|warning|validation|syntax|working|processing` filter.
This is a filter result, **not** proof that the page has no content.

The `/download` page visibly reports processing-tool identities,
including `wwpdb.utils.nmr.NmrDpUtility 5.4.5` and
`wwpdb.utils.nmr.NmrVrptUtility v1.3.3`, and shows validation
statistics:
- chemical shifts with mapping errors: **5**;
- chemical shifts with mapping warnings: **0**;
- unparsed shifts with errors: **0**;
- parsed shifts with warnings: **0**;
- distance restraints with mapping errors: **0**;
- unparsed distance restraints with errors: **1**;
- parsed distance restraints with warnings: **0**.

These report-statistic category counts do not have the same known
grain as the earlier task-summary total of **three** errors.
Do not merge, sum, or reconcile them without reading the corresponding
machine-readable `C_<id>_report.json` and identifying its source of
record. The page advertises a JSON Schema for this report, but the
probe has **not** demonstrated that the report file can be downloaded,
that validation rows are individually inspectable, or that the
user receives sufficiently clear diagnostic attribution.

The existing hosted CLI includes a read-only `GET /api/download`
artifact retrieval function. For the retained session, verify that
API's availability, record each file hash and evaluate the
machine-readable report against the original malformed-XML input.
This may be done without creating another conversion. All session
credentials and raw report artifacts must remain private.

### Failed-session ZIP conflict explained by upstream server code

A read-only post-session API probe attempted
`GET /api/download` for the original failed negative conversion.
It returned HTTP **409** and no ZIP was retrieved.

The upstream server's `backend/app/app.py` implements
`GET /api/download` as an **official download with side effects**,
not a read-only report fetch. It returns 409 if
`session.status != completed`, independently of the task-level
completion flag; it additionally requires `session.approved`.
On an eligible successful session, fetching the ZIP marks the
session and output files downloaded, sets download timestamps,
and locks the session against further re-upload. Consequently,
the 409 is expected for this session with `status=failed`;
do not attempt to work around it through the approval endpoint.
The exact deployed source revision is not pinned, but the
observable status agrees with the upstream implementation.

The server also exposes `GET /api/nmr_validation`: a token-scoped,
read-only endpoint that reads the latest NmrDpUtility JSON task
report and returns `available`, `status`, `errors` and
`warnings`. The error groups have `type`, `title`, `real`,
`count` and `rows` (with location/description/active fields).
This is the **appropriate** way to inspect failed-session
diagnostics without requesting a state-changing download. The
hosted result collector now includes this read-only endpoint
alongside statistics, preview and output-file metadata; associated
unit tests require that a failed-validation result retains its
error rows with no download request.

The `/api/output_files` endpoint only lists downloadable-output
metadata, even if partial files are on disk; it does not provide
the raw validation JSON bytes. The raw report may remain
inaccessible through the public interface on a failed session.
Do not mistake a rendered validation row for an independently
retrieved and hash-verified raw report.

The updated collector and tests are pending local qualification.

### Read-only NMR validation API returns HTTP 500 (November 4, 2026)

The existing failed PDBj negative session returned **HTTP 500**
from `GET /api/nmr_validation?token=...`; no error/warning
table response was obtained. The browser's `/download` review
page nonetheless displayed validation statistics. This is a
distinct server/API diagnostic-retrieval defect or failure mode,
not evidence that the conversion did not produce a report.

Upstream `backend/app/app.py` implements `nmr_validation` by
loading the latest `convert_nmr_data` task JSON report and
parsing its error and warning groups. A 500 is not an advertised
normal outcome; it could arise from unexpected report content,
the presentation parser, or deployment-specific code/resources.
No server traceback is available, so the precise failing
function is not yet established.

Check other **read-only** PDBj routes for the *same session*
(`/api/output_statistics`, `/api/nmr_preview`,
`/api/output_files`, and `/api/log` for
`convert_nmr_data`) before creating new sessions.
Only then, if useful, compare the **same byte-identical**
negative packet in a separately consented BMRB development
instance. Instance-specific tokens must not be reused across
hosts. Do not call the state-changing `/api/download` or
`/api/approve` as diagnostic fallbacks, and do not rerun the
full corpus. Record each site's exact app/dependency versions
and observed task/validation state separately.

### BMRB development cross-instance attempt blocked during consent (November 4, 2026)

The private `browser-smoke-negative-bmrbdev-20261104.zip`
capture never reached file upload or `POST /api/process`:
`negative-peak-malformed-xml` ended as `automation_error`
while navigating away from `/info`. It is **not a negative
converter result**, and cannot be compared scientifically with
the completed PDBj negative conversion.

The development site displayed frontend `0.8.9`,
`wwpdb.utils.nmr 5.4.5` and an explicit yellow-banner warning
that the service is under construction/maintenance and asks users
to refrain from using it. The site offered a visible
`Proceed to file upload` control after ticking consent,
unlike the earlier observed PDBj `0.8.10` flow.
The runner prematurely clicked the sidebar `Upload files`
link. This triggered the site's `Consent Required` modal,
which blocked subsequent click attempts.

**The token/session request was also incomplete.** The captured HAR
contains `POST /api/new_consent` with response status `-1`
(no HTTP response recorded), and there was no browser session
token or matching API response within the capture. This is
consistent with a pending/unresponsive request but does not
establish its cause or prove that the server never processed it.
The modal alone does not explain the missing server token.

The updated runner detects the **consent Proceed button**,
waits for a token-bound session to appear, then clicks the
button and verifies a file-input view. If there is no token,
it fails closed with an explicit diagnostic; it does not
bypass the consent guard by force-clicking the sidebar.
The PDBj sidebar fallback remains for frontends without the
Proceed button. A default maintenance safeguard refuses
`--submit` when the site explicitly asks users to refrain,
recording `skipped_service_maintenance` with a nonzero CLI
exit code. Only a separate explicit
`--allow-maintenance` switch can override that safeguard;
**it is not recommended while the current warning persists**.

No BMRB development submission was made, and the cross-instance
comparison remains blocked rather than disproven. The runner
patch and its hermetic navigation tests were subsequently qualified locally;
see the version comparison and test results below.

### Three-instance health/version comparison and qualified runner (November 4, 2026)

The operator ran public, read-only `GET /api/health` and
`GET /api/versions` against all three hosts. Each health request
returned HTTP 200 with `{"status":"ok"}`; all version requests
returned HTTP 200.

| Advertised field | PDBj | BMRB development | BMRB production |
| --- | --- | --- | --- |
| `utils_nmr` | `5.4.5` | `5.4.5` | `5.4.4` |
| `maxit` | `11.400` | `11.400` | `11.400` |
| `ccd_co` | `2026-10-31` | `2026-10-31` | `2026-10-24` |
| `ccd_nmr` | `2026-10-31` | `2026-10-31` | `2026-10-24` |
| `cs_stat` | `2026-10-28` | `2026-10-28` | `2026-10-28` |
| `pdbx_dict` | `5.418` | `5.418` | `5.418` |

These are server-advertised identities, **not immutable container
digests or proof of identical deployed sources**. PDBj and BMRB
development are matched on the exposed converter/reference fields
but development is currently unsuitable for submissions because
of its maintenance notice and incomplete consent/session request.
BMRB production differs on both the converter and CCD snapshots;
a different result there would not isolate one causal variable.
Health 200 does not validate interactive session creation or
processing.

After merging the consent-navigation and maintenance-safety changes,
the local verification worktree reported:

- `just browser-smoke-test`: 27 tests passed, plus 17 root-runner
  `unittest` tests passed;
- `just check`: 353 tests passed, one skipped, with 75% reported
  total coverage;
- Ruff formatting/lint, `ty`, architecture boundary check and the
  137-obligation scope contract passed.

This qualifies the **offline code and regression tests**, not the
unavailable development service or an in-flight browser journey.
The worktree had local formatting changes after `ruff format` and
the operator's Git HEAD was `ef044785` at the time of qualification.

The next bounded experiment should be read-only PDBj endpoint
isolation on the already failed negative session:
`/api/nmr_validation` returned HTTP 500, while `/api/progress`,
`/summary` and `/download` pages exposed completion/statistics.
Compare `/api/nmr_preview`, `/api/output_statistics`,
`/api/output_files` and `/api/log?task=convert_nmr_data`
for that same token. Do not submit production or development
conversions simply because their health routes pass.

### Source-level validation-display bug candidate (PDBJ-0003)

Additional endpoint isolation confirmed HTTP 500 only for
`GET /api/nmr_validation`, whereas `nmr_preview` and
`output_statistics` returned `available=true` and the
remaining read-only endpoints returned HTTP 200.
Review of upstream `backend/app/app.py` found a definite
presentation-code bug: `_nmr_describe` enters its syntax
error branch for any description containing `Syntax error`,
then unconditionally indexes `[Syntax error]`. An
unbracketed description raises `ValueError: substring not found`.
The observed NMR log has a TOPSPIN syntax-error message
without that marker, making this a strong causal hypothesis,
but the **actual deployed traceback and raw report row are
not yet retained**.

See [PDBJ-0003](findings/PDBJ-0003-nmr-validation-500.md)
for an upstream patch, tests, and confirmation boundaries.
The failure should be investigated on the existing PDBj
session; no additional conversion or full-corpus run is
required.

## Move scientific qualification off the broken validation presentation route

The next tranche intentionally uses local conversion experiments and
independent input/output comparisons rather than the hosted
`GET /api/nmr_validation` presentation endpoint. See
[Staged File Conversion Qualification](STAGED_FILE_CONVERSION_QUALIFICATION.md)
for the executable matrix, coordinate-to-shift join checks,
single-file additions, NMR-STAR synthesis and additive output-delta
tests. This is **not** a waiver of the hosted diagnostic bug;
PDBJ-0003 remains open as a depositor-facing API error.

No new hosted submissions are required for this tranche.
