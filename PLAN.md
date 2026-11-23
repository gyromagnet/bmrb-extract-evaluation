# Plan

This document records execution strategy; [DESIGN.md](DESIGN.md) defines the scientific and architectural requirements, [STATUS.md](STATUS.md) reports current evidence, and [TODO.md](TODO.md) contains immediate work.

## 1. Establish an authoritative matched-source baseline

Use immutable public source material and full acquisition provenance to construct one scientifically coherent OneDep-style bundle with coordinates, chemical shifts and restraints but no required peak list. Start with 2MTX/BMRB 25190 only while its BIOSYM producer semantics are recoverable; otherwise switch to a better-documented CNS/CYANA source. Keep full original entries and explicitly label any derived shifts-only or extracted-restraint view.

Independently establish atom and residue mappings, source facts, ensemble/averaging conventions, original units and restraint tolerances. A positive control is admitted only when every asserted relationship has a justified disposition; native warnings and unchecked properties remain visible. Investigate publicly archived native restraint material without assuming it reproduces the exact OneDep upload; see [source availability](docs/DEPOSITION_SOURCE_AVAILABILITY.md).

## 2. Replace synthetic geometry and qualify individual readers

Replace shared synthetic geometry in *scientific positive* packets with provenance-bound matched bundles, preserving the old fixtures as constructed or negative controls. Bind each new packet to source bytes, upload roles and expected scientific facts.

Qualify individual dialects with one real positive and a targeted single-cause negative before expanding pairwise interactions. Resolve ARIA report completeness, 6YEG numbering, the 5NIQ modified-residue mapping, a genuine PONDEROSA export and the PIPP capability/unsupported decision. For AMBER, GROMACS and CHARMM, require matched topology, parameter/include files and an independently checked atom-index map before counting positive coverage.

## 3. Extend independent scientific preservation checks

Cover semantic distinctions in NMR-STAR/NEF and native readers: uncertainties, ambiguity and pseudoatoms, missingness, units, multiple lists, author numbering, peak dimensions, restraints and ensemble coordinates. Pin producer versions, resource/dictionary identities and applicable format rules. Require corruption and metamorphic controls for silent loss, invention, duplication, changed precision/units, assignment changes, incorrect acceptance and unjustified rejection.

Independent scientific expectations must not be inferred from converter completion or a second converter's agreement. Preserve the source-to-output trace and mark unsupported or unchecked properties explicitly.

## 4. Qualify the official corpus locally

Follow the packaged `src/bmrb_extract_evaluation/data/scope-v1.toml` contract. Qualify individual readers and no-peak workflows first, then unified/replacement workflows and the 17 required interactions; retain the remaining 79 historical pairs as optional stress. Bind every result to packet hashes, selected options, target/image/resource identities, native diagnostics and scientific checks.

Report each of 137 obligations separately across provenance, integrity, native outcome, diagnostics and scientific correspondence. Blocked/unobserved obligations remain in the denominator. A bounded conversion-profile qualification is not equivalent to full archival deposition qualification.

## 5. Reassess hosted behavior after local controls are defensible

Compare pinned local results with PDBj and BMRB under equivalent bundles, explicitly separating BMRB production and development. First re-examine retained sessions and public deployed-version evidence read-only. Any fresh hosted submission requires explicit operator authorization and must preserve service-specific logs, download access limits and immutable evidence identities.

Only after independently reviewed facts exist should the project classify a result as a confirmed scientific converter defect, an expected rejection or inconclusive. User-facing findings and regressions follow those classifications.
