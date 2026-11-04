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
- [ ] Capture browser-selected file bytes/digests at the browser upload
  boundary, with a trustworthy mapping to upload ordinal; validate against
  independently recorded CLI hashes.
- [ ] Verify representative successful and failing browser journeys,
  including visible progress, error handling, and downloadable artifacts.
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
