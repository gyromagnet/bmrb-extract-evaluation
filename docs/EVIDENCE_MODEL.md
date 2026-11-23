# Review evidence ownership and deterministic export

The evaluation repository distinguishes **four independent records**. The scientific-review dossier is a view of those records and retained hosted bytes, not an additional authority. A successful conversion cannot create a passing scientific assessment.

| Record | Authoritative location | Meaning |
| --- | --- | --- |
| **Source** | `supporting-records/<case>/provenance.json`; original bytes under `test_files/` and exact submitted bytes under `scientific-review/cases/<case>/inputs/` | Source origin, identity, modifications, scientific provenance and limitations |
| **Packet** | `supporting-records/<case>/submission.json` | Declared workflow, ordered upload plan, selector/role declarations, and actual execution command records |
| **Attempt** | `supporting-records/<case>/feedback.json`, `scientific-review/cases/<case>/{pdbj,bmrb}-conversion.jsonl`, and per-attempt `outputs/<service>/<conversion>/manifest.json` | What one specific deployed service reported and which raw artifacts were retained |
| **Assessment** | `supporting-records/review-catalog.json` | Separately authored review narrative, evidence-class/limitation, review status and independent scientific verdict |

The source record must agree with the packet upload plan on ordered input identities, roles, selectors and SHA-256 hashes. The attempt record references a packet and an environment and reports observed execution and retrieval outcomes. Multiple recorded submissions (including a retry) can belong to one case/service log; every one must match the declared packet, and the selected service outcome remains separately identified. The assessment references the evidence but **cannot be derived from a successful service status**. `not_reviewed` with `not_evaluated` is the initial scientific state for all 26 archived cases.

## Derived views and authoritative bytes

- `supporting-records/review-catalog.json` specifies the 26 case presentation facts and row order used for `scientific-review/review-index.csv` and each `cases/<case>/README.md`. Status, IDs, roles and selectors are rendered from packet and attempt records.
- `supporting-records/review-coverage.json` specifies curated reader/selector obligations, including explicitly unrepresented formats. `scientific-review/coverage-matrix.csv` is generated; coverage is **not** inferred from a converter's OK response.
- `scientific-review/hosted-results.csv` is computed from the two service entries in each `feedback.json`, with matching conversion IDs and normalized execution-state columns.
- `supporting-records/review-inventory.json` pins **695** non-generated files under `scientific-review/` by size and Git blob SHA-1. It includes original submission inputs, redacted service JSONL, hosted diagnostics, output ZIPs and extracted files, the top-level informative README, `SOURCES.md`, and selector reference data. All original bytes remain unchanged.
- Per-input and per-attempt manifests additionally contain SHA-256 content hashes. Git blob SHA-1 is a repository-object identifier, not a substitute for these independent checks.
- The 26 case READMEs and three summary CSVs are the only generated files. The scientific-review root README and SOURCES remain curated explanatory records, pinned by the inventory.

macOS Finder may create untracked `.DS_Store` files anywhere inside the dossier. They are ignored during verification and excluded from exported copies. Other unregistered files and all unexpected symlinks remain errors; `.gitignore` does not relax the evidence checks.

The current exporter uses the checked-in `scientific-review/` as the **immutable blob source** for its retained hosted outputs and logs. A future content-addressed store could relocate those blobs without changing these record types. This export stage does not reconstruct historical HTTP bodies, absent results, or lost session tokens. No new hosted submission is made.

## Commands

```sh
just review-check
just review-build analysis/scientific-review-export
```

`review-check` is read-only: validate the exact file inventory, all SHA-1 identities, per-input SHA-256 identities, downloaded artifact SHA-256, path containment, cross-references between provenance, submission, conversion JSONL and feedback, and **byte-for-byte** agreement of generated views.

`review-build` first verifies the source dossier, copies only registered immutable files and generates all case READMEs and three CSVs in a temporary directory. The assembled dossier is verified again and published only after successful verification; it refuses to overwrite an existing destination. No network/API operations occur.

The review export does not certify scientific correctness, external source authenticity, or the accuracy of the original hosted claims. These remain separate review and qualification obligations.

## Updating a record

- Update acquisition and transformation facts in `provenance.json`, and keep original bytes immutable.
- Change submission options only as a **new packet or attempt**, never by retroactively editing a prior executed command.
- Record new hosted results as distinct attempts; preserve original conversion logs, output manifests and hashes.
- Change scientific judgments only in the reviewed assessment, retaining evidence limitations and `not_evaluated` where unsupported.
- If immutable evidence legitimately changes, refresh its recorded Git blob identity only after independently checking the source and artifact hashes. Do not edit the generated README or CSV files directly; rebuild them from the records.

Historical November 5 evidence is available on `archive/review-evidence-before-cleanup-20261123`. It is not silently merged into the newer November 19 reviewer corpus.
