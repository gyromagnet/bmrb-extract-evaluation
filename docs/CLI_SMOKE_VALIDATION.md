# Stage-aware corpus CLI: functional smoke qualification

This is a **manual, local-only** qualification procedure for the typed
submission CLI. It is intentionally separate from the automated `just check`
suite. The tests in the repository mock converters and HTTP interactions;
they do not establish that live Docker, actual hosted APIs or scientific
preservation succeed.

## 1. Prerequisites

Run in `bmrb_extract_backend`, with the adjacent
`../bmrb-extract-evaluation` checkout and the pinned `pdbj` and `bmrb`
Docker image profiles installed. Do not pull mutable image tags or run hosted
conversion for this procedure.

```sh
git status --short
git rev-parse HEAD
just check
```

The fixture below previously completed successfully via the legacy local
profile runner. That does **not** establish that the new explicit-input path
will work. The exact original file is retained outside the backend.

## 2. Execute exactly one explicit submission

```sh
uv run python -m bmrb_extract_evaluation.corpus_evidence \
  --file chemical_shifts=../bmrb-extract-evaluation/test_files/synthetic/positive/chemical_shifts/nmr_star/assigned_shifts.str \
  --target bmrbdep \
  --instances pdbj_local bmrb_local \
  > /tmp/bmrb-explicit-cli-smoke.json
```

Progress streams to **stderr**, while the final machine-readable summary goes
to the redirected stdout file. The command must exit with code **0** for a
fully completed, native-validation-OK run. If it exits nonzero, preserve the
attempt; do not rerun blindly. Look at the latest
`analysis/corpus-evidence/attempts/<UUID>/status.jsonl` and the corresponding
record in `runs.jsonl`.

## 3. Check stage transitions, ledgers and output bytes

Run after a successful command in step 2:

```sh
uv run python - <<'PY'
import hashlib
import json
from pathlib import Path

summary = json.loads(Path("/tmp/bmrb-explicit-cli-smoke.json").read_text())
attempt = summary["attempt_id"]
assert summary["status"] == "completed", summary

log_path = Path(summary["progress_log"])
events = [json.loads(line) for line in log_path.read_text().splitlines()]
assert all(event["at"] and event["stage"] and event["state"] for event in events)
assert any(event["instance"] == "submission" and event["stage"] == "intake.file.1"
           and event["state"] == "completed" for event in events)
assert any(event["instance"] == "submission" and event["stage"] == "evidence"
           and event["state"] == "completed" for event in events)

run_records = [
    json.loads(line)
    for line in Path(summary["ledgers"]["runs"]).read_text().splitlines()
]
run = next(record for record in run_records if record["attempt_id"] == attempt)
assert run["overall_status"] == "completed"
root = Path(run["artifacts_root"])
stages = {"environment.images", "intake.prepare", "conversion.nmr",
          "validation", "results.local"}

for instance in ("pdbj_local", "bmrb_local"):
    row = run["observations"][instance]
    assert row["collection_status"] == "observed", (instance, row)
    assert row["execution_status"] == "completed", (instance, row)
    assert str(row["validation_status"]).lower() == "ok", (instance, row)
    completed = {event["stage"] for event in events
                 if event["instance"] == instance and event["state"] == "completed"}
    assert stages <= completed, (instance, sorted(completed))
    files = row["artifacts"]["files"]
    assert any(file["path"].endswith("/output/C_8000001_nmr-data.str")
               and file["size"] > 0 for file in files), (instance, files)
    for file in files:
        saved = root / file["path"]
        payload = saved.read_bytes()
        assert len(payload) == file["size"], saved
        assert hashlib.sha256(payload).hexdigest() == file["sha256"], saved
    print(f"{instance}: verified {len(files)} retained artifacts")

case_records = [json.loads(line)
                for line in Path(summary["ledgers"]["cases"]).read_text().splitlines()]
case = next(row for row in case_records if row["attempt_id"] == attempt)
assert case["submission"] == summary["submission"]
assert len(case["submission"]["files"]) == 1

comparison_records = [json.loads(line)
                      for line in Path(summary["ledgers"]["comparisons"]).read_text().splitlines()]
comparison = next(row for row in comparison_records if row["attempt_id"] == attempt)
local_pair = next(row for row in comparison["pairwise"]
                  if set(row["instances"]) == {"pdbj_local", "bmrb_local"})
assert local_pair["input_bundle"]["status"] == "equivalent"
assert local_pair["scientific"]["status"] == "not_evaluated"

print(f"PASS: CLI stage/evidence smoke test — attempt {attempt}")
print("NOTE: native OK does not establish scientific preservation")
PY
```

Do not treat a successful execution, validated artifact hash, or agreement
between native reports as proof that all four input chemical-shift records
survived conversion. Independent row-level source/output checks remain a
separate task in [TODO.md](../TODO.md).

## 4. Examine a known NEF input without submitting

```sh
uv run python -m bmrb_extract_evaluation.corpus_evidence \
  --file nef=../bmrb-extract-evaluation/test_files/scraped/unified/nef/CCPN_Commented_Example_0_2.nef \
  --target bmrbdep --dry-run
```

Confirm a one-file `nm-uni-nef` manifest, input SHA-256 and file size. No
Docker job, hosted session or evidence attempt should be created.

## 5. Optional, separately authorized hosted qualification

**Do not run this automatically.** After reviewing the local evidence and
the existing PDBj failure investigation, the operator can authorize one
selected hosted endpoint explicitly:

```sh
BMRB_EXTRACT_ALLOW_REMOTE=1 uv run python -m bmrb_extract_evaluation.corpus_evidence \
  --file chemical_shifts=../bmrb-extract-evaluation/test_files/synthetic/positive/chemical_shifts/nmr_star/assigned_shifts.str \
  --target bmrbdep --remote --instances pdbj_hosted \
  > /tmp/bmrb-explicit-cli-hosted.json
```

Review the per-attempt progress events for `session.create`,
`session.configure`, `upload.1`, `submission.process`, server task
transitions, native validation, metadata retrieval and downloaded/unavailable
artifacts. Native validation may legitimately return `Error`; the CLI should
record this without claiming conversion equivalence. Never publish private
session tokens or request broad retries. Do not merge into `main` based on
mock-based checks or code-quality checks alone.
