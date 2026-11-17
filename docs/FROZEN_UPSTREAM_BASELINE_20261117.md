# Frozen upstream conversion baseline — 2026-11-17

This is a *local* observation of the upstream-distributed converter images.
It does **not** establish that either hosted deployment runs these images.

- Application source: `yokochi47/bmrb-extract` at `74cc6969ac966c11dcf664f666d40c6f681f0af5` (frontend 0.9.0).
- NMR utilities repository head: `yokochi47/py-wwpdb_utils_nmr` at `043b18983f3272d5e360b09a42b5d89e62578747`.
- MAXIT image repository head: `yokochi47/maxit-ccd` at `4b8b4bda5aaaa697acc84ef141b8910cb49138ec`.
- MAXIT image ID: `sha256:b980ee3cbe2fbac5b5aa73b484a754e8312bfbcf96282e017980779b3785c790`.
- NMR utilities image ID: `sha256:062b2e4eb5c0e1eca84416174a75760d8dab5692f894203f0fb367420f3c8e8b`.
- MAXIT `11.400`, NMR utilities `5.4.7`, PDBx dictionary `5.418`, DDL `2.3.3`.
- CCD release `2026-11-07`, BMRB shift statistics `2026-11-11`, protonation variants `2025-09-25`.

The image IDs came from `docker image inspect` after pulling the GHCR `main` tags on
2026-11-17. Source commits are repository heads observed separately; neither
image's build provenance has been independently tied to the stated source commit.
Do not describe the image pair as the exact PDBj or BMRB deployment without
additional evidence.

## Local-only experiment procedure

With the images already tagged under the stable `upstream-20261117` aliases,
choose an exact path from the inventoried legacy corpus:

```sh
uv run python -m bmrb_extract_evaluation.corpus_conversion --list --path chemical_shifts
DOCKER_DEFAULT_PLATFORM=linux/amd64 uv run python -m bmrb_extract_evaluation.corpus_profiles run upstream-frozen real/chemical_shifts/nmr_star/6R28_cs.str
```

To compare with a historical profile, first ensure the same fixture has been
run under that profile. The legacy `pdbj` profile requires the dated
`pdbj-2026-10-14` NMR image, which may be absent. Do not retag a newer image
as though it were that version. A separate `pdbj-20261021` profile uses the
locally inventoried MAXIT (2026-10-17) and NMR-utilities (2026-10-21) aliases,
with the recorded image IDs checked before execution. Compare by specifying both names:

```sh
DOCKER_DEFAULT_PLATFORM=linux/amd64 uv run python -m bmrb_extract_evaluation.corpus_profiles run \
  pdbj-20261021 real/chemical_shifts/nmr_star/6R28_cs.str
uv run python -m bmrb_extract_evaluation.corpus_profiles compare \
  real/chemical_shifts/nmr_star/6R28_cs.str \
  --baseline pdbj-20261021 --candidate upstream-frozen
```

The new profile is independent of the local backend's `.envrc` default image.
The runner verifies both image IDs before conversion and forwards image references
explicitly to `corpus_conversion` and its backend. Profiles must never silently
fall back to mutable `:main` tags.

Existing run and comparison directories are never overwritten. Use
`--output analysis/corpus-profiles/<new-campaign>` to start another run. For
OneDep comparisons, the generated support model may differ across MAXIT
versions; inspect `input_bundle_equal` before interpreting differential outcomes.

Scientific qualification remains separate from successful execution, native
validation status, report-schema validity and byte-level preservation. Original
fixture bytes and historical reports remain immutable. The frozen baseline
requires the same external runtime and corpus prerequisites as the prior local
profile runners.

## Application integration pending

The application checkout alone does not establish a working full-stack service.
The November 12 source requires a database enum migration (`postgres/alter_upload_file_type.sh`)
and updates frontend report schema, including additions/removals of file types.
A dedicated Linux application environment and verified schema migration are
separate from the standalone conversion profile.
