# Plan

## 1. Assemble initial test set

1. [ ] Formats submitted to OneDep during the **past five years**, based on a list requested from Masashi
2. [ ] Filtered subset of scraped test files (`test_files/scraped/`)
3. [ ] Edge cases
4. [ ] Additional test files from Kumaran

## 2. Compare hosted services

1. [ ] Run comparable input bundles through PDBj and BMRB; record source files, workflow mode, generated outputs, reports, and environment metadata.
2. [ ] Review outputs for scientific accuracy.

## 3. Evaluate results

1. [ ] Review preservation and scientific validity of converted content
2. [ ] Assess whether validation reports explain errors clearly and help depositors correct them.

## Repository consolidation

Package the existing experiment code before changing scientific behavior. Keep
fixture IDs, input bytes, upload roles and evidence schemas stable. Validate
installed wheels independently of either source checkout, then run a bounded
local conversion. Retain legacy backend entry points for the migration period.
Reconcile branch differences by content before retiring history or evidence.

## Scope-based qualification

Use coverage/scope-v1.toml to order individual reader and no-peak workflow
qualification before selected interactions and optional stress. Reconcile its
reader obligations with each pinned target's capabilities. The corpus readiness audit binds requirements and packet identities to client
results; native/scientific qualification must be incorporated independently
without treating blocked or unobserved results as passes. Retain the original 96-pair stress suite.
