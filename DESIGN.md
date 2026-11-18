# Design: NMR extraction, conversion, and scientific conformance

## Mission and authority

This evaluation repository's purpose is to **independently test and document the existing PDBj and BMRB.io services**, including their scientific accuracy, completeness, transparency and reproducibility. It is **not** a replacement service, upstream converter development project, or forum for implementing vendor fixes. All actionable issues involving `yokochi47` software or the observed deployments are indexed in `UPSTREAM_ISSUES.md` for eventual reporting.

The three systems under observation are:

1. **PDBj (primary)** — the service at https://bmrb-extract.pdbj.org, whose upstream implementation is maintained across repositories under https://github.com/yokochi47.
2. **BMRB (secondary)** — the hosted service at https://dev.extract.bmrb.io (the currently observed BMRB endpoint).
3. **Local** — a controlled diagnostic comparator using **unmodified, pinned** `yokochi47/py-wwpdb_utils_nmr` container images and the existing `bmrb_extract` adapter. It is not a target system or a scientific authority.

These terms are **PDBj**, **BMRB**, and **local** throughout user-facing material. A software version match does not imply identical deployments, and agreement among these systems does not constitute scientific proof of correctness.

## Scientific invariants

### S1. Source information is preserved or explicitly accounted for

- All scientifically meaningful facts detectable from a supported input must remain recoverable from the result, subject only to **documented, reversible or scientifically justified** representation changes.
- Never silently omit an entity, atom, assigned chemical shift, uncertainty, ambiguity code, experimental observation, peak, restraint, topology relationship, coordinate, or other supported scientific datum.
- Formatting, row ordering, identifiers, encoding, units, and dictionary normalization may differ when semantics remain equivalent. Normalize **explicitly** and test reversibility or round-trip fidelity where meaningful.
- Preserve distinctions between unknown, missing, not applicable, zero, inferred, and experimentally measured values; preserve uncertainty, multiplicity, ambiguous assignments, and significant precision.
- Any deduplication, conflict resolution, repair, inference, aggregation, or rejection must have an explicit rationale and trace from input items to output items or diagnostic records.
- Inputs that are invalid, incomplete, ambiguous, or unsupported may legitimately be rejected. **No silent success, silent data loss, or misleading partial output** is acceptable. Do not demand acceptance of every syntactically parseable specimen.

### S2. Independent scientific validation

- Syntax acceptance, format identification, input scientific validity, conversion completion, output scientific validity, and cross-implementation equivalence are separate dimensions.
- A converter's own `OK` report is an observation, **not a scientific oracle**.
- Reference expectations must be established independently through source inspection, format definitions/dictionaries, known-good datasets, and cross-checked semantic extraction. **Manual expert inspection of original input and actual output is required for final scientific verdicts**; automated checks identify candidates and corroborate facts but never substitute for scientific review. See `docs/SCIENTIFIC_REVIEW_PROTOCOL.md`.
- Test both false acceptance and false rejection. Outputs must not invent scientific observations or silently change units, assignments, or relationships.
- If a property cannot be checked, record **unknown/not evaluated**, not `pass`.

### S3. Exhaustive evidence and intelligible errors

- Each supported source fact must be traceable to preserved, normalized, derived, rejected, or explicitly unsupported output/diagnostic evidence.
- Capture raw input, upload bundles, original names/type declarations, hashes, parsing/classification decisions, stage status, intermediate representations where accessible, output bytes, and structured reports.
- Diagnostics must identify actionable causes with source locations/records where available; avoid hiding primary failures behind generic success or post-processing errors.
- A failed hosted session is an important test result. The audit must still preserve all diagnostic evidence exposed by the service, while honoring its access controls.

### S4. Fair differential experiments

- Run comparable fixtures against **PDBj and BMRB** as the primary targets. Use local upstream containers only for supplementary diagnostics, never as a substitute for hosted evidence.
- Record all primary and supporting inputs, deposition/workflow mode, options, image IDs or digests, software/dictionary/resource versions, execution context, timestamps and timings, output file hashes, and observed errors.
- Distinguish differences introduced by input bundles, runtime/deployment settings, converter versions, dictionaries/resources, or scientific processing.
- Compare *semantic content* first using canonical, provenance-linked scientific observations; compare bytewise files separately. Different serialization does not imply scientific disagreement.
- Classify results as equivalent, differing, inconclusive, or not comparable; unobserved artifacts are **not evidence of equivalence**.
- Preserve historical runs and conditions for reproduction; do not mutate pinned images during comparison.

### S5. Controlled external operations

- Remote submissions require explicit authorization and adhere to rate/size limits and applicable service policies. Reuse previous sessions read-only for diagnosis when possible.
- Protect tokens and nonpublic scientific material; do not emit credentials or upload confidential data by default.
- Prefer local and read-only validation before expanding the hosted corpus. Tests must not depend on GitHub Actions.

## Architectural boundaries

The project should evolve into separately testable components with clear interfaces:

1. **Source inventory and format identification** — raw bytes, declared/detected types, source provenance, completeness checks.
2. **Parsing and semantic extraction** — format-aware records and relationships with locations, provenance and uncertainty; no conversion-specific web/deployment responsibilities.
3. **Conversion adapters** — wrappers for MAXIT and `py-wwpdb_utils_nmr` (and other upstream converters as required), with pinned execution configuration and explicit inputs/outputs.
4. **Independent validators** — structural, schema/dictionary, scientific, preservation and metamorphic/round-trip checks; independent of the converter's self-reported status.
5. **Artifact and evidence recorder** — immutable or content-addressed inputs/outputs, metadata, diagnostics, transformations, environment identity and attempt IDs.
6. **Comparison engine** — normalized semantic comparison, discrepancy classification and reproduction packages across local/PDBj/BMRB.
7. **Execution and service adapters** — Docker/runtime, hosted APIs, later UI and deployment integration, isolated from scientific logic.

The frontend, HTTP sessions, hosting, task queues, notifications and deployment are **systems under observation**, not components to replace. The local adapter may invoke pinned, unmodified upstream software. Do **not** implement upstream parser, converter, frontend or deployment fixes here. Independent review and evidence-capture tooling may be improved without changing observed outputs.

## Scope and staged goals

**Primary goal:** acquire original scientific submission packets and record end-to-end outcomes at the existing PDBj and BMRB.io instances. Capture immutable evidence and obtain independent manual scientific review.

**Intermediate goal:** classify and reproduce technical and scientific discrepancies, distinguish source defects from service defects, and maintain `UPSTREAM_ISSUES.md` with eventual report-ready records.

**Long-term goal:** maintain a reproducible, separately usable **evaluation harness**, review packets and evidence reports. Packaging the evaluation harness is in scope; shipping a replacement converter or hosting stack is not.

Exact hosted equivalence depends on upstream versions, resource datasets, configuration and build provenance, and is an empirically measured goal rather than an unconditional promise.

## Qualification requirements

Qualification is purpose-scoped and names its executable profile. A constructed
scientific conversion control may certify all facts admitted by a closed
profile without certifying experimental provenance or archival completeness.
Record `profile_qualified` separately from `full_deposition_qualified`; unchecked
properties and missing archival metadata remain explicit. A profile certificate
does not promote unrelated official candidates or remove required obligations.

A scientific result is **qualified** only when all applicable evidence exists: independently established fixture expectations; proven accounting for meaningful source facts; structured and explicit diagnostics; verified input bundle identity; output capture and semantic comparison; software/resource provenance; and repeatability or a documented uncertainty. Unavailable output access, unresolved semantic interpretation, or mismatched auxiliary inputs prevents a claim of full equivalence.

See `PLAN.md` for sequence, `STATUS.md` for current state, and `TODO.md` for immediate actions.

## Repository ownership

This repository owns experimental corpus acquisition, packet assembly, fixture
selection, hosted service adapters, evidence retention, comparisons and findings.
`bmrb_extract` supplies local conversion APIs and runtime adapters. Spinbrycg
supplies reusable format and scientific capabilities through its package layers.
Neither library depends on this repository or its fixture checkout.

Packet construction is offline. Execution verifies each selected input against
its packet manifest before starting a client. Attempt evidence is separate from
packet identity. Corpus and output roots are operator inputs, never inferred
from the installed package location. Set `BMRB_EXTRACT_EVALUATION_ROOT` when
running outside the corpus checkout; use absolute output paths for durable runs.

The independent shift checker remains an evaluation oracle with explicitly
bounded semantics. Moving it into the converter or substituting converter
acceptance for independent expectations would weaken its evidentiary role.

## Test corpus scope

[Corpus scope](docs/CORPUS_SCOPE.md) and [scope-v1.toml](coverage/scope-v1.toml)
define required workflows, reader coverage, selected interactions and explicit
exclusions. Every required case retains its place in the denominator while
prerequisites are blocked. Historical marginal frequencies prioritize tests;
they do not establish joint workflow frequencies or scientific validity.

The official catalog is packaged alongside the scope and is the canonical case
registry for selection and readiness reporting. Build snapshots bind both
contract hashes and packet manifests. Optional stress cases are explicitly
selected and do not expand the official denominator. Required cases with no
packet binding remain missing. Client dry-runs do not certify scientific facts.
