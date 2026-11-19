# Corpus evidence CLI: explicit BMRB Extract submissions

`bmrb_extract_evaluation.corpus_evidence` is a CLI for the **submission side** of BMRB
Extract. A single command validates an explicitly typed set of files, submits
the exact same logical input bundle to selected hosted and/or local converters,
streams progress, and retains diagnostics and comparison evidence.

## Quick start

Inspect a submission **without** Docker or network access:

```sh
uv run python -m bmrb_extract_evaluation.corpus_evidence \
  --file nef=../bmrb-extract-evaluation/test_files/scraped/unified/nef/CCPN_Commented_Example_0_2.nef \
  --target bmrbdep --dry-run
```

Run both local pinned Docker profiles, with no hosted conversion:

```sh
uv run python -m bmrb_extract_evaluation.corpus_evidence \
  --file nef=path/to/input.nef --target bmrbdep
```

Submit to **only PDBj's hosted service** after explicitly authorizing network
conversion:

```sh
BMRB_EXTRACT_ALLOW_REMOTE=1 uv run python -m bmrb_extract_evaluation.corpus_evidence \
  --file nef=path/to/input.nef --target bmrbdep \
  --remote --instances pdbj_hosted
```

Submit separately typed chemical shifts, coordinate model and peak list to a
OneDep workflow on both hosted services:

```sh
BMRB_EXTRACT_ALLOW_REMOTE=1 uv run python -m bmrb_extract_evaluation.corpus_evidence \
  --file chemical_shifts=path/to/shifts.str \
  --file coordinates=path/to/model.cif \
  --file peaks:nm-pea-pip=path/to/peaks.tab \
  --target onedep --remote --skip-local
```

No file is silently inserted. If a peak file is submitted without chemical
shifts, the CLI rejects the request **before** contacting a server. OneDep
also requires an explicit coordinate model. `bmrbdep` does not consume peak or
restraint files in the local backend, so these are rejected for `bmrbdep`
rather than being silently omitted.

## Arguments and compatibility

- `--file PURPOSE[:UPLOAD_CODE]=PATH` may be repeated. The order is preserved.
  Supported purposes: `chemical_shifts`, `coordinates`, `peaks`,
  `restraints`, `topology`, `nmr_star` and `nef`.
- `--target bmrbdep|onedep|repl_cs` selects the conversion workflow.
- `--instances pdbj_hosted bmrb_hosted pdbj_local bmrb_local` selects
  specific instances. Without it, both local profiles are selected and both
  hosted services are included only if `--remote` was provided.
- `--remote` requires `BMRB_EXTRACT_ALLOW_REMOTE=1`; it creates fresh
  consented sessions and submits new conversions.
- `--skip-local` disables the local profiles. `--progress-json` writes
  machine-readable progress lines on **stderr**.
- `--dry-run` prints the exact input manifest to **stdout**; no conversion,
  Docker inspection or hosted request occurs.
- `--out` controls the evidence directory. `--timeout` is the hosted
  polling timeout per instance.

For PDB coordinates specify `coordinates:co-pdb`. For topology specify a
source-specific upload code, e.g. `topology:nm-aux-gro`. There is no
universal topology type. Chemical-shift NMR-STAR uses `nm-shi`, and unified
NEF uses `nef`/`nm-uni-nef`.

For a bounded, **local-only functional qualification** with checks for
stage transitions, retained output files, hashes and joined ledgers, follow
[CLI smoke validation](https://github.com/gyromagnet/bmrb-extract-evaluation/blob/3840fd7bac8489d31f57210ee8022080c179ca2f/docs/CLI_SMOKE_VALIDATION.md). The document also describes
how to authorize a single hosted run separately.

The legacy **positional fixture path** mode remains available for historical
corpus comparison, but its automatic support-file behavior is unchanged. Use
`--file` for controlled submissions.

## Live stages and retained evidence

A typical hosted attempt reports:

```text
[submission] intake: completed — bmrbdep; 1 files; SHA-256=...
[pdbj_hosted] session.create: completed — Consented session created
[pdbj_hosted] session.check: completed
[pdbj_hosted] session.configure: completed
[pdbj_hosted] upload.1: started — input.nef (nm-uni-nef)
[pdbj_hosted] upload.1: completed — input.nef
[pdbj_hosted] submission.process: completed
[pdbj_hosted] task.convert_nmr_data: warning — server=completed, validation=error
[pdbj_hosted] validation: failed — error; errors=2, warnings=1
[pdbj_hosted] results.download: warning — HTTPStatusError
```

Errors at any upload stage are reported with an HTTP status where available.
A converted file may exist even if scientific validation reports Error; these
are **separate outcomes**. Server task transitions are printed on change;
polling emits periodic heartbeat events.

Local runs report image availability, input preparation, model normalization,
conversion, validation and retained outputs. When available, the NmrDpUtility
stdout log is tailed in real time to show individual internal task starts and
the first encountered `++ Error` diagnostics. A task start **does not**
establish successful completion of that task.

Progress is printed to **stderr** and appended incrementally to
`analysis/corpus-evidence/attempts/<UUID>/status.jsonl`. The CLI writes one
final JSON summary on **stdout**. Normal exit code is 0; execution failure
or scientific validation Error returns code 1; invalid arguments return code 2.

The command also appends the usual `cases.jsonl`, `runs.jsonl` and
`comparisons.jsonl` evidence records. Each explicit submission records its
ordered input bundle, declared purposes and upload codes, input sizes and
SHA-256 digests, individual environment observations and per-stage events.
Private hosted session tokens are kept in a separate restricted-permission
file, never in the progress stream.

Status equivalence is **not** scientific field-level equivalence; no claim of
scientific content preservation is made solely from successful conversion.
