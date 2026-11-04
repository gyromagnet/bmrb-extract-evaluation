# Local BMRB conversion image; override from the shell as needed.
export BMRB_EXTRACT_BMRB_UTILS_NMR_IMAGE := env("BMRB_EXTRACT_BMRB_UTILS_NMR_IMAGE", "bmrb-extract/utils-nmr:local-fork")

set shell := ["bash", "-euo", "pipefail", "-c"]

help:
    @just --list

sync:
    uv sync --locked

fix:
    uv run ruff format src tests
    uv run ruff check --fix src tests
    just typecheck
    just test

check:
    uv run ruff format --check src tests
    uv run ruff check --no-fix src tests
    just typecheck
    just test
    just architecture
    just scope-check

typecheck:
    uv run ty check src tests

test *args:
    uv run --group dev --with 'pytest>=9' python -m pytest {{args}}

architecture:
    uv run python -m bmrb_extract_evaluation.architecture

# Honor the declared backend range instead of uv's version-specific fast path.
build:
    uv build --force-pep517

packets *args:
    uv run bmrb-packets {{args}}

collect-packets *args:
    uv run bmrb-collect-packets {{args}}

evidence *args:
    uv run bmrb-evaluate {{args}}

# Exercise wheels with an isolated environment outside either source checkout.
# corpus_root is the evaluation repository root containing test_files/, not test_files/ itself.
installed-check backend_wheel evaluation_wheel corpus_root out:
    #!/usr/bin/env bash
    set -euo pipefail
    verification_root="$(mktemp -d)"
    trap 'rm -rf "$verification_root"' EXIT
    cd "$verification_root"
    uv run --isolated --no-project --with "{{backend_wheel}}" --with "{{evaluation_wheel}}" python -I -m bmrb_extract_evaluation.architecture
    uv run --isolated --no-project --with "{{backend_wheel}}" --with "{{evaluation_wheel}}" python -I -m bmrb_extract_evaluation.build_nmr_submission_suite build --evaluation-root "{{corpus_root}}" --out "{{out}}"
    uv run --isolated --no-project --with "{{backend_wheel}}" --with "{{evaluation_wheel}}" python -I -m bmrb_extract_evaluation.build_nmr_submission_suite check --out "{{out}}" --only restraint-cyana
    uv run --isolated --no-project --with "{{backend_wheel}}" --with "{{evaluation_wheel}}" python -I -m bmrb_extract_evaluation.official_set --out "{{out}}" --output "{{out}}/audit.json" > "{{out}}/audit.stdout.json"
    uv run --isolated --no-project --with "{{backend_wheel}}" --with "{{evaluation_wheel}}" python -I -m bmrb_extract_evaluation.matched_cns --source "{{corpus_root}}/test_files/matched/2l9r" --out "{{out}}/matched-cns"

# One explicitly selected local profile; no hosted submissions.
local-pilot out packet="bmrbdep-nmrstar-shifts" suite="official":
    DOCKER_DEFAULT_PLATFORM=linux/amd64 uv run bmrb-packets run --suite "{{suite}}" --out "{{out}}" --only "{{packet}}" --instances bmrb_local --stop-on-error

preservation summary source output instances="pdbj_local bmrb_local":
    uv run python -m bmrb_extract_evaluation.corpus_shift_preservation --summary "{{summary}}" --source "{{source}}" --output "{{output}}" --instances {{instances}}

# Build the canonical test set, keeping unimplemented obligations in its catalog.
corpus-build out="analysis/official-packets":
    uv run bmrb-packets build --suite official --out "{{out}}"

# Optional historical Cartesian matrix and saturation cases.
corpus-stress-build out="analysis/stress-packets":
    uv run bmrb-packets build --suite stress --out "{{out}}"

# Read-only readiness report; missing scientific evidence never counts as pass.
corpus-audit *args:
    uv run bmrb-corpus-audit {{args}}

# Validate the official contract without generated packets or network access.
scope-check:
    uv run bmrb-corpus-audit --validate-contract

# Read-only independently scoped source/output preservation checks.
packet-semantics *args:
    uv run python -m bmrb_extract_evaluation.packet_semantics {{args}}

negative-xeasy *args:
    DOCKER_DEFAULT_PLATFORM=linux/amd64 uv run python -m bmrb_extract_evaluation.negative_regressions {{args}}

# Local-only, additive file-conversion matrix. Planning does not execute Docker.
stage-matrix *args:
    uv run python -m bmrb_extract_evaluation.staged_matrix {{args}}

# Offline source-file, cross-file, and generated-output qualification.
stage-audit *args:
    uv run python -m bmrb_extract_evaluation.stage_qualification {{args}}

stage-test:
    uv run --group dev --with 'pytest>=9' python -m pytest -q tests/test_stage_qualification.py tests/test_staged_matrix.py

# Source-format subsets and cross-file geometry; unknown properties prevent qualification.
packet-source-audit *args:
    uv run python -m bmrb_extract_evaluation.packet_source_audit {{args}}

packet-inspect *args:
    uv run python -c 'from bmrb_extract_evaluation.packet_semantics import inspect_main; inspect_main()' {{args}}

# Preserve original source bytes and prove the bounded shift-view/correspondence profile.
[positional-arguments]
matched-bundle *args:
    uv run python -m bmrb_extract_evaluation.matched_bundle "$@"

# Independent BIOSYM geometry observations; unchecked semantics prevent certification.
[positional-arguments]
biosym-geometry *args:
    uv run python -m bmrb_extract_evaluation.biosym_geometry "$@"

# Explicit-assignment shift controls with independent, hash-bound qualification.
[positional-arguments]
shift-core *args:
    uv run python -m bmrb_extract_evaluation.shift_core "$@"

# Matched 2L9R direct-atom CNS subset; retains raw violations and parent sources.
matched-cns *args:
    uv run python -m bmrb_extract_evaluation.matched_cns {{args}}

# Compare a browser HAR with an opt-in redacted hosted CLI trace.
protocol-compare har trace output="analysis/protocol-comparison.json":
    uv run python -m bmrb_extract_evaluation.protocol_parity --har "{{har}}" --trace "{{trace}}" --output "{{output}}"

protocol-test:
    uv run --group dev --with 'pytest>=9' python -m pytest -q tests/test_protocol_parity.py

# Read-only qualification of an existing semantic browser/CLI comparison.
# Metadata tier may pass with explicitly unverified upload bytes; bytes tier may not.
protocol-gate comparison tier="metadata":
    uv run python -m bmrb_extract_evaluation.protocol_gate "{{comparison}}" --tier "{{tier}}"

# Exercise protocol normalization, effective-state matching, and qualification gates.
protocol-qualification-test:
    uv run --group dev --with 'pytest>=9' python -m pytest -q tests/test_protocol_parity.py tests/test_protocol_gate.py

# Compare with independently observed browser multipart digests from run.py.
# No HTTP calls; an absent/incomplete capture must not certify byte parity.
protocol-compare-with-bytes har trace browser_evidence output="analysis/protocol-comparison-bytes.json":
    uv run python -m bmrb_extract_evaluation.protocol_parity --har "{{har}}" --trace "{{trace}}" --browser-upload-evidence "{{browser_evidence}}" --output "{{output}}"

browser-upload-test:
    uv run --group dev --with 'pytest>=9' python -m pytest -q tests/test_browser_upload_evidence.py

# Offline qualification of retained browser evidence; no hosted calls.
# Submitted journeys require explicit progress and final UI text expectations.
browser-smoke-check folder expectation="upload" *args:
    uv run python -m bmrb_extract_evaluation.browser_smoke "{{folder}}" --expect "{{expectation}}" {{args}}

browser-smoke-test:
    uv run python -m py_compile run.py test_run.py
    uv run --group dev --with 'pytest>=9' python -m pytest -q tests/test_browser_smoke.py tests/test_browser_packet_selection.py
    uv run python -m unittest -v test_run.py
