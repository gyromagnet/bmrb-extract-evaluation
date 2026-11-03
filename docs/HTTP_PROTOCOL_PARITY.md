# Hosted HTTP protocol parity

The hosted CLI adapter and the browser both use BMRB Extract HTTP endpoints.
The extracted local backend runs Docker converters directly and **does not**
produce equivalent HTTP traffic. Use a hosted CLI instance for protocol tests.

## Capture a CLI submission

From the evaluation repository root, with an existing P0 packet:

```sh
BMRB_EXTRACT_ALLOW_REMOTE=1 uv run bmrb-evaluate \
  --file coordinates:co-cif=analysis/p0-packets-v7/A01/files/00_reference_model.cif \
  --file chemical_shifts:nm-shi=analysis/p0-packets-v7/A01/files/01_reference_shifts.str \
  --file restraints:nm-res-cya=analysis/p0-packets-v7/A01/files/02_upper.upl \
  --target onedep --remote --instances pdbj_hosted \
  --capture-http --out analysis/protocol-cli/A01 --progress-json
```

Find the trace at `analysis/protocol-cli/A01/attempts/<attempt-id>/protocol/pdbj.jsonl`.
Each run creates a new attempt; the HTTP recorder is opt-in and records
only normalized request fields and response status codes.

Capture the browser using the existing Playwright P0 runner against the
**same** site and the **same** packet bytes. Its HAR is typically
`<browser-output>/A01/network.har`; inspect the actual output layout.

Compare:

```sh
just protocol-compare /path/to/network.har \
  /path/to/pdbj.jsonl analysis/protocol-comparison.json
just protocol-test
```

The comparison exits nonzero on differences and emits a JSON report.

## Interpretation and limitations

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
