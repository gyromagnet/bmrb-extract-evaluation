# Changelog

## [Unreleased]

### Added

- Central `UPSTREAM_ISSUES.md` register with evidence, attribution,
  scientific-review and reporting states; manual source/output review
  protocol and hosted-evaluation scope clarified.

- Explicit BMRB development and production deployment identities, preserving the
  historical development alias and existing execution defaults.

- Reproducible matched 2L9R/BMRB 17484 CNS hydrogen-bond subset, immutable public
  originals, fact-checked RDC exclusions, all-model geometry and independent
  shift/restraint/coordinate preservation checks. Retain every raw violation and
  unresolved native warning; do not certify the complete deposition.

### Changed

- Default local converter image now uses the immutable upstream
  `yokochi47/py-wwpdb_utils_nmr` local Docker image ID rather than the modified fork.
  The ID is not a verified upstream registry digest; historical evidence
  and explicit comparison profiles are unchanged.

### Fixed

- Discover hosted download approval state and support explicit acknowledgment of
  reviewed results before retrieval. Preserve original ZIPs and hashes, enforce
  aggregate extraction limits, and protect retained evidence during failed retries.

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
