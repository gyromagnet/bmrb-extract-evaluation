# Staged qualification: file conversion → cross-file correlation → synthesis

## Scope and workaround

The PDBj `GET /api/nmr_validation` HTTP 500 (PDBJ-0003) is **not**
a dependency for scientific source-to-output testing. It is a failure
in the hosted validation-table presentation layer. Do not bypass it
by calling `/api/download` on a failed session: upstream disallows
failed-session ZIPs (409), and an approved successful download
changes server state and locks the session.

Perform the primary science work **locally** using the extracted
`bmrb_extract_backend`, immutable packet inputs and the independent
evidence/semantic checkers. Browser `/api/progress`,
`/api/nmr_preview`, `/api/output_statistics`, and task logs remain
supplementary observations, not independent correctness oracles.
Avoid hosted submissions during the BMRB development maintenance
notice. No GitHub Actions are part of the procedure.

## Three distinct scientific questions

| Stage | Test | Evidence and stopping condition |
| --- | --- | --- |
| **1. Per-file ingestion and conversion** | Format recognition, syntax, records and units for each input independently, with the minimum required support files for each deposition pathway | Source byte hash, declared reader code, source review, native stage log, generated artifact identity; unknown producer grammar stays unverified |
| **2. Cross-file correlation** | Match residue/atom identities across model and shifts; compare supported distance-restraint atom selections to model; establish whether peak assignments map to shifts when sufficiently explicit | Explicit entity/sequence/atom labels; no silent auth/label renumbering; every unresolved or ambiguous mapping retained as unverified |
| **3. Synthesis and preservation** | Convert the combined packet to structured NMR-STAR/NEF and coordinate outputs; compare input records with generated outputs and quantify changes when one source file is added | Independent source/output comparisons, exact output hashes, missing/extra/duplicate records, ambiguity and restraint/peak representation checks, native warnings retained; no claim if output is absent |

The existing `packet_source_audit` supplies the per-file contracts
and selected coordinate/restraint geometry checks. The existing
`packet_semantics` verifies supported shift/peak/restraint
source-to-output subsets, coordinate atom inventories, and
hash-bound artifact provenance. The new `stage_qualification`
organizes them by stage and independently matches explicitly
identifiable shift atoms against coordinate atom labels.

This additional correspondence test uses only
`(entity_id, seq_id, comp_id, atom_id)` for shifts and the
corresponding `_atom_site.label_*` coordinate identities.
It refuses implicit assembly-to-chain and author-to-label mappings.
When a protein model does not contain hydrogens, unmatched shifts
are *unverified*, not automatically scientifically wrong.
Only a declared synthetic atom-inventory reference treats such
missing atoms as an error.

No new code has proved peak assignment relations, full
alternative-atom semantics, isotope accuracy, complete dictionary
compliance or physical structure validity.

## Generate a bounded experiment matrix

```bash
cd ~/code/bmrb-extract/bmrb-smoke-verify
PACKETS="$HOME/code/bmrb-extract/bmrb-extract-evaluation/analysis/qualification-20261030-v9-full"

just stage-matrix \
  --packet "$PACKETS/peak-xeasy" \
  --out analysis/staged-peak-xeasy

jq '.experiments[] |
  {id, phase, focus, parent, target,
   files: [.files[].name]}' analysis/staged-peak-xeasy/matrix.json
```

Planning makes **no hosted requests and runs no Docker**. It checks
original input hashes, creates `matrix.json`, and materializes
copy-on-plan, checksum-verified case packets in
`analysis/staged-peak-xeasy/packets/eNN/`. Each packet is tied
to the parent manifest SHA-256 and includes *only* the files
selected for that experiment. The emitted input paths are local,
private evidence; they are not suitable for publication unchanged.

The matrix is linear rather than an exhaustive Cartesian product:

1. Individual compatible inputs: coordinates alone in OneDep;
   shifts or unified NMR-STAR/NEF alone in BMRBdep.
2. Correlation baselines: coordinates + shifts, or coordinates
   + one unified NMR input, in OneDep.
3. Single additions: baseline + one restraint file;
   baseline + one spectral peak list; baseline + one topology file.
4. Synthesis: baseline + all declared restraint/peak/topology
   inputs, when multiple additions exist and the declared
   upload combination is valid.

A peak list cannot be submitted without chemical shifts, and
OneDep normally needs a coordinate model. Thus **not every
physical file can be submitted in isolation**. A minimal-support
case isolates its *incremental contribution*; it is not a
single-file API capability claim. The expected reader and target
are never silently inferred from a filename. Cases with
unsupported file/target combinations are not executed.

## Execute a selected experiment locally

```bash
just stage-matrix \
  --packet "$PACKETS/peak-xeasy" \
  --out analysis/staged-peak-xeasy \
  --execute --allow-local-execution --only e03 \
  --instance pdbj_local
```

This is an **explicit local Docker conversion**, not a
hosted submission. It runs exactly the selected case and
retains `runs.jsonl`, `status.jsonl`, native logs, and local
output artifacts under `analysis/staged-peak-xeasy/e03/`.
Use `--instance bmrb_local` for the alternative extracted
local converter profile, with an independent output directory.
Review which eNN corresponds to which addition using the
actual generated matrix; never assume the numbering.

Do not label a case scientifically successful merely because
the converter returned `completed` or an NMR report status
of `OK`. The original negative-XML case is a useful parser
failure control, **not** a positive scientific packet.

## Audit each stage independently

Source checks and source-to-source correlation, before conversion:

```bash
just stage-audit \
  --packet analysis/staged-peak-xeasy/packets/e03 \
  --report analysis/staged-peak-xeasy/e03-source-review.json
```

The checker exits **2** for unverified/missing generated
output, **1** for a demonstrated failure and **0** only when
its defined stage checks support an outcome; it never sets
`scientifically_qualified=true`.

After local execution, identify the actual generated output
files using the *retained* artifact index. Do not pass the source
`.str` as the converted output:

```bash
jq -r '.observations.pdbj_local.artifacts.files[]?.path' \
  analysis/staged-peak-xeasy/e03/runs.jsonl
```

Then use the actual generated NMR-STAR/NEF and, if present,
converted mmCIF paths (substitute the genuine artifact paths
shown by the local ledger):

```bash
just stage-audit \
  --packet analysis/staged-peak-xeasy/packets/e03 \
  --converted /absolute/path/to/generated_nmr.str \
  --coordinates /absolute/path/to/generated_model.cif \
  --evidence analysis/staged-peak-xeasy/e03 \
  --report analysis/staged-peak-xeasy/e03-scientific-review.json
```

Only specify `--coordinates` if a *generated* coordinate
artifact exists; input coordinates cannot substitute for
generated coordinate output. The existing preservation checker
will leave missing output categories unverified. Check its
`unverified_data_categories`, `unchecked_properties` and
`evidence` fields before drawing any conclusion.

For additive experiments, compare each result with its
matrix `parent` using atom/residue/shift/peak/restraint
multisets, not only aggregate record totals. A first implemented
delta oracle compares all source-declared `Atom_chem_shift`
fields and duplicate multiplicities between **two actual
generated NMR-STAR outputs**, retaining precision changes and
renumbered/changed records explicitly:

```bash
just stage-audit \
  --packet analysis/staged-peak-xeasy/packets/e05 \
  --baseline /absolute/path/to/e03/generated_nmr.str \
  --converted /absolute/path/to/e05/generated_nmr.str \
  --evidence analysis/staged-peak-xeasy/e05
```

This produces `additive_shift_preservation` with both
SHA-256 digests and the independent comparison status
(`preserved`, `normalized`, `needs_review`,
`unaccounted`, or `inconclusive`). A changed row identifier
may require an explicit mapping rather than proving scientific
corruption; do not suppress those differences. The two
output paths are not provenance-qualified by the delta alone:
verify each against its **own** retained attempt artifact ledger.

In particular:

- Adding restraints must not silently delete, alter or duplicate
  unrelated chemical-shift records.
- Adding peaks must preserve source ppm/volume and not invent or
  lose peak identities in the supported XEASY 3D subset.
- Full synthesis must preserve each supported input's records
  and retain explicit diagnostics for unsupported or unmatched
  alternatives.
- Re-run each input with a localized corruption control
  (wrong residue, changed shift, removed peak, changed
  distance bound) and require the corresponding independent
  oracle to detect it. A negative must not be counted as a
  positive because another validation category already fails.

`stage_qualification` assesses only the explicitly implemented
subsets. It does not fabricate cross-file peak assignments or
declare full chemistry valid.

## Required next tranche

1. Qualify the local stage checker and matrix:
   `just stage-test`, `just check` (no hosted runs).
2. Select one clean shift-only input, one independently
   reviewed XEASY peak case and one CNS/CYANA restraint case.
   Confirm input-source validity before execution.
3. Run their minimal local controls and additive cases;
   retain every artifact, scientific discrepancy, and
   original native diagnostic.
4. Extend join oracles only where source dictionaries supply
   sufficient explicit identifiers. In particular, establish
   chain/assembly IDs and peak-to-shift assignment semantics
   before treating unmatched observations as errors.
5. Use hosted PDBj selectively only after local source
   and output evidence is retained, with exact packet
   hashes, version identity and a separate hosted-science
   comparison. The `/api/nmr_validation` defect remains
   tracked as PDBJ-0003 but is not a blocker to local work.

This is a **progressive qualification procedure**, not proof
that any historical or new full deposition has passed.

## First local qualification and environmental blocker (November 4, 2026)

The initial local verification worktree produced the expected six
`peak-xeasy` experiments:

| Case | Exact input roles | Intended stage |
| --- | --- | --- |
| `e01` | model | model-only |
| `e02` | shifts | shift-only |
| `e03` | model + shifts | correlation baseline |
| `e04` | model + shifts + CNS restraints | restraint addition |
| `e05` | model + shifts + XEASY peaks | peak addition |
| `e06` | model + shifts + CNS restraints + XEASY peaks | combined synthesis |

The local `just stage-test` produced **18 passed**.
`just check` did not pass: Ruff initially reported
`build_matrix` cyclomatic complexity 15 (maximum 10)
and 16 locals (maximum 15), with formatting changed by
Ruff's automatic fixes. The planner was subsequently
refactored into an `_ExperimentPlan` with separate
`populate`, `add_shift_extensions`, and `add`
methods to address both structural diagnostics **without
waiving lint policy**. The refactor still awaits local
Ruff, type-check and test confirmation.

The first explicit `e03 --instance pdbj_local` invocation
created a retained attempt with `collection_status=error`,
`execution_status=unknown`, `validation_status=unknown`,
and `reason=RuntimeError: Docker daemon is not reachable`.
It failed during `environment.images` **before any
conversion was executed**. This is an environmental
blocker, **not** an NMR parser, scientific-join or
synthesis failure. No generated output was produced,
so there is nothing to compare semantically from this
attempt. Do not count it as a scientific negative.

Check the host's Docker CLI, selected context and daemon
without modifying files:

```bash
command -v docker
docker context show
docker context ls
docker version
docker info
printenv DOCKER_HOST DOCKER_CONTEXT || true
```

Use the configured Docker Desktop, Colima or OrbStack
runtime as appropriate. Do not switch contexts or start
an alternative engine merely to make this test pass:
the configured local image tags must also be present.
Once the daemon is reachable and the expected images
are inspectable, use a fresh output directory for the
next `e03` attempt, so the earlier environment failure
and new conversion evidence cannot be conflated.

For source-only testing, use
`just stage-audit --packet analysis/staged-peak-xeasy/packets/e03`
while Docker is unavailable. This **cannot** qualify
generated output synthesis; a missing output is an
expected `unverified` stage.

## Source-only e03 qualification and refined applicability (November 4, 2026)

The first `e03` source audit completed without a converter or
Docker. Verified parent input hashes and independently read:
- 340 distinct, labeled coordinate atom identities;
- 191 separate NMR-STAR chemical-shift observations;
- 191 unambiguously matched coordinate/shift identities;
- zero ambiguous, unmatched or incomplete coordinate/shift records.

This is a **bounded_pass for coordinate–shift atom identity only**.
The source-level packet remains `unverified` because complete
scientific/dictionary semantics are not implemented, and
synthesis is `not_run` without actual generated files. Exit
code **2** denotes that state and should not be reported as
a failed scientific comparison.

The auditor now records `peak_to_shift` as
`not_applicable` when no peak file is present, and
`restraint_to_coordinate` as `not_applicable` when the
packet contains no restraint file or no coordinate file.
Where both are present, it retains bounded source audit
findings and unresolved scientific semantics. The latest
regression tests also reject a source coordinate CIF
masquerading as a converted coordinate output, in addition
to the earlier NMR-STAR source-as-output guard.

After the planner refactor, the local operator ran
`just fix`: Ruff, `ty`, and all test cases completed
successfully (371 passed, one skipped; 75% aggregate
coverage). The justfile's architecture/scope gates were
not rerun in that command. The newest applicability
patch and tests still await local execution.

Docker troubleshooting output was **not captured** by
the local history tool. Before another conversion, run
an explicit, small Docker probe; verify the configured
daemon is accessible and the required local image is
actually installed:

```bash
docker context show
docker version --format '{{.Server.Version}}'
docker image inspect bmrb-extract/utils-nmr:pdbj-2026-10-14 \
    --format '{{.Id}}'
```

The default image name can be overridden by
`BMRB_EXTRACT_PDBJ_UTILS_NMR_IMAGE`. An alternate
tag may be in use and must be recorded explicitly.
The original failed e03 attempt is retained and is not
replaced by any new experiment.

## OrbStack running; missing pinned PDBj NMR image (November 4, 2026)

The next local `just fix` completed Ruff, `ty`, and the full
test suite successfully (**373 passed, one skipped; 75% overall
coverage**). The full `just check` architecture/scope checks
were not included in this invocation.

The OrbStack Docker engine is now reachable: both client and
server report `29.8.2`, Docker context `orbstack`, and the
server OS/architecture is `linux/arm64`. An explicit
read-only inspect of the configured PDBj NMR image returned:

```text
Error response from daemon: No such image: bmrb-extract/utils-nmr:pdbj-2026-10-14
```

This is an **environment/image provenance blocker**, not a
converter or scientific test failure. The missing tag is a
local profile alias defined in `corpus_profiles.DEFAULTS`;
it is not evidence of a published registry tag and must
not be silently replaced by some mutable `:main` image.
For `e03`, `co-cif` coordinates are passed through
without MAXIT, so the only required runtime image is the
NMR converter. `e01` model-only is a different case and
may require the MAXIT image.

### Inspect installed images without mutation

```bash
docker context show
docker image ls --all --digests \
  --format '{{.Repository}}:{{.Tag}} | {{.ID}} | {{.Digest}} | {{.Size}}' \
  | grep -Ei '(wwpdb|utils.nmr|utils-nmr|maxit|ccd|bmrb)' || true

uv run python - <<'PY'
from bmrb_extract.runtime import check_docker_runtime
from bmrb_extract_evaluation.corpus_profiles import resolve_images

for profile in ('pdbj', 'bmrb'):
    maxit, nmr = resolve_images(profile)
    state = check_docker_runtime([maxit, nmr])
    print(profile, {'daemon_reachable': state.daemon_reachable,
                    'images': state.images})
PY
```

The second probe respects the environment override variables
`BMRB_EXTRACT_PDBJ_UTILS_NMR_IMAGE`,
`BMRB_EXTRACT_PDBJ_MAXIT_IMAGE` and their BMRB equivalents.
It uses `docker info` and `docker image inspect`, but
neither pulls images nor runs a container. To inspect a
candidate image's immutable identity, platform, and
digests, run:

```bash
docker image inspect 'CANDIDATE_IMAGE:TAG' \
  --format '{{.Id}} {{.Os}}/{{.Architecture}} {{json .RepoDigests}}'
```

A `linux/amd64` candidate running on the
`linux/arm64` OrbStack engine may need explicit emulation
or `DOCKER_DEFAULT_PLATFORM=linux/amd64`. Check the
image's architecture and compatibility before running;
the extracted backend does not add `--platform` itself.

If a documented, inspectable alternative local image is
available, test with a **new evidence directory** and an
explicit image override, for example:

```bash
BMRB_EXTRACT_PDBJ_UTILS_NMR_IMAGE='VERIFIED_IMAGE:TAG' \
  just stage-matrix --packet "$PACKETS/peak-xeasy" \
    --out analysis/staged-peak-xeasy-alternative-image \
    --execute --allow-local-execution --only e03 \
    --instance pdbj_local
```

This changes the local converter under test and **cannot
claim parity with the original dated PDBj profile** unless
its image identity and relevant dependency revisions are
independently established. An image named `local-fork`
is suitable for the local-fork baseline only, not as
evidence that the hosted PDBj deployment runs that code.
