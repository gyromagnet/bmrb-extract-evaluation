# Evaluation status

## Repository consolidation

Evaluation orchestration is packaged; 112 tests and the canonical gate pass.
The original builder and installed wheels agree on 144 packets and 575 input
references. The backend pure-planning branch is reconciled. Spinbrycg provides
an installed bounded syntax/semantic inspector. Each repository has one primary
worktree and a refactor branch alongside main. Old branch tips and worktrees
have private recovery refs, bundles, patches and verified archives. See
[consolidation](docs/REPOSITORY_CONSOLIDATION.md) for dispositions and recovery.

## Fresh local acceptance

One BMRB-profile pilot, attempt `4f0672c8-3729-4018-b1ee-f07090c8caba`, retained six
artifacts with native validation ok. The independent checker matched four source
rows to four output rows across 12 fields, with no precision changes. Entry_ID
and full deposition validity remain unchecked. Hosted targets were not selected.
Evidence is retained under `analysis/installed-packets/evidence/bmrbdep-nmrstar-shifts/`.
This bounded run does not qualify every packet or establish hosted equivalence.

## Scientific investigation

[PDBJ-0001](docs/findings/PDBJ-0001-atom-chem-shift-missing.md) remains unresolved:
hosted PDBj conversion 8000200 reported a missing Atom_chem_shift loop. Historical
local observations preserved four rows; failed hosted output/report access,
input-bundle comparability and exact deployment resources remain uncertain.
Existing failed hosted sessions should be inspected read-only before any new
submission is proposed. The minimal source fixture may be deposition-incomplete.

The packet matrix includes synthetic models and smoke fixtures, not universally
qualified experimental depositions. Amber/GROMACS atom-index mappings, physical
geometry, several reader selectors and real-source correspondence remain open.
Independent preservation coverage beyond the bounded NMR-STAR shift checker is
also incomplete. Original source provenance and historical findings remain in
the corpus manifests and docs/findings; no acceptance claim follows from relocation.

## Defined corpus scope

coverage/scope-v1.toml defines reader and workflow obligations independently of
the current builder: 17 selected native restraint/peak interactions, individual
reader controls, no-peak, unified, BMRB-only and replacement workflows. The other
79 existing pairs are optional stress. This classification is not yet enforced
by the builder/audit. Topology-dependent positives remain required-but-blocked;
provisional historical counts do not establish actual pair frequencies.
