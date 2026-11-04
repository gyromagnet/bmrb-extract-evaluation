# P0 scientific-review Playwright runner — diagnostic revision

Replaces `run.py` and `review.py` from the earlier package. The packet suite
is unchanged. Each case uses an isolated browser context.

## Install

```sh
unzip -o ~/Downloads/p0_runner_diagnostics.zip -d .
uv run --with playwright python -m playwright install chromium
uv run python -m unittest -v test_run.py
```

## Execute

**Visible browser is the default** (use `--headless` to omit the window):

```sh
uv run --with playwright python run.py \
  --packets analysis/p0-packets-v7 \
  --output analysis/p0-review-diagnostics \
  --site bmrb-dev --cases A01 A02 --submit

uv run --with playwright python run.py \
  --packets analysis/p0-packets-v7 \
  --output analysis/p0-review-headless \
  --site bmrb-dev --cases A01 A02 --submit --headless
```

Do not use `--allow-blocked` for scientific acceptance runs unless the case's
unresolved compatibility is explicitly part of the experiment.

## What changed

* `/info` is treated as the instructions/consent page. The runner checks
  consent, proceeds to upload, then attempts deposition target selection.
  It verifies the actual server session target before uploading and fails
  closed if the target cannot be established.
* Formats are verified by **persisted `/api/upload_files` `file_type`**, matched
  by filename, not a dropdown's displayed text or list position.
* Every case captures Playwright `trace.zip`, `network.har`, structured
  `actions.jsonl`, API responses, console/page errors, request failures,
  and step screenshots/DOM/control snapshots. On failure, `failure.*`
  artifacts are captured. Server status changes and downloads are retained.
* Headed is default; `--headless` is optional; `--headed` explicitly requests
  headed. The flags are mutually exclusive.

The script does **not** assert scientific validity from processing success.
It has been syntax and unit tested, not run against the remote service.

**Security:** HAR files, raw API responses, traces and HTML may include live
session tokens, private URLs, or data. Treat ZIPs as sensitive, do not commit
or publish them, and redact tokens before wider sharing.

## Sidebar navigation fix (Nov 3)
The instructions page displays a consent checkbox but **no** "Proceed to file upload"
button. Once checked, the runner clicks the **Upload files** item in the left
navigation sidebar. It searches exact-text controls in the left 320 pixels,
checks for the file input after navigation, and records `upload_navigation_candidates`
actions. If the sidebar remains blocked, it saves
`consent_navigation_stalled.{json,html,png}` and the complete Playwright trace.

Headed Chromium remains the default; `--headless` is optional. Avoid replacing
`run.py` with an older version when testing this patch.

## Browser upload-byte evidence

For focused protocol checks, the Playwright runner records
`<output>/<case>/browser_upload_evidence.json`. It observes
outgoing multipart upload requests, records only file names, byte counts,
SHA-256 hashes, and verifies them against both the selected source files
and the final server upload inventory. The finalized HAR digest binds
this evidence to the exact browser capture. Missing request-body access,
ambiguous filenames, or inventory disagreements are **inconclusive**.

Example (uploads to the selected hosted environment; **does not start
conversion** because `--submit` is absent):

```sh
uv run --with playwright python run.py \
  --packets analysis/p0-packets-v7 \
  --output analysis/p0-upload-integrity \
  --site pdbj --cases A01 --headless
```

This still creates a remote session and uploads files. Run only when
that external operation is intended. The prior A01 HAR cannot recover
missing upload request bodies retrospectively.

For instructions on comparing a fresh browser capture against a CLI
trace, see [Tiered qualification](docs/TIERED_QUALIFICATION.md).

## Packet path preflight

The browser runner requires a packet suite whose layout is
`<packets-root>/<case>/packet.json`. An isolated Git worktree may not
contain locally generated or ignored packet suites from another checkout.
The runner now exits with an argument error before launching a browser
if the suite is missing, empty, or any requested case is absent.
`--cases` must have at least one case name when supplied.

Check before starting a remote upload:

```sh
test -f analysis/p0-packets-v7/A01/packet.json
find ~/code/bmrb-extract -path '*/A01/packet.json' -print
```

If the manifest is in another checkout, pass the absolute path to the
**suite root** (the directory containing `A01`) through `--packets`.
Do not interpret `summary.json` containing `[]` as a successful
browser or upload-integrity test.
