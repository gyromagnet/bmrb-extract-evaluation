# Hosted scientific review campaign — evidence-first handoff

The existing PDBj and BMRB.io deployments are the **systems under test**. No
remote submissions or local converter changes are part of this handoff. The
review queue in `review/hosted_scientific_review_20261117.json` defines five
host-specific attempts across three groups, with 26 manual scientific questions.
All verdicts start at `not_reviewed`.

The observations below are **historical claims from existing project evidence**,
not new verification against original bytes. Complete scientific conclusions
require the original files, actual downloaded outputs, detailed reports,
metadata and independent reviewer decisions under
[`SCIENTIFIC_REVIEW_PROTOCOL.md`](SCIENTIFIC_REVIEW_PROTOCOL.md).

## Review order

| Priority | Hosted attempt | Related register | Historical observation / review concern | Outstanding verification |
| --- | --- | --- | --- | --- |
| 1 | PDBj `8000226`, 1PQX NEF | `YOKO-0004` | Source described as 954 shifts, 1,544 distance restraints, 178 dihedrals. Retrieved STAR described as containing sequence only (91 residues) | Confirm source admissibility, support model, byte identities, actual output, report and first loss stage |
| 2 | PDBj `8000222`, shifts-only | `YOKO-0007` | Six shifts reported retained except `Entity_ID=1` becomes `.` | Judge whether input molecular-entity semantics are valid and whether output normalization is justified |
| 2 | BMRB development `8900013`, shifts-only | `YOKO-0007` | Same six shifts and changed `Entity_ID`, with different instance-specific output hash | Independently review, then compare corresponding PDBj output |
| 3 | PDBj `8000230`, 7UV4 NMRVIEW | `YOKO-0008` | Detailed findings include 30 missing-data, 16 unusual-data, 76 torsion items | Inspect whether independently submitted peak table duplicates data embedded in the full original STAR; categorize each diagnostic |
| 3 | PDBj `8000231`, 7UV4 PONDEROSA | `YOKO-0008` | Same reported diagnostic counts | Verify original peak mapping, completeness, ambiguity, torsion semantics and output records |

Source documentation: [`REAL_PACKET_ACQUISITION.md`](REAL_PACKET_ACQUISITION.md),
[`HOSTED_DOWNLOAD_FINDINGS_20261105.md`](HOSTED_DOWNLOAD_FINDINGS_20261105.md),
[`UPSTREAM_ISSUES.md`](../UPSTREAM_ISSUES.md).

## Prepare a review queue without altering evidence

The new module `bmrb_extract_evaluation.scientific_review` creates an index,
review readiness table and manual scientific worksheet. It **does not** interpret
native validation as scientific acceptance, copy scientific data into shareable
bundles, retrieve session credentials, or submit to hosted endpoints.

First fingerprint the already prepared PDBj review ZIP, **if present**:

```sh
uv run python -m bmrb_extract_evaluation.scientific_review inventory \
  --archive analysis/pdbj-format-expansion-20261105/pdbj-real-file-pairs-v3.zip \
  --out analysis/manual-review-20261117/archive-index.json
```

The generated `archive-index.csv` contains each ZIP member name and SHA-256.
It is an *inventory*, not an inference of input/output roles. The exact path
above is an existing documented review-bundle location; verify that it exists.

To generate a queue even before locating artifacts:

```sh
uv run python -m bmrb_extract_evaluation.scientific_review prepare \
  --plan review/hosted_scientific_review_20261117.json \
  --out analysis/manual-review-20261117/queue
```

An optional local JSON binding manifest identifies exact input, output, support
and report artifacts for every attempt. Example (save as an untracked file):

```json
{
  "cases": {
    "PDBJ-8000226-1PQX": {
      "source_nef": {
        "archive": "analysis/pdbj-format-expansion-20261105/pdbj-real-file-pairs-v3.zip",
        "member": "REPLACE_WITH_VERIFIED_MEMBER_PATH"
      },
      "hosted_star": {"path": "REPLACE_WITH_VERIFIED_OUTPUT_PATH"}
    }
  }
}
```

Use the archive inventory to select verified member paths; never infer a role
or matching scientific context solely from a filename. To bind, add
`--bindings analysis/manual-review-20261117/bindings.local.json` to the
`prepare` command. Paths are relative to `--repo` (default: working directory),
or absolute. A binding may provide `expected_sha256`. Where the plan already
contains known hashes, those are enforced. Mismatched hashes fail closed.
Unbound required roles remain explicitly missing. Newly fingerprinted bytes
without an external source hash are **not** certified to be authentic originals.

The `readiness.csv` and `manual_review.csv` outputs are safe metadata worksheets
only; no original scientific data are copied. The reviewer records *actual*
source and output locations, observations, transformations, an assessment,
unchecked properties, reviewer identity and date. The historical claims in
those CSV rows must be independently confirmed or rejected, not rubber-stamped.

## Constraints and stopping criteria

- Do not upload, approve, resubmit or download hosted sessions without the
  separate applicable authorization and policy checks.
- Distinguish invalid input, incorrect rejection, user/deployment issues and
  true scientific-content loss. No presumption that successful conversion is
  scientifically valid; no presumption that missing data implies a code defect.
- Verify full matched companion inputs, correct file type and chosen workflow.
  The same NMR source with a different coordinate model is not a comparable packet.
- Review each scientific category and its relationships, not merely category
  counts. For 7UV4, check potential duplication due to embedded peak loops.
- Full manual review is not complete until a scientific reviewer inspects the
  actual input/output/report files, records reasoned dispositions and signs the
  review. Unavailable artifacts and unchecked content remain unknown.
- Promote an issue from `scientific-review candidate` in `UPSTREAM_ISSUES.md`
  only with cited artifact hashes, manual review evidence, scope, and causal
  uncertainty. Never assign a hosted discrepancy to a specific upstream repo
  without evidence of the deployed component.
