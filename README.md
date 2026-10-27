# BMRB Extract evaluation

Build self-contained submission packets and compare local, PDBj and BMRB
observations while retaining input provenance, output artifacts and diagnostics.
Native validation, source preservation and full scientific validity remain
separate results.

## Setup and commands

Keep the backend checkout next to this one for the development dependency
override in pyproject.toml. Installed wheels use the backend distribution API.

```sh
uv sync --locked
just help
just check
just build
just packets build --evaluation-root . --out analysis/nmr-packets
just packets check --out analysis/nmr-packets --only restraint-cyana
just evidence --file nmr_star=test_files/synthetic/positive/chemical_shifts/nmr_star/assigned_shifts.str --target bmrbdep --dry-run
```

Installed commands are `bmrb-packets`, `bmrb-collect-packets`, and
`bmrb-evaluate`. When running outside this checkout, supply the corpus root
through `--evaluation-root` (packet commands) or
`BMRB_EXTRACT_EVALUATION_ROOT` (corpus commands). Inputs need no network during
packet construction; source collection is a separate explicit operation.

`test_files/` owns corpus bytes and manifests; `examples/packets/` contains
synthetic reference examples. Generated packets and attempt evidence go to an
explicit output directory and are ignored by Git. Keep private tokens out of
shared artifacts. Existing backend analysis directories are preserved; use
absolute paths when inspecting those earlier attempts.

## Contracts and evidence

- DESIGN.md defines ownership and scientific invariants.
- PLAN.md defines experiment strategy; STATUS.md records current qualification.
- SOURCES.md identifies relocated code and asset provenance.
- docs/packets.md describes the packet matrix and its scientific limitations.
- docs/EXPLICIT_CORPUS_EVIDENCE.md describes explicit inputs and retained evidence.
- docs/findings/ retains unresolved discrepancies, including PDBJ-0001.

Local conversion APIs come from `bmrb_extract`. Spinbrycg remains a separate
scientific implementation; neither library depends on this repository. Hosted
submissions require separate explicit operator authorization.

See [repository consolidation](docs/REPOSITORY_CONSOLIDATION.md) for
branch recovery, ownership boundaries and the bounded acceptance evidence.

## Official test set

The canonical requirements are packaged in `data/scope-v1.toml` and
`data/official-cases.json`. The root coverage/scope-v1.toml links to the packaged
scope so installed commands and source checkouts use the same contract.

```sh
just corpus-build
just packets check --out analysis/official-packets
just corpus-audit --out analysis/official-packets
# Optional strict readiness gate; currently fails on missing/blocked obligations.
just corpus-audit --out analysis/official-packets --require-ready
# Explicitly opt into the larger historical stress matrix.
just corpus-stress-build
```

The official builder currently produces 66 candidate packets, including the 17
selected interaction pairs. Missing readers, original-source bundles, scientific
controls and workflow variants remain visible as requirements. Existence and
client-readiness are separate from scientific qualification. Topology-dependent
or capability-blocked candidates cannot be executed as official runs; dry-runs
remain available. An official rebuild requires a fresh directory if the contract
has changed. Existing historical packet directories can be inspected using
`bmrb-packets ... --suite stress`; they are not silently promoted to official.

`corpus-audit` is read-only unless --output is explicitly supplied. Reports bind
client outcomes to packet-manifest hashes and verify input bytes. Native,
scientific and cross-target evidence still need independent qualification; this
command does not infer those results from native success or builder flags.
