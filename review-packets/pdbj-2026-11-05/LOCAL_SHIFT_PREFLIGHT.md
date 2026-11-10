# Local assigned-shift review-packet preflight

This workflow prepares five 6NOM/BMRB 30561 real-data candidate submissions
for **pre-review selection**, using the **currently configured local**
`bmrb-extract/utils-nmr:local-fork` image through the evaluation repository's
existing `bmrb_local` profile. It does not attempt to reproduce PDBj's older
utils_nmr installation or establish scientific validity.

## Prepared cases

| Trial | Shift code | Source | Selected input |
| --- | --- | --- | --- |
| `aria` | `nm-shi-ari` | `blocked-attempts/6nom-aria-shifts` | Original ARIA XML |
| `nmrpipe` | `nm-shi-npi` | `blocked-attempts/6nom-nmrpipe-shifts` | Original NMRPipe table |
| `nmrview` | `nm-shi-vie` | `blocked-attempts/6nom-nmrview-shifts` | Traceable residue-block derivative |
| `pipp` | `nm-shi-pip` | `blocked-attempts/6nom-pipp-shifts` | Original PIPP table |
| `xeasy` | `nm-shi-xea` | `blocked-attempts/6nom-xeasy-shifts` | Original XEASY PROT |

Every trial retains the same-study `6NOM.cif` and `6nom-unambig.tbl`
companions from its archived OneDep manifest. Exact archived source SHA-256
and file sizes are verified **before** staging. Outputs, logs and scratch
copies go under ignored `analysis/`; original review inputs are immutable.

The NMRView derivative is explicitly **not** an original native export. The
preflight checks exact multiplicity and identity of all 158
`(residue, atom, decimal value)` source triples. Residue names and auxiliary
metadata are documented in the derivative README. Its syntax and conversion
behavior remain unproven until the local execution step.

## Preparation (does not need Docker)

From the evaluation repository on branch
`feature/review-packet-triage-20261110`:

```sh
just check
just shift-preflight
```

The preflight writes:

```text
analysis/assigned-shift-local-preflight/
  summary.json
  6nom-aria-shifts/
    preflight.json
    inputs/
  6nom-nmrpipe-shifts/
    preflight.json
    inputs/
  6nom-nmrview-shifts/
    preflight.json
    inputs/
  6nom-pipp-shifts/
    preflight.json
    inputs/
  6nom-xeasy-shifts/
    preflight.json
    inputs/
```

A failed source checksum or changed NMRView shift row causes an exception
and prevents success. No network or Docker operation is performed by
`shift-preflight` itself.

## Explicit local conversion (first environment-dependent step)

```sh
just shift-local-run
```

This runs the five staged submissions through the repository's
`bmrb_extract_evaluation.corpus_evidence` CLI with
`--target onedep --instances bmrb_local`. The runner never adds
`--remote`, and never selects hosted instances. It uses the current
`BMRB_EXTRACT_BMRB_UTILS_NMR_IMAGE` configuration, defaulting to
`bmrb-extract/utils-nmr:local-fork`. Docker must be available for
`bmrb_local`. A selective run is possible:

```sh
just shift-local-run --only nmrview
```

The report location is
`analysis/assigned-shift-local-preflight/summary.json`. Per-case
`local-conversion.log` and `local-evidence/` retain diagnostic output
and generated artifacts. A nonzero return means one or more local
runs failed. A zero return means the local CLI completed, **not** that
the output is scientifically correct.

If a local run fails, retain its logs and `local-evidence`. Do not modify
the archived source inputs in response. In particular, an unrecognized
shift format must be classified separately from an atom-mapping or
mandatory-content failure. On success, the scientific reviewer still
needs a preservation-oriented input/output comparison.

## After the local run

Return the `summary.json`, the five
`local-conversion.log` files and any relevant non-sensitive reports.
Local run directories can contain source and output scientific files;
do not upload credentials, remote session maps, HAR files, or unredacted
tokens. Use the resulting evidence to decide whether to promote a trial
to the compact human-review collection or retain it as a negative
regression. No packet is promoted automatically.

The earlier
[parser-source investigation](shift-parser-investigation.md) is historical
context; its deployed-version comparison is no longer an acceptance gate.
