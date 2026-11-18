# BMRB Extract hosted scientific-review preparation

Place the directories in this ZIP into the existing
`bmrb-extract-evaluation` checkout. This addition is limited to the evaluation
harness and does not change third-party software or existing evidence.

Run:

```sh
uv run python -m bmrb_extract_evaluation.scientific_review prepare \
  --plan review/hosted_scientific_review_20261117.json \
  --out analysis/manual-review-20261117/queue

uv run pytest tests/test_scientific_review.py -q
just check
```

The CLI also supports `inventory --archive ... --out ...` to fingerprint a
pre-existing review ZIP securely without extracting it. See
`docs/HOSTED_SCIENTIFIC_REVIEW_CAMPAIGN_20261117.md` for bindings and case scope.
Scientific verdicts always begin at `not_reviewed`.
