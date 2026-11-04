# PDBJ-0002 — Hosted BMRBdep conversion fails in BmrbAnnTasks

**Observed:** 2026-11-04, bounded PDBj browser smoke, case
`bmrbdep-nmrstar-shifts` from
`analysis/qualification-20261030-v9-full`.

**Qualification:** confirmed hosted execution failure; root-cause
alignment with an independently repaired local defect is strong, but
the exact deployed source/image identity and whether any other
configuration difference contributes remain unverified.
The intended *successful* browser journey did not qualify.

## Retained evidence

Private local archive (do not commit): `analysis/browser-smoke-positive-20261104.zip`.
The archive contains reusable browser session data.

- Submission target: `bmrbdep`, confirmed by `GET /api/session`.
- Uploaded `00_assigned_shifts.str`, 1,748 bytes,
  type `nm-shi`, SHA-256
  `2d2d62eedb6304f8be12ddf4aa70367141fa0dfc2385bfe413a7ecc938d585ca`.
  The persisted file inventory reports the matching filename, size
  and type, but no independent multipart-byte hash.
- One `POST /api/process` received HTTP 202.
  The resulting conversion is `C_8000219`, server-reported
  `commit_sha=605c534ecd922300de6a8da9768bc98c9448f68f`
  (the meaning of this SHA must be independently identified).
- `GET /api/progress` reached terminal `done=true`.
  `convert_model=completed`; `convert_nmr_data=failed`;
  `validation_status=unknown`. The session status was `failed`.
- Browser showed a failure message and a Python traceback.
  There were no downloaded artifacts, so scientific output
  preservation was not evaluated.
- The browser was displaying application versions `0.8.10 / 5.4.5`;
  these alone do not pin the underlying Python converter image.

The relevant server traceback ends:

```text
.../wwpdb/utils/nmr/ann/BmrbAnnTasks.py:4059
exptl_data_col = lp.tags.index('Experimental_data_reported')
ValueError: list.index(x): x not in list
```

## Existing local repair

`docs/FIXTURE_QUALIFICATION.md` records a previous independently
reproduced converter defect: a minimal `Entity_assembly` loop can
lack the optional `Experimental_data_reported` column, and the
annotation code indexes the missing tag. The local fork repairs the
nullable annotation column and its regression case. The official v9
review reports local native `ok` with zero errors for this case,
but its full scientific source/deposition qualification is
`unverified`. Local success is not proof of hosted scientific
correctness or deployed-code identity.

This hosted traceback is consistent with the deployed converter
missing that specific repair. It is not evidence of a browser-upload
format mismatch, failed upload, or an intrinsically malformed NMR-STAR
input. Confirm the source revision underlying the server's process
`commit_sha`, reproduce using the exact `bmrbdep` bundle, and
deploy/test the already isolated upstream-compatible repair in the
appropriate environment before closing the issue.

## Follow-up

1. Pin the PDBj deployment converter/dictionary/image identity and
   trace the SHA reported by `POST /api/process` to its actual source.
2. Reproduce the failure on the deployed revision locally with the
   same input digest and run the local regression against the
   `Experimental_data_reported` annotation path.
3. Verify the repaired source by a new hosted conversion, independently
   retaining output and validation reports. Do not infer completion
   from HTTP 202 or a UI dialog.
4. Keep the already captured upload configuration PASS and missing
   multipart-byte evidence separate from this converter failure.

A separate runner issue was discovered in this capture:
`task_states.jsonl` contained literal `\\n` delimiters rather than
newline records, and the download collector attempted to click
`/download?token=...`, a router link, as if it were a direct file
download. Both are patched on the browser-smoke branch, pending local
validation.
