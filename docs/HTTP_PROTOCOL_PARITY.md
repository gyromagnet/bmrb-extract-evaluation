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

## Evidence model

- Browser HAR `postData._file` and response `content._file` are resolved
  relative to the HAR directory. Paths escaping that directory are rejected.
- The browser's latest **pre-processing** `GET /api/upload_files`
  response supplies final ordinal/file-type assignments. Subsequent type
  updates from `PATCH /api/upload` also apply. CLI upload types are read
  directly from `POST /api/upload`.
- Browser refresh/polling requests do not affect the effective-state
  comparison. Conversion initiation counts and response statuses are checked.
- File hashes and sizes are compared only where evidence exists.
  Missing browser multipart request bodies are **unknown**, never assumed
  empty or equal. The A01 browser HAR lacks the three original upload bodies.
- Workflow target is compared when visible; if the browser's session target
  cannot be recovered, the result remains inconclusive.
- The A01 browser inventory establishes final types `co-cif`, `nm-shi`,
  `nm-res-cya` for ordinals 1–3; this matches the CLI type sequence,
  but does not prove byte-level equality.
- Scientific conversion/validation equivalence remains a separate test.

Both the HAR and private session evidence may contain credentials. Never
publish raw HAR attachments. Reports deliberately project a restricted set
of fields, excluding session tokens and cookies.

The offline tests use `httpx.MockTransport`; they require neither Docker
nor a hosted submission.
