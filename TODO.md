# Immediate tasks — conformance qualification

## Hosted-service evaluation and issue reporting

- [ ] Review and reconcile historical findings against `UPSTREAM_ISSUES.md`;
  create individual entries for verified upstream-origin fork findings.
- [ ] Verify the shell/direnv local NMR image does **not** still point
  to `local-fork`; preserve old image identities without retagging.
- [ ] Recheck PDBj and BMRB.io site versions, endpoint capabilities
  and authorization before selecting exact hosted test targets.
- [ ] Prepare original-source/source-output review packets and schedule
  manual scientific inspection; retain verdicts independently of native status.
- [ ] Assemble reproducible, redacted issue reports for verified defects;
  submit to maintainers only when approved. Do not patch upstream.


Only incomplete short-horizon work appears here. Completed outcomes are in [STATUS.md](STATUS.md), [PDBJ-0001](docs/findings/PDBJ-0001-atom-chem-shift-missing.md), and Git history, per [POLICY.md](POLICY.md).

## Consolidation follow-up

- Retire backend compatibility entry points after downstream callers migrate.
- Review archived divergent Spinbrycg histories against the migration ledger
  before accepting old capabilities or deleting remote branches.
- Preserve and classify historical evidence without promoting it to fresh acceptance.

## Investigate PDBj-hosted discrepancy (PDBJ-0001)

- [ ] Using the saved, authorized **existing** PDBj conversion `8000200`, seek a documented **read-only** route to retrieve `C_8000200_nmr-data.str` and `C_8000200_report.json`, including failed-session restrictions. Record endpoint and HTTP status if inaccessible. Never bypass authentication or expose tokens.
- [ ] Review upstream PDBj converter and hosted submission/validation code for steps that reject, suppress, reassign, or omit `_Atom_chem_shift` rows. Match the actual missing-loop diagnostic to concrete workflow/configuration and input conditions before assigning a root cause.
- [ ] Compare the existing local output and driver reports with the existing PDBj-hosted preview/report, keeping native validation, content presence, version/resource discrepancies, and input-bundle equivalence separate.
- [ ] Produce a minimal discrepancy reproduction and independently defensible classification: confirmed defect, expected rejection, or inconclusive. Record input hashes, supported and unavailable artifact hashes, exact options, version/resource identities and uncertainty.

## Expand reusable independent qualification

- [ ] Define and certify source-to-output inventory/mapping contracts for additional NMR-STAR and NEF chemical-shift forms, including unit and missingness semantics, multiple lists/saveframes, record IDs, atom assignment ambiguity, uncertainties and duplicate observations.
- [ ] Extend to restraints, peaks, topology and coordinates with independently justified format semantics and negative/metamorphic fixtures. Test loss, invention, incorrect rejection, and incorrect acceptance.
- [ ] Record per-attempt source/auxiliary/output hashes and local image IDs; do not assume version-string equality establishes host image or workflow equivalence.
- [ ] Only after evaluating existing failed-session evidence and **explicit operator authorization**, perform a single bounded hosted submission to a specifically selected endpoint if needed. Preserve session credentials privately and record all stage outcomes, including artifact-access failures.
- [ ] Prepare reproducible packaging, upstream provenance/licensing and a local test matrix once the scientific core has sufficient independent qualification. No GitHub Actions.


## Apply workflow-based corpus scope

- Extend the official readiness audit with independently qualified, hash-bound
  native diagnostics, original-source correspondence and preservation evidence.
- Pin supported reader inventories and reconcile BIOSYM/CHARMM/ISD and extra
  peak-reader obligations against current packets and target versions.
- Establish verified topology/index mappings before qualifying the AMBER common
  pairs or GROMACS/CHARMM positive reader controls.
- Recover the historical count source, period and counting unit; obtain actual
  restraint/peak co-occurrence evidence before calling selected pairs prevalent.

## Source qualification follow-through

- Extend the matched 2L9R CNS hydrogen-bond profile to the parent NOE/torsion/RDC
  categories; establish full producer potential/averaging semantics and scientific
  warning dispositions before qualifying a complete deposition. Time-box unresolved
  2MTX BIOSYM producer settings rather than making them a universal prerequisite.
- Extend the admitted shift core beyond one A/G chain and list: independently
  justify calibration/condition metadata, further residues, list mappings and
  ambiguity forms before issuing broader certificates.

- Close the 2MTX baseline: establish BIOSYM wildcard membership/averaging,
  chirality/force semantics, residual violation and rare-shift warning
  dispositions, and full source/output preservation (including the 24 grouped
  methyl author-name normalizations). Then replace synthetic
  inventory geometry with qualified matched bundles, preserving old snapshots.
- Qualify complete ARIA reports beyond the retained 2BUG excerpt, resolve the
  5NIQ modified-residue syntax and 6YEG numbering, and acquire a genuine
  PONDEROSA specimen; keep dialect uncertainty separate from parser rejection.
- Certify source-to-output ambiguity, uncertainty, units, list identity and
  coordinate/model preservation beyond the implemented record subsets.
- Isolate negative controls from unrelated auxiliary-input errors and qualify
  their expected diagnostic attribution independently.
