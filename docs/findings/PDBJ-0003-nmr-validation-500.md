# PDBJ-0003 — `nmr_validation` returns HTTP 500 on failed negative conversion

**Observed:** 2026-11-04 on `https://bmrb-extract.pdbj.org`. Existing consented
`negative-peak-malformed-xml` session (2026-10-30 v9 packet).
**Confidence:** API failure confirmed; exact exception not captured.
A concrete upstream error-formatting defect is a strong candidate cause.

## Endpoint isolation on the same session

| Read-only endpoint | HTTP | Result |
| --- | --- | --- |
| `GET /api/progress` | 200 | Task/session status available |
| `GET /api/nmr_preview` | 200 | `available=true`; structured NMR content |
| `GET /api/output_statistics` | 200 | `available=true`; report statistics |
| `GET /api/output_files` | 200 | File metadata |
| `GET /api/log?task=convert_nmr_data` | 200 | Human-readable task log |
| `GET /api/nmr_validation` | **500** | No validation groups returned |

Prior session evidence: both conversion tasks completed, final
`/api/progress done=true`, `session.status=failed`, NMR
`report_status=Error`. The server classified the malformed XML
upload as `nm-pea-any` and the report text contained a syntax error
described as a TOPSPIN peak-list problem, alongside distinct CNS
hydrogen-instantiation errors. The official `GET /api/download`
returns expected HTTP 409 for a failed session; that endpoint is
state-changing when allowed and must not be probed as a diagnostic
fallback.

Because `nmr_preview` and `output_statistics` access the same
`convert_nmr_data` JSON task report, a missing/unreadable report
file is less likely than an error specific to formatting validation
rows. The 500 is an observable public API failure; without a
deployed traceback the precise exception is unverified.

## Concrete source-level defect in upstream validation presentation

Upstream `yokochi47/bmrb-extract/backend/app/app.py`,
`_nmr_describe(item, is_error)`, currently contains:

```python
desc = str(item.get('description', ''))
if is_error and 'Syntax error' in desc:
    idx = desc.index('[Syntax error]')
    parts += html.escape(desc[:idx]) + '<pre>' + html.escape(desc[idx:]) + '</pre>'
else:
    parts += html.escape(desc)
```

The condition accepts *unbracketed* `Syntax error`, while
`.index()` demands the exact `[Syntax error]` marker. For
`'Syntax error as a TOPSPIN spectral peak list file'`,
`desc.index('[Syntax error]')` deterministically raises
`ValueError: substring not found`. This is independently
established from the source and the supplied example text.
Whether that exact unbracketed string occurs in the saved raw
NmrDpUtility error row remains to be confirmed.

### Minimal upstream patch

```python
marker = '[Syntax error]'
if is_error and marker in desc:
    idx = desc.index(marker)
    parts += html.escape(desc[:idx]) + '<pre>' + html.escape(desc[idx:]) + '</pre>'
else:
    parts += html.escape(desc)
```

The special formatting applies only when its delimiter is actually
present; unbracketed descriptions are displayed safely as ordinary
escaped text. Do not apply a placeholder marker or suppress the
whole error row.

### Upstream regression tests

```python
def test_unbracketed_syntax_error_does_not_crash():
    message = 'Syntax error as a TOPSPIN spectral peak list file'
    assert _nmr_describe({'description': message}, True) == message

def test_bracketed_syntax_error_preserves_preformatted_detail():
    value = _nmr_describe(
        {'description': 'At line 3 [Syntax error] <EOF>'}, True
    )
    assert '<pre>[Syntax error] &lt;EOF&gt;</pre>' in value

def test_non_syntax_error_is_escaped():
    assert _nmr_describe({'description': '<bad>'}, True) == '&lt;bad&gt;'
```

Ideally add a route-level test that loads a minimal NmrDpUtility
report containing the unbracketed message and verifies
`GET /api/nmr_validation` returns HTTP 200 with one visible
error row instead of 500.

## Confirmation and remediation

1. Obtain the backend traceback for this existing session's
   `GET /api/nmr_validation` 500; compare with
   `_nmr_describe(...).index('[Syntax error]')`.
2. Check the raw `convert_nmr_data` JSON report (on server or
   in an authorized local backend fixture) to confirm the
   exact error `description` text and type; do not mistake
   task log prose for a serialized report row.
3. Apply the minimal patch and regression tests to the
   applicable upstream/deployment branch; qualify locally.
4. Recheck the **existing** PDBj negative session's
   `/api/nmr_validation` after deployment. No conversion
   resubmission or cross-instance trial is required to isolate
   this error.

The evidence archive and raw session token must remain private.
The frontend and deployed Python image are not pinned by a
version string alone.
