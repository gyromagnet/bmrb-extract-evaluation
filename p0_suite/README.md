# P0 candidate staging and Playwright evidence capture

## Scope and scientific limitations

This package **does not establish scientific completeness** for A03, A04 or A07.
A03's synthetic coordinate/restraint pair cannot be assigned a real BMRB accession without correspondence evidence. A04 and A07 can be supplied with synthetic companion files for **format/interface testing only**, but molecular compatibility is unverified. They remain blocked in the manifest. A conversion's success is not scientific correctness.

The scripts are syntax-checked, but have not been run against the user's local checkout or a hosted server.

## Stage candidate companion files

From the evaluation repository root:

```sh
uv run python stage_candidates.py --repo "$PWD"             # preview
uv run python stage_candidates.py --repo "$PWD" --apply     # stage A04/A07 provisional fixtures
uv run --with gemmi python p0_suite/make_suite.py --repo "$PWD" --out analysis/p0-packets-v7
```

The suite builder may return nonzero while blockers remain. Inspect `analysis/p0-packets-v7/build_report.json`. The staging script verifies pinned SHA-256 hashes and retains scientific compatibility blockers. It does not change A03.

## Run Playwright

```sh
uv run --with playwright python -m playwright install chromium
uv run --with playwright python run_p0_playwright.py \
  --packets analysis/p0-packets-v7 --output analysis/p0-browser-review --site bmrb-dev
```

The default run uploads and configures files but **does not click Process selected files**. Each packet uses a fresh browser context/session. Manually accept the site's terms for each packet. Inspect UI selections and screenshots before proceeding.

To actually process packets whose manifest has no scientific blockers:

```sh
uv run --with playwright python run_p0_playwright.py \
  --packets analysis/p0-packets-v7 --output analysis/p0-browser-review-submit \
  --site bmrb-dev --submit
```

To explicitly attempt provisionally staged cases for **interface testing only**, add `--allow-blocked --cases A04 A07`. This may upload scientifically inconsistent data and should not be interpreted as validation.

## Review archive

The script produces `<output>.zip` containing per-case packet manifest results, SHA-256 upload inventory, configured/final screenshots, HTTP API response bodies and metadata, Playwright HAR files, captured browser downloads, final HTML and summary JSON. API responses may contain sensitive tokens, URLs or server metadata: treat the archive as private and inspect before sharing.

The script does not guarantee the server has finished asynchronously processing after `--wait-seconds` (default 60). It records the observed result and never labels a submission scientifically successful. Browser UI changes may require updating the format label table or completion detection.
