# Hosted HTTP protocol parity

Compare **effective backend submission state**, not positional HTTP requests.
The hosted CLI adapter and browser both call BMRB Extract HTTP endpoints.
Local Docker conversion does not send equivalent HTTP traffic.

## Record hosted CLI traffic

```sh
BMRB_EXTRACT_ALLOW_REMOTE=1 uv run bmrb-evaluate \
  --file coordinates:co-cif=analysis/p0-packets-v7/A01/files/00_reference_model.cif \
  --file chemical_shifts:nm-shi=analysis/p0-packets-v7/A01/files/01_reference_shifts.str \
  --file restraints:nm-res-cya=analysis/p0-packets-v7/A01/files/02_upper.upl \
  --target onedep --remote --instances pdbj_hosted \
  --capture-http --out analysis/protocol-cli/A01 --progress-json
```

**Do not repeat this remote submission merely to compare the evidence.**
The CLI already produced a trace for A01 at:

`analysis/protocol-cli/A01/attempts/c1506d3f-e426-4fe6-a445-a96b51f4573b/protocol/hosted.jsonl`

The filename is `hosted.jsonl`, **not** `pdbj.jsonl`, because the PDBj
instance maps internally to the `hosted` runner.

## Compare existing A01 evidence offline

```sh
just protocol-compare \
  analysis/p0-sidebar-test/A01/network.har \
  analysis/protocol-cli/A01/attempts/c1506d3f-e426-4fe6-a445-a96b51f4573b/protocol/hosted.jsonl \
  analysis/protocol-comparison-A01.json
just protocol-test
```

Run from the evaluation repository root. The comparison does not contact
the backend or create a new session.

Exit codes: **0** means proven equivalent across all tracked dimensions;
**1** indicates a material mismatch; **2** indicates incomplete evidence
without a demonstrated mismatch.

- Session IDs, tokens, cookies, timestamps, multipart boundaries and repeated
  progress/download polls are excluded. Request ordering, workflow settings,
  upload types and upload digests remain material.
- The HAR adapter reads inline `postData.text` or `postData.params`.
  **Playwright HAR attachments stored separately are not yet decoded.**
  Missing multipart content can therefore yield an inconclusive mismatch.
  Do not classify such a mismatch as a verified protocol defect.
- The comparison is deliberately strict for endpoint order and field values.
  Browser-only consent or inventory requests may appear as differences and
  require explicit classification before changing the baseline.
- Only response status codes are captured by the CLI hook. Scientific output
  comparison and offline replay of server responses are separate tasks.
- HTTP traces omit common token/cookie fields, but **raw HAR files, existing
  hosted session evidence, and filenames may still be sensitive**. Do not
  publish these artifacts without review.
- The recorder does not submit anything unless `--remote` and
  `BMRB_EXTRACT_ALLOW_REMOTE=1` are both explicitly set.
- The tests use `httpx.MockTransport` and require neither Docker nor network.

## Approval and official download contract (2026-11-05)

Implementation inspected at upstream commit
[`68e596df797c005d3ae412bd74a9a0aed0366fc7`](https://github.com/yokochi47/bmrb-extract/tree/68e596df797c005d3ae412bd74a9a0aed0366fc7).
The relevant owners are `backend/app/app.py` (`get_session`, `approve_session`,
`download_results`) and `frontend/src/app/pages/page.summary.ts`
(`acknowledgeableKeys`, `hasBlockingError`, `patchApproved`). This source snapshot
is contract evidence, not proof that every hosted deployment runs this commit.

1. `GET /api/session?token=…` exposes `expired`, `consented`, `status`,
   `conversion_id`, `approved`, and `downloaded`.
2. The frontend reads `GET /api/nmr_validation?token=…`, and coordinate validation
   when a coordinate viewer is present. Real NMR errors and failed sessions block
   approval. Potential errors, warning groups with level >= 1, and geometry
   metric tables require acknowledgment. With no issues the frontend approves
   automatically once the reports resolve.
3. `POST /api/approve` with JSON `{token, approved: true}` persists acknowledgment.
   It returns `{approved: true}`. Missing/malformed input returns 400; unknown
   session 404; unprocessed or already-downloaded session 409. The backend setter
   itself does not enforce all frontend scientific checks. Never use that fact
   to bypass review. Frontend failure logs an error and does not update local
   approval state.
4. `GET /api/download?token=…` requires server session status `completed` AND
   approval. Incomplete conversions and missing approval produce distinct 409
   errors. A successful download marks output rows downloaded, records download
   metadata, and sets session `downloaded=true`, locking further uploads. It
   retrieves a deposition bundle; it does not itself submit a deposition.

The runner discovers session state before retrieval and defaults to leaving
unapproved sessions unchanged (`ApprovalRequired`). Explicit
`download_artifacts(..., approve_reviewed=True)` acknowledges reviewed issues;
its POST response and a fresh session GET must both confirm approval before
retrieval. The legacy comparison CLI exposes this only through
`--backfill --path <fixture> --approve-reviewed-results`, with the existing
remote authorization gate. This option is an operator acknowledgment, not a
scientific-validity result. The explicit-file CLI does not automatically approve.
Official download locks even a previously approved session.

Failures use fixed labels and HTTP codes, never server error strings or
credential-bearing exception URLs. Existing evidence directories are preserved.
ZIPs are fully validated in staging before publication; unsafe/duplicate paths,
symlinks, excessive entries and extraction sizes are rejected. Limits are
100 MB per file, 250 MB aggregate, and 1,000 entries. Original ZIP bytes and their
SHA-256 are retained alongside extracted-file hashes. HTTP response buffering
itself is not yet streamed/bounded.

## Deployment identities

`pdbj_hosted` is PDBj production (`https://bmrb-extract.pdbj.org`),
`bmrb_development` is BMRB development (`https://dev.extract.bmrb.io`), and
`bmrb_production` is BMRB production (`https://extract.bmrb.io`). The historical
`bmrb_hosted` identity remains an alias for development, with its old evidence
unchanged. Internal runners are `hosted`, `dev`, and `production`. Existing
execution defaults remain unchanged; production requires explicit selection
with `--instances bmrb_production`. Selected runs capture endpoint-specific
version snapshots. Reported version equality does not prove deployment equality.
