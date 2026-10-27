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

typecheck:
    uv run ty check src tests

test *args:
    uv run pytest {{args}}

architecture:
    uv run python -m bmrb_extract_evaluation.architecture

build:
    uv build

packets *args:
    uv run bmrb-packets {{args}}

collect-packets *args:
    uv run bmrb-collect-packets {{args}}

evidence *args:
    uv run bmrb-evaluate {{args}}
