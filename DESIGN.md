# Design: NMR extraction, conversion, and scientific conformance

## Mission and authority

This evaluation repository's primary purpose is to **independently assess the scientific correctness, completeness, transparency, and reproducibility** of the NMR extraction and conversion ecosystem. It is not initially a replacement for the hosted services.

The three systems under observation are:

1. **PDBj (primary)** — the service at https://bmrb-extract.pdbj.org, whose upstream implementation is maintained across repositories under https://github.com/yokochi47.
2. **BMRB (secondary)** — the production service at https://extract.bmrb.io used for the November 19 paired review; https://dev.extract.bmrb.io is a separate historical/development target. The two must not be conflated.
3. **Local** — the independently controlled reference/test implementation in this repository, executing the same underlying conversion utilities where possible.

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
- Reference expectations must be established independently through source inspection, format definitions/dictionaries, known-good datasets, and cross-checked semantic extraction. Independent validation must not merely restate the converter's output.
- Test both false acceptance and false rejection. Outputs must not invent scientific observations or silently change units, assignments, or relationships.
- If a property cannot be checked, record **unknown/not evaluated**, not `pass`.

### S3. Exhaustive evidence and intelligible errors

- Each supported source fact must be traceable to preserved, normalized, derived, rejected, or explicitly unsupported output/diagnostic evidence.
- Capture raw input, upload bundles, original names/type declarations, hashes, parsing/classification decisions, stage status, intermediate representations where accessible, output bytes, and structured reports.
- Diagnostics must identify actionable causes with source locations/records where available; avoid hiding primary failures behind generic success or post-processing errors.
- A failed hosted session is an important test result. The audit must still preserve all diagnostic evidence exposed by the service, while honoring its access controls.

### S4. Fair differential experiments

- Run comparable fixtures against **local, PDBj, and BMRB** independently.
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

The frontend, HTTP session management, hosting, task queues, notifications and deployment remain **outside the scientific core**. Reuse vetted upstream scientific code where its license and provenance permit; modifications must be test-backed and traceable. Do not reimplement an upstream parser or converter solely for appearance of independence; validation oracles should nevertheless be independently justified.

## Scope and staged goals

**Primary near-term goal:** diagnose defects in PDBj, document scientific correctness and data-fidelity problems, compare BMRB and local results, and produce reproducible, reviewable reports with clear uncertainty.

**Intermediate goal:** suggest or implement fixes to conversion logic, input/output handling, diagnostics, interface and deployment, with regression tests and evidence that improvements preserve scientific meaning.

**Long-term goal:** package extraction, conversion and validation into one or more separately installable Python distributions suitable for PyPI, with documented compatibility profiles and reproducible behavior approximating the hosted official services, without requiring hosted infrastructure. Pure-Python APIs should be separated from native/external utilities and Docker-dependent optional functionality.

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

## Review evidence ownership

The evaluation owns four distinct record classes: source provenance, packet definition, executed attempt and independently authored scientific assessment. Their v1 canonical paths, invariants and read-only export process are specified in [the evidence model](docs/EVIDENCE_MODEL.md). Original hosted inputs/outputs and protocol records remain immutable. Case descriptions and summary CSVs are generated from source/packet/attempt/assessment records; success reported by a service cannot create a passing scientific assessment.

## Test corpus scope

[Corpus scope](docs/CORPUS_SCOPE.md) and [scope-v1.toml](src/bmrb_extract_evaluation/data/scope-v1.toml)
define required workflows, reader coverage, selected interactions and explicit
exclusions. Every required case retains its place in the denominator while
prerequisites are blocked. Historical marginal frequencies prioritize tests;
they do not establish joint workflow frequencies or scientific validity.

The official catalog is packaged alongside the scope and is the canonical case
registry for selection and readiness reporting. Build snapshots bind both
contract hashes and packet manifests. Optional stress cases are explicitly
selected and do not expand the official denominator. Required cases with no
packet binding remain missing. Client dry-runs do not certify scientific facts.
