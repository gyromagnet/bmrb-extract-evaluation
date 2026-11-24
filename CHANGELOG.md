# Changelog

Notable changes to the evaluation tools and evidence artifacts. Detailed implementation history is recorded in Git.

## [Unreleased]

### Added

- Four hash-bound factorial 6SVC filename/comment causal probes with per-fact expected and observed records; observed bidirectional misclassification and annotation-dependent direction changes on utils-nmr 5.4.6.
- Matched 6SVC local CYANA upper/lower/combined-input experiment with pinned source slices, fresh conversion evidence, and exact directional bound-fact comparison; recorded the local 5.4.6 reproduction of the lower-bound reversal defect.

- Offline hash-bound 2L9R CNS and 6SVC CYANA restraint witnesses, with exact multiplicity and bound-direction comparison and explicit reproduction of historical archive loss.

- Public wwPDB Version 1/Version 2 archive-pair acquisition and descriptive STAR-loop triage for six accession-linked studies, with immutable download checksums and explicit unavailable-file records. These comparisons do not certify scientific preservation.

- Canonical source, packet, conversion-attempt and independent scientific-assessment records, a 26-case review catalog, a 72-row coverage catalog and a 695-file immutable evidence inventory.
- Deterministic, offline `bmrb-review` export and verification commands, with checks for source/packet associations, submitted roles, conversion logs, download manifests, hashes, generated views and unexpected files.
- Reviewer-facing paired PDBj/BMRB production dossier with exact submitted inputs, redacted conversion logs, hosted outputs and explicit limitations.
- Independently checked, purpose-scoped NMR-STAR/NEF shift controls, negative/metamorphic tests and hash-bound repeated local evidence.
- Matched 2L9R CNS hydrogen-bond and 2MTX/BMRB 25190 BIOSYM source probes, with preserved original materials, geometry findings and unresolved interpretations.
- An official scope/case catalog with reader, workflow and interaction obligations, plus provenance-bound candidate building, audits, client execution and comparisons.
- Historical source-acquisition provenance, archive pointers, and documentation of public PDB native-format source availability and its limits.

### Changed

- Reduced the active repository by retiring superseded November 5 review packets, November 19 acquisition staging, P0 browser runner and duplicated helpers. The complete pre-cleanup tree remains at `archive/review-evidence-before-cleanup-20261123`; unique original source acquisitions remain in the active tree.
- Moved review interpretation into canonical supporting records; case READMEs and summary CSVs are derived views, not independent scientific authority.
- Made the workflow scope the default official packet selection. The 96-pair Cartesian matrix remains available as optional stress; required-but-blocked obligations stay in the qualification denominator.
- Explicitly distinguished BMRB production and development endpoints; recorded local, PDBj and BMRB comparisons without treating deployment/version similarity as proof of equivalence.
- Strengthened package build isolation and the separation of evidence capture, scientific validation and hosted execution.

### Fixed

- Hosted download approval/retrieval, retained ZIP hashes, aggregate extraction limits and evidence preservation across failed retries.
- Parsing of whitespace-separated loop values following a semicolon-delimited text field, with preserved source positions.
- XML well-formedness checks using entity-safe parsing, without confusing syntax acceptance with schema/producer validity.
- Classification of unsupported CNS/XPLOR semantics and continuation of other restraint checks despite unsupported wildcard constructs.
- BIOSYM header/model/coordinate validation, negative XEASY attempt attribution and preservation of native failure evidence.
- Several documentation-derived peak/restraint fixtures and synthetic polymer metadata, while retaining original inputs as negative controls.

### Removed

- Obsolete tracked `review-packets/`, `source-packets/`, `p0_suite/`, the packaged P0 runner, duplicated `complete_verified_packets.py` and the superseded root scope symlink. Historical runs remain accessible through the archival Git ref.
