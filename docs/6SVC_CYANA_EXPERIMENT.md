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

The optional `--prepare-only` performs no conversion. New conversion results
are not yet observed. No hosted submissions are performed.
