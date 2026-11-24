# 6SVC CYANA bound-direction experiment

The 2026-11-23 archive witness established that all 690 native lower-limit
restraints were represented as upper limits in the historical wwPDB V2 file.
The retained PDBj BMRB Extract result preserved all 603 submitted UPL facts,
but did not receive LOL. Neither result establishes contemporary LOL handling.

The experiment uses identical 6SVC coordinates and BMRB 34432 assigned shifts
from the retained successful PDBj packet. Only the restraint input changes.

| Arm | Native input | Expected bound facts |
| --- | --- | ---: |
| upl | 4_bundleShort.upl | 603 upper |
| lol | bundleShort.lol | 690 lower |
| both | both files, UPL first | 1,293 |

The exact LOL source is lines 33–722 of the pinned retained V1 archive
(79,541 bytes, SHA-256
`83040dc6a22323193a54e66062bd7cbac76d5091f84869b11f4a99c8bd913bbd`).
The UPL is verified byte-identical to lines 787–1389. The original dossier
and prior attempts remain immutable.

The local-only command stages verified inputs into a new analysis directory
and invokes the existing explicit evidence collector, retaining image
identities, execution and validation statuses, logs and output hashes.
Example using the locally built upstream image:

```sh
DOCKER_DEFAULT_PLATFORM=linux/amd64 \
BMRB_EXTRACT_BMRB_UTILS_NMR_IMAGE=bmrb-extract/utils-nmr:upstream-merged \
  just cyana-6svc --out analysis/6svc-cyana-upstream-20261124
```

The combined input is not required to preserve logical record boundaries if
two one-sided records are represented by an interval. The independent oracle
compares the multiset of individual directional bound facts and reports exact
logical-record comparison separately. Expanded members must agree on the
original author endpoint pair and bound values. Missing, extra, flipped and
unknown bounds do not count as preserved. An all-upper-loss counterfactual
is separate from the scientific result. The experiment does not adjudicate
pseudoatom expansion, averaging, forces, geometry, or full deposition quality.

The optional `--prepare-only` performs no conversion. No hosted submissions
are performed.

## Observed local results — 2026-11-24

Evaluation commit `1a7a7857e3171d0102e5cf632c78beb50ef44d19`;
instance `bmrb_local`; image `bmrb-extract/utils-nmr:upstream-merged`,
utils-nmr version 5.4.6, image ID
`sha256:4e73d8051dfd98adcca5511b839ffb15ff1d6c0e1f5d242eb35f3f8fa67a8300`.
CCD NMR 2026-10-31, chemical-shift statistics 2026-11-04. All three
conversions completed; each reported zero validation errors and 18 warnings.
The experiment exited 1 because two independent scientific assessments failed.

| Arm | Expected | Observed | Matched | Missing | Excess | Lower | Upper | Member rows |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| UPL | 603 | 603 | 603 | 0 | 0 | 0 | 603 | 969 |
| LOL | 690 | 686 | 8 | 682 | 678 | 8 | 678 | 1,059 |
| Both | 1,293 | 1,289 | 611 | 682 | 678 | 8 | 1,281 | 2,028 |

The LOL output's eight lower facts match the original lower facts and all
678 upper facts match the counterfactual upper-only transformation. Thus the
aggregate multiset accounts for 678 direction-reversed output facts, eight
correctly directed facts and a net shortfall of four records. Whether any
source fact appears in both directions, and the exact missing source identities,
require the output bytes. The combined output matches the
same loss counts after including the upper-only source. The all-upper model
matches 678/690 in LOL and 1,281/1,293 in both; each has 12 missing and eight
excess facts relative to that counterfactual. Identical aggregate counts do
not establish identity of the discrepant records across arms.

| Arm | Attempt UUID | Output SHA-256 |
| --- | --- | --- |
| UPL | 4e79752e-dffc-4058-928c-808521782fbd | `01916679771f92a585c19ca3b8571e5e44a49370cd2d6a8ff2d5a00494a6d917` |
| LOL | b86c1356-8046-497e-9bdd-bcc8bdcec0f2 | `d03fcd490d296af21a5bdbac58fbf007655eb15a79a95b98c99f2fa4cb3ab59f` |
| Both | 3a0910d7-54b7-4379-bbcd-f8ddfdcf2923 | `0e4e79469b9d29aef661cab222d07274fdc2a028b5d04c12963514a6225070ad` |

These are transcribed from the operator's local execution report; the fresh
STAR output bytes, validation warning details and converter subtype reports
have not been supplied for separate inspection. The output hashes bind the
next inspection. Generated attempt artifacts remain outside Git.

## Root-cause lead (unconfirmed)

Upstream source inspected at commit
[`21e68d4611d22242cb2f7714f323cfbf0ec37fbf`](https://github.com/wwPDB/py-wwpdb_utils_nmr/tree/21e68d4611d22242cb2f7714f323cfbf0ec37fbf)
contains explicit direction branches in
[`CyanaMRParserListener.py`](https://github.com/wwPDB/py-wwpdb_utils_nmr/blob/21e68d4611d22242cb2f7714f323cfbf0ec37fbf/wwpdb/utils/nmr/mr/CyanaMRParserListener.py#L444-L483).
When no direction is recognized, the fallback treats a value above 1.8 as
an upper bound and otherwise as a lower bound; other classification paths
also exist. The native source contains 31 values at or below 1.8, so that
threshold alone does not establish an explanation for the eight preserved
lower facts. Trace original filenames and effective extension through the
actual image's reader and classify the source-to-output mismatches. The
inspected public commit has not been established as the image's source revision.
The historical archive result and the new local result do not establish
whether any present hosted instance reproduces this defect.
