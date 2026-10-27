# Three-way NMR corpus differential audit

Source of truth: `../bmrb-extract-evaluation/test_files/`, indexed by its three
separate manifests. The conversion harness keeps stable legacy case IDs for
historical report compatibility but reads all input bytes from the adjacent
evaluation checkout. See [External test corpus](external-evaluation-corpus.md).

## Checkout

Use these two feature branches in adjacent directories:

- `bmrb_extract_backend`: `feature/three-way-corpus-conformance-20261020`
- `spinbrycg`: `feature/bmrb-corpus-adapter-20261020`

Run the following from the backend repository.

```sh
just corpus-inventory
just corpus-local-comparison
just corpus-hosted-queue
just corpus-spinbrycg 'uv run --directory ../spinbrycg --all-packages python -m scripts.bmrb_corpus_adapter'
just corpus-compare
```

Alternatively, reuse an earlier `corpus-run` observation file:

```sh
just corpus-local-import /tmp/bmrb-corpus-results.json
```

Local execution requires Docker and the two external wwPDB images.
The Spinbrycg command requires a sibling Spinbrycg checkout and its
Python development dependencies. No hosted data are invented by these recipes.

## Hosted site

The hosted service at https://bmrb-extract.pdbj.org/info has no verified,
authorized stable upload API in this integration. The queue provides
input paths, original file types, target pathways, and checksums to support
controlled browser submissions. Only submit when the service allows it,
respect throttling and file-size limits, and do not upload nonpublic data.

For each completed case, record a JSON observation with at least
`path`, `sha256`, and `status` (`accepted`, `rejected`,
`unsupported`, `error`, or `pending`). Optionally include
`detected_format`, `diagnostics`, and `semantic`. Then run:

```sh
just corpus-hosted-import /path/to/recorded-hosted-results.json
just corpus-compare
```

The recorded hosted JSON must contain a top-level `cases` list. For
the input hash, use the value from `hosted-queue.json`. Preserve
downloaded output files and report identifiers outside the imported JSON.

## Comparison limits

This is an **observational** differential audit. Local `success` means
the wrapper produced an output, not that the upload was scientifically valid.
Spinbrycg distinguishes STAR syntax acceptance from supported-subset
semantic decoding; native non-STAR formats currently return `unsupported`.
Consequently status disagreements do not automatically prove regressions.

Semantic comparison only happens when at least two runners provide
comparable `semantic` projections. The current local JSON runner does not
yet extract equivalent canonical semantic objects. Do not treat
`semantic_disagreement: null` as agreement. Never equate exact row matches
with scientific equivalence.

All commands are explicit, opt-in; the harness neither contacts the hosted
service nor uploads files autonomously.

## Authenticated hosted single-case execution

The upstream Angular application implements `GET /api/session`,
`PATCH /api/session`, multipart `POST /api/upload`, `POST /api/process`,
and `GET /api/progress`. The new HTTP runner implements these calls
without requiring Playwright. It has **not** been tested against a live
authenticated session in this environment.

Set `BMRB_EXTRACT_TOKEN` privately to the `token` parameter from
your personal upload URL; never check it into Git or paste it into logs.
Start with `just corpus-hosted-probe` (read-only). For example:

```sh
just corpus-hosted-run restraints/cns/distance.tbl
just corpus-compare
```

The hosted runner mutates the authenticated session. Use a **fresh
consented, unprocessed session for each test**. It refuses sessions
with an existing conversion ID and refuses fixture categories without
a defined valid submission bundle. It uses the constructed reference
mmCIF and the deposited 6R28 chemical shifts where required. These
supporting files can generate alignment errors unrelated to the fixture.

The single-run output is an observations JSON file, not a scientific
equivalence judgment. Repeated runs should use separate `--output`
paths so records are not overwritten; to combine multiple results,
merge the `cases` arrays and import the merged file with
`just corpus-hosted-import`. Only use this against a session you own
and for which you have accepted the service's terms.

## Separate execution and scientific validation outcomes

Each hosted result now contains `execution_status`, `conversion_status`,
`validation_status`, `validation_errors`, and `validation_warnings`.
The legacy `status` remains for existing tooling and refers to task execution,
**not** deposition fitness. Validation counts are extracted from the
upstream conversion task's report summary; when missing they are `null`,
not zero. A completed conversion with `report_status: Error` records
`execution_status: completed` and `validation_status: error`.

The comparison JSON retains those fields per runner and reports
`validation_disagreement` only when at least two validation statuses exist.
It does not infer scientific equivalence from conversion completion.

## End-to-end local versus hosted comparison

`just corpus-compare` now executes missing local and hosted cases before
building the report. It **creates remote sessions and runs conversions**,
so remote execution must be explicitly enabled:

```sh
export BMRB_EXTRACT_ALLOW_REMOTE=1
just corpus-compare
```

The default compares all 121 inventoried fixtures, but not every format
has a valid standalone hosted deposition workflow. Unsupported cases are
recorded without sending an HTTP request. On the local side, existing
`analysis/three-way-corpus/local.json` is reused; the local Docker
corpus is rerun if it is missing. The script creates a new consented
hosted session through `POST /api/new_consent` for each supported,
previously unrecorded case, then uploads the bundle, waits for conversion,
and immediately checkpoints the case to `hosted.json`.

Start with a low-volume smoke run:

```sh
BMRB_EXTRACT_ALLOW_REMOTE=1 uv run python -m bmrb_extract_evaluation.corpus_compare_run --limit 5
```

A remote error is preserved on subsequent runs to avoid automatically
submitting duplicate processing jobs; use `--retry-errors` only after
checking the server state. Use `--refresh-local` to repeat local Docker
extractions. There is a ten-second inter-case delay by default; use
`--delay` to adjust it. A completed observation with an unchanged source
hash is reused. A changed fixture is submitted again. Hosted sessions
must not be shared between cases.

To regenerate a report without touching the network or Docker:

```sh
just corpus-compare-offline
```

The comparison uses independent local and hosted evidence; a scientific
validation disagreement requires actual validation statuses on both sides.
The current hosted adapter covers chemical-shift BMRBdep, unified OneDep,
and isolated OneDep restraint bundles, but not all peak, topology, or
coordinate-only cases. Even when both run, the full NMR-STAR output is
not yet being downloaded for semantic equivalence checking.

## Comparing three installations

The orchestrator now supports three independent targets:

| Target | Service | Result |
| --- | --- | --- |
| local | Local Docker images | `local.json` |
| hosted | `https://bmrb-extract.pdbj.org` | `hosted.json` |
| dev | `https://dev.extract.bmrb.io` | `dev.json` |

`just corpus-compare` runs missing fixtures on **both** remote installations
(default `--targets hosted dev`) and then compares all three observations.
Each hosted conversion creates a fresh session, uses the same fixture and
supporting input-selection logic, and is checkpointed separately. Existing
matching results are reused, including errors unless `--retry-errors` is set.
`--limit N` selects the first N inventory cases, not N successful submissions.

Start by testing the development host alone, limiting impact on the server:

```sh
BMRB_EXTRACT_ALLOW_REMOTE=1 uv run python -m bmrb_extract_evaluation.corpus_compare_run --targets dev --limit 2
```

Then run the complete corpus against both installations:

```sh
BMRB_EXTRACT_ALLOW_REMOTE=1 just corpus-compare
```

Recompute comparisons without submissions:

```sh
just corpus-compare-offline
```

The JSON report provides `pairwise.local_vs_hosted`,
`pairwise.local_vs_dev`, and `pairwise.hosted_vs_dev` for each fixture,
plus `summary.pairs` counts and `summary.triple` for cases with three
actual execution observations. Missing, unknown, or unsupported observations
do not imply agreement. The original `paired` field remains the
local-versus-production count for compatibility.

**Development API compatibility must be checked with the smoke test.**
The development URL was not directly verifiable from this environment;
the runner assumes the same `/api/new_consent`, `/api/session`, upload,
process, and progress contract. A different dev API will yield checkpointed
HTTP errors rather than silently substituting production results. A failed
session creation is recorded as an error, not as a completed conversion.

The harness currently compares execution and reported validation metadata;
it does not establish equivalence of generated NMR-STAR content, and
supporting-file selection differs from the full local corpus workflow for
some file types. Resolve these differences before treating validation
disagreements as scientific discrepancies.

## Conversion artifacts and input provenance

New hosted observations retain `input_bundle` with deposition mode, every
primary/support upload file's name, file type, SHA-256 and byte size.
They attempt the application's documented `GET /api/download?token=...`
results ZIP; contents are extracted to
`analysis/three-way-corpus/artifacts/{hosted,dev}/<primary-sha256>/`.
Each extracted file is recorded with its path, SHA-256 and size under
`artifacts.files`. Unsafe archive paths are discarded. The remote
download may be gated by acknowledgment/approval or not available for
failed conversions: `artifacts.status=unavailable` means **no output
content has been compared**.

Fresh Docker corpus executions now also save `input_bundle` evidence,
including the SHA-256 of the *generated reference-model coordinates*.
That generated file differs from the static mmCIF model uploaded to
hosted services, so matching primary-fixture hashes alone cannot
establish identical conversion conditions. Existing `local.json`
results predate this change and must be refreshed to gain local
bundle provenance:

```sh
BMRB_EXTRACT_ALLOW_REMOTE=1 uv run python -m bmrb_extract_evaluation.corpus_compare_run \
  --refresh-local --limit 2
```

`comparison.json` retains `input_bundles`,
`hosted_bundle_equal`, `local_vs_hosted_bundle_equal`, and
`local_vs_dev_bundle_equal`. A null equivalence flag signifies
missing provenance, not equality. ZIP capture is best effort; no
NMR-STAR semantic equality claim is made merely from ZIP retrieval.
Existing remote observations are cached; to retrieve missing artifacts
for those previous conversions without launching new jobs would
require a separately authorized, session-aware backfill mechanism.

## Retrieve artifacts from an existing hosted conversion (no new jobs)

Existing `hosted.json` and `dev.json` contain conversion IDs but **not**
session tokens. The conversion ID alone is insufficient to access a user's
session. If a previous session URL/token is still available, supply it in a
**private, untracked JSON file** with host-scoped path-to-token mappings:

```json
{
  "hosted": {"chemical_shifts/nmr_star/assigned_shifts.str": "PRODUCTION_SESSION_TOKEN"},
  "dev": {"chemical_shifts/nmr_star/assigned_shifts.str": "DEVELOPMENT_SESSION_TOKEN"}
}
```

Store the map outside the Git repository, for example
`/tmp/bmrb-extract-session-map.json`, and restrict it with
`chmod 600 /tmp/bmrb-extract-session-map.json`. Tokens must come from the
respective service's actual session URLs; do not substitute conversion IDs.

```sh
BMRB_EXTRACT_ALLOW_REMOTE=1 uv run python -m bmrb_extract_evaluation.corpus_compare_run \
  --backfill --token-map /tmp/bmrb-extract-session-map.json \
  --targets hosted dev
```

This action **only** requests the existing `/api/session` and
`/api/download` endpoints. It verifies that a token resolves to the
recorded conversion ID before downloading, checkpoints artifact results
per fixture, and recomputes `comparison.json`. It never calls
`new_consent`, `upload`, or `process`. Session credentials are
never placed in the saved results. Expired/unavailable sessions or
mismatched conversion IDs are recorded as unavailable.

The existing historical corpus runs did not retain tokens, so those
sessions cannot be recovered automatically from their conversion IDs.
If their session URLs were not saved and cannot be recovered from
browser history, backfilling those records is not possible using this
API. A new conversion is a separate, explicit action.

## Refresh a single hosted fixture with new sessions

To create **new** production and development conversion jobs for one
existing fixture, rather than trying mismatched historical session tokens:

```sh
BMRB_EXTRACT_ALLOW_REMOTE=1 uv run python -m bmrb_extract_evaluation.corpus_compare_run \
  --refresh-hosted \
  --path chemical_shifts/nmr_star/assigned_shifts.str \
  --targets hosted dev
```

The runner reuses `local.json` and submits only the named fixture to
each selected remote. Immediately after each new consent session is
created, its token is checkpointed in
`analysis/three-way-corpus/session-tokens.json` (mode 0600, ignored
by Git). Tokens are not recorded in `hosted.json`, `dev.json`,
or `comparison.json`. Existing observations are retained if the new
submission fails before a result can be checkpointed; fresh completed
observations replace the prior record for that fixture. Artifact ZIPs
are requested during terminal result collection, although download
may fail if server acknowledgment or approval is required.

Keep the token file private. Future artifact-only retrieval can use:

```sh
BMRB_EXTRACT_ALLOW_REMOTE=1 uv run python -m bmrb_extract_evaluation.corpus_compare_run \
  --backfill --token-map analysis/three-way-corpus/session-tokens.json \
  --path chemical_shifts/nmr_star/assigned_shifts.str --targets hosted dev
```

## Hosted conversion latency diagnosis

New observations include a `timing` object with:
- `session_create_seconds`: request time for new consent
- `setup_seconds`: session check, configuration, individual uploads, process submission
- `conversion_observed_seconds`: time from successful process request through observed terminal progress
- `poll_count` and `polling_seconds`: number of GET /progress requests and their cumulative client-observed latency
- `task_transitions`: timestamps (relative to process response) of changes seen by the polling client; these are **observations**, not exact server start/stop times
- `retrieval_seconds`: individual metadata endpoints and results ZIP download time

No timestamps are server-origin measurements. Network round-trip and scheduling delay are included in client observations. Refrain from attributing the full conversion interval to CPU execution until server queue/worker telemetry is available.

For a bounded diagnosis after the tests pass, run a targeted fresh refresh:

```sh
BMRB_EXTRACT_ALLOW_REMOTE=1 uv run python -m bmrb_extract_evaluation.corpus_compare_run \
  --refresh-hosted --path chemical_shifts/nmr_star/assigned_shifts.str \
  --targets hosted dev --delay 0
```

Existing `local.json` is reused; larger-scale remote submissions should
remain deferred until the timing data has been examined.

## Fresh, timed three-way single-fixture experiment

The following runs **exactly one** new local Docker conversion and one
new conversion on each hosted service, rather than refreshing all 121
local fixtures:

```sh
BMRB_EXTRACT_ALLOW_REMOTE=1 uv run python -m bmrb_extract_evaluation.corpus_compare_run \
  --refresh-local --refresh-hosted \
  --path chemical_shifts/nmr_star/assigned_shifts.str \
  --targets hosted dev --delay 0
```

Local result timing is stored on the corresponding `local.json` case
as `timing.conversion_wall_seconds` (the case-specific local conversion)
and `timing.shared_model_bootstrap_seconds` (shared Docker MAXIT
reference-model initialization). The overall local subprocess duration
is stored as `last_run_wall_seconds`. These should not be conflated:
a single-case run pays the entire model bootstrap cost, while a
multi-case run amortizes it across fixtures.

PDBj is internally called `hosted` and BMRB is internally called
`dev` in saved JSON. Each remote result records request timings,
observed task changes, and retrieval time. A progress HTTP timeout
retains its accepted conversion ID and partial timing observations.
Remote `conversion_observed_seconds` includes queue wait, HTTP
polling and observed execution: it is **not** CPU time. The measurements
are client-side and not precisely comparable to local converter CPU
time without server-side task tracing.

The targeted refresh preserves unrelated local, PDBj, and BMRB
observations, but replaces the prior observation for the named fixture.
Session tokens are stored separately in `session-tokens.json`.

## Local image profiles: BMRB and PDBj

The named profiles run independently of the hosted services, with separate
workspaces and observations under `analysis/corpus-profiles/<profile>/`.
Neither the recipes nor the runner pull Docker images. Both profiles fail
if a configured image is unavailable; they never silently use `:main`.

**Preserve existing BMRB-matching images before pulling or replacing `:main`:**

```sh
just corpus-profile-pin-bmrb
```

This aliases the *currently installed* default images as
`bmrb-extract/maxit:bmrb-2026-09-26` and
`bmrb-extract/utils-nmr:bmrb-2026-09-26`. This represents the observed
local versions at the time of the audit, not a cryptographically verified
remote BMRB deployment.

For PDBj, supply **verified** images matching utility 5.4.4 and the October
2026 resources. If those images have already been installed under unique
image IDs or immutable digests, select them explicitly:

```sh
export BMRB_EXTRACT_PDBJ_MAXIT_IMAGE='<verified-maxit-image-ref>'
export BMRB_EXTRACT_PDBJ_UTILS_NMR_IMAGE='<verified-nmr-image-ref>'
```

Alternatively, tag verified local images as
`bmrb-extract/maxit:pdbj-2026-10-17` and
`bmrb-extract/utils-nmr:pdbj-2026-10-14`. The PDBj profile will
not be runnable until these images are installed. The names alone do not
certify their contents.

Run exactly one fixture under each profile, then compare:

```sh
just corpus-run-profile bmrb chemical_shifts/nmr_star/assigned_shifts.str
just corpus-run-profile pdbj chemical_shifts/nmr_star/assigned_shifts.str
just corpus-compare-profiles chemical_shifts/nmr_star/assigned_shifts.str
```

Every run stores raw observations, workspace logs and exact local image IDs.
The comparison file summarizes validation outcomes and elapsed conversion time;
it does not assert semantic equivalence. Separate image profiles can coexist
in one local Docker installation. Changes to the default `:main` images
do not affect previously pinned local tags or image IDs.
