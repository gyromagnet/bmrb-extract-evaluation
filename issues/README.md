# Reproduction cases

Each directory represents one separately tracked observation, suspected defect, compatibility limitation, or historically repaired bug. These categories are **not interchangeable**.

Run offline evidence checks from the repository root with `python issues/reproduce.py <directory>`. An optional `--output /path/to/actual-converter-output.str` is supported for the two identifier/author-label comparisons. No script submits data to hosted services, invokes Docker, or changes source evidence.

**OBSERVED** replays checked-in source/output or diagnostic evidence; **EVIDENCE ONLY** verifies part of a historical report; **MODELED** reproduces a documented mechanism, not the live service; **SCOPE ONLY** is not a proven bug; **BLOCKED** means the original pre-fix converter or a necessary artifact is unavailable (exit code 2). An offline evidence replay is not a new converter execution or a delta-minimized triggering input.

| Case | Classification | Offline check |
| --- | --- | --- |
| [nef-content-loss](nef-content-loss/README.md) | observed hosted data loss | nef-loss |
| [completion-without-preservation](completion-without-preservation/README.md) | observed workflow/validation gap | false-completion |
| [maxit-dictionary-access](maxit-dictionary-access/README.md) | observed deployment failure; permission cause hypothetical | maxit-dictionary |
| [shift-entity-id-loss](shift-entity-id-loss/README.md) | observed historical identifier loss; output bytes external | entity-id |
| [legacy-missing-shift-loop](legacy-missing-shift-loop/README.md) | historical discrepancy; invalid fixture; not confirmed upstream bug | legacy-shift |
| [cyana-unparsed-restraints](cyana-unparsed-restraints/README.md) | observed error; exact triggering records unknown | cyana-unparsed |
| [xplor-wildcard-dialect](xplor-wildcard-dialect/README.md) | unqualified compatibility, not confirmed defect | xplor-wildcards |
| [pipp-peak-mapping](pipp-peak-mapping/README.md) | observed warnings; not confirmed parser bug | pipp-warnings |
| [approval-required-http-409](approval-required-http-409/README.md) | fixed evaluation harness defect, not upstream bug | approval-contract |
| [methyl-author-label-loss](methyl-author-label-loss/README.md) | confirmed historical converter defect; repaired in local v16 fork | methyl-author-label |
| [dangling-shift-metadata-links](dangling-shift-metadata-links/README.md) | confirmed historical converter defect; repaired in local v10 fork | pending |
| [nef-missing-redundant-seq-id](nef-missing-redundant-seq-id/README.md) | confirmed historical converter defect; repaired in local v10 fork | pending |
| [experiment-method-uninitialized](experiment-method-uninitialized/README.md) | historical local fork fix | pending |
| [xeasy-standalone-translation](xeasy-standalone-translation/README.md) | historical local fork fix | pending |
| [missing-parent-list-identities](missing-parent-list-identities/README.md) | historical local fork fix | pending |
| [wrong-sequence-self-alignment](wrong-sequence-self-alignment/README.md) | historical local fork fix | pending |
| [nullable-diagnostic-content](nullable-diagnostic-content/README.md) | historical local fork fix | pending |
| [lost-translation-report-path](lost-translation-report-path/README.md) | historical local fork fix | pending |
| [optional-assembly-columns](optional-assembly-columns/README.md) | historical local fork fix | pending |
| [empty-required-shift-list](empty-required-shift-list/README.md) | historical local fork fix | pending |
| [output-statistics-null-schema](output-statistics-null-schema/README.md) | historical local fork and backend fix | pending |
| [extension-tag-ordering](extension-tag-ordering/README.md) | historical reproducibility defect; locally mitigated | pending |
| [initial-diagnostics-overwritten](initial-diagnostics-overwritten/README.md) | historical backend fix | pending |

Case descriptions link to original repository evidence rather than duplicating large source files or confidential hosted-session artifacts. The 1PQX NEF input is a real 317 KB source packet, not a proven minimal trigger. Minimizing the actual upstream failure requires a pinned matching runtime and controlled local conversions. See [POLICY.md](../POLICY.md) and [AGENTS.md](../AGENTS.md).
