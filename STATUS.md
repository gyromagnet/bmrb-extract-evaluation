# Current status

## Active work

This repository evaluates scientific data preservation, conversion
diagnostics, and reproducibility across the local and hosted BMRB Extract
implementations. The current hosted dossier is
[scientific-review/](scientific-review/README.md): 26 cases with submitted
inputs, capture records and outputs, and per-case
[supporting records](supporting-records/README.md). The
[issues catalog](issues/README.md) classifies recorded defects, uncertainty,
historical fixes, and offline reproductions.

The historical 2026-11-19 source-acquisition and 2026-11-05 manual-review
packet trees have been removed from the active checkout. Original files remain
at archive commit `46ba5d14245dd686fc7b67e2f81b53d4763b7e96`; see
[archive documentation](docs/ARCHIVED_PACKET_EVIDENCE.md). References to their
paths in provenance JSON are historical, not current working-tree locations.

## Hosted observations

- PDBj reported completion for all 26 cases; bundles were captured for 25;
  the 5LG9 ARIA capture is partial.
- BMRB production reported failure for all 26, with captured
  chemical-component dictionary access errors.
- Reported completion does not establish scientific fidelity. Historical
  trial results do not constitute fresh local scientific qualification.

## Qualification and limitations

The [earlier 66-packet qualification campaign](docs/CORPUS_QUALIFICATION_V9.md)
retains its historical limitations. Independent source-to-output contracts,
matched depositor bundles, reader semantics, and pinned runtime identities
are still incomplete. Consult [PLAN.md](PLAN.md) and [TODO.md](TODO.md).

The cleanup altered historical corpus availability, not canonical 26-case
submitted bytes. The full local `just check` and `just build` gates have
not been executed in this GitHub-only session. No hosted submissions were made.
