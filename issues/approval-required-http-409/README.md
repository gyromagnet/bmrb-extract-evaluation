# Download attempted before session approval

**Classification:** fixed evaluation harness defect, not upstream bug.

The earlier evaluation client tried downloading a completed session without the separate POST /api/approve step, receiving HTTP 409.

## Minimal reproduction / evidence replay

```sh
python issues/reproduce.py approval-required-http-409
```

**Expected:** A local state-machine model returns 409 before approval and 200 afterward.

**Limits:** The model is not an HTTP request to the live service; the corrected approval sequence already downloaded the two historical positive controls.

**Source:** [docs/HTTP_PROTOCOL_PARITY.md](../../docs/HTTP_PROTOCOL_PARITY.md).
