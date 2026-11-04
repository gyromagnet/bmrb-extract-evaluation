# Changelog

## [Unreleased]

### Fixed

- Staged correlation reports now mark missing peak/restraint inputs
  `not_applicable` instead of inventing an unverified relation.
  Source coordinate files are also rejected as purported generated
  coordinate outputs. Regression tests guard both cases.
- Stage matrix planning was refactored under the repository's
  complexity and local-variable limits; local Ruff, type checking
  and 371 tests (one skipped) subsequently passed. The latest
  applicability changes are pending an additional local run.

### Added

- Stage-wise, **local-only** conversion experiment matrix with immutable
  source digests and independently auditable per-case packet subsets:
  standalone shift/model inputs, cross-file baselines, individual peak
  and restraint additions, and combined synthesis. Execution requires
  an explicit local target and single case ID.
- Offline source/coordinate-shift correlation and generated-output
  qualification report reusing existing source/semantic oracles.
  Unqualified/ambiguous source mappings and missing outputs remain
  explicit; the hosted NMR validation API is not a dependency.
- Hermetic regressions for source tampering, atom/residue mismatches,
  source-as-output errors, safe planning and local-only execution.

### Fixed

- Browser runner recognizes the consent-page `Proceed to file upload`
  control on older BMRB development frontends, waits for normal
  token-bound session creation, and refuses to bypass consent when
  session initialization fails; PDBj's sidebar route remains supported.
- Explicit maintenance warnings prevent automatic hosted submissions
  unless a separate `--allow-maintenance` override is provided.
  Such an override is not recommended during active maintenance.

### Fixed

- Distinguish terminal task statuses from `/api/progress done=true`
  and a settled browser UI. Do not qualify successful or failing
  journeys while the application still displays its working indicator.
- The final browser snapshot now uses the same HTML redaction path
  as other snapshots, instead of writing an additional unredacted
  page copy. HAR and tracing artifacts remain private evidence.

### Fixed

- The browser evidence runner now recognizes the observed spectral-peak
  auto-detection option for `nm-pea-any`, but still requires the exact
  server-persisted code before processing malformed-input controls.
- Navigation diagnostics no longer persist raw session-bearing anchor
  HTML or unredacted upload links; existing private HARs remain sensitive.

### Added

- Added a bounded, offline browser smoke gate for upload-only,
  successful conversion and failed/validation-error journeys. It requires
  observed task status, explicit visible UI evidence, and SHA-256-verified
  downloaded artifacts for successful journeys, without inferring scientific
  correctness.
- The Playwright evidence runner now captures the accepted processing
  response and redacted `/api/progress` task transitions with a bounded
  progress UI snapshot; live submissions remain explicitly opt-in.

- Reproducible matched 2L9R/BMRB 17484 CNS hydrogen-bond subset, immutable public
  originals, fact-checked RDC exclusions, all-model geometry and independent
  shift/restraint/coordinate preservation checks. Retain every raw violation and
  unresolved native warning; do not certify the complete deposition.

### Fixed

- Accept valid whitespace-separated loop values following a semicolon text
  delimiter; preserve their tokens and source positions instead of rejecting
  complete archived NMR-STAR records.

- Independently check XML well-formedness with entity-safe parsing, including
  malformed diagnostic controls; well-formed XML alone does not establish
  producer or schema conformance.

- Classify unsupported CNS/XPLOR selections as unverified scientific semantics
  instead of invalid source syntax. Continue checking other restraint files so
  an unsupported wildcard cannot hide a measured coordinate/bound conflict.

### Added

- Added an independently checked, purpose-scoped STAR/NEF shift core with
  immutable source provenance, scientific corruption/metamorphic tests,
  hash-bound repeated native evidence and an installed `just shift-core` CLI.
  Missing archival metadata remains distinct from a conversion-profile pass.


- Preserve an offline matched 2MTX/BMRB 25190 source candidate, immutable
  preparation and independent correspondence/BIOSYM geometry reports with
  explicit unchecked semantics and retained violations.

- Retain three complete archived 2BUG ARIA report groups as an explicit reader
  probe, with matching-context results and extraction limits.

- Retain the complete archived 5NIQ SYBYL table with extraction/transport limits,
  and record rejected constructed candidates and preserved originals accurately.

- Collect matching 2MTX coordinates/BMRB data with the archived BIOSYM specimen,
  and type the verified 6YEG ISD subfile explicitly; retain qualification limits.


- Defined a versioned, workflow-based corpus scope with reader obligations,
  selected format interactions, topology prerequisites and explicit exclusions.
  Historical counts remain provisional and do not imply joint usage frequencies.


- Independent source/geometry and bounded output-preservation audit commands.
  Unknown properties prevent scientific qualification; supplied evidence must
  match the packet input and retained output hashes.
### Changed


- Added installable packet assembly, collection, explicit execution, evidence and comparison commands; inputs are hash-verified before packet execution.


- Made the workflow scope the default official packet selection with a packaged
  case catalog, contract-bound build snapshots and a read-only readiness audit.
  The historical Cartesian matrix is an explicit stress suite. Missing and
  blocked obligations remain visible; official runs block unresolved prerequisites.

### Fixed

- Return failure for incomplete, unchecked, non-submittable or empty packet
  selections, so skipped checks cannot produce a successful acceptance gate.

- Build through the declared isolated backend range instead of the installed
  uv executable's potentially incompatible fast path.

- Reject unsupported BIOSYM header versions, missing model identities and
  nonfinite coordinate positions in matched-source checks.

- Bind negative XEASY results to the last recorded attempt and exact native
  error count, preventing stale or unrelated errors from counting as success.


- Repair documentation-derived peak and restraint fixtures, modern NMR-STAR
  saveframe metadata and synthetic polymer identity metadata; preserve original
  inputs as negative controls. Retain PIPP obligations as blocked instead of
  treating NMRPipe's selector as evidence for a PIPP peak reader.
