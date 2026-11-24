# CYANA distance-bound direction is silently misclassified

## Confirmed report (local converter only)

In a local OneDep-style BMRB Extract conversion using utils-nmr 5.4.6,
678 of 690 native CYANA lower-distance restraint facts from PDB 6SVC
become upper bounds with identical author atom pairs and numeric values.
Eight remain lower bounds; four distinct logical records are omitted.
All three tested conversions reported zero errors. The converted
saveframe also declares the corresponding upper-bound-parabolic potential.

Image: `bmrb-extract/utils-nmr:upstream-merged`,
`sha256:4e73d8051dfd98adcca5511b839ffb15ff1d6c0e1f5d242eb35f3f8fa67a8300`.
The exact upstream source revision is not established by the image tag
or version string. No assertion is made about current hosted deployments.

## Reproduction

Run the documented full local experiment with the pinned original
6SVC model, BMRB 34432 shifts, and native archive-derived `.lol`.
The UPL-only arm is a passing control; the LOL-only and combined arms
fail scientific preservation independently of converter acceptance.

```sh
DOCKER_DEFAULT_PLATFORM=linux/amd64 \
BMRB_EXTRACT_BMRB_UTILS_NMR_IMAGE=bmrb-extract/utils-nmr:upstream-merged \
  just cyana-6svc --out analysis/reproduce-cyana-lol
```

The input LOL is V1 archive lines 33–722, SHA-256
`83040dc6a22323193a54e66062bd7cbac76d5091f84869b11f4a99c8bd913bbd`.
Its converted STAR SHA-256 in the observed run was
`d03fcd490d296af21a5bdbac58fbf007655eb15a79a95b98c99f2fa4cb3ab59f`.
The raw output and reports are retained in the operator's attempt archive.

Expected: the 690 source lower bounds retain their direction, atom
identities, and exact values. Actual: eight lower and 678 direction-reversed
upper facts, plus four omitted logical records.

## Verified four-record reproduction

Run `just cyana-6svc-probe` with the same image and a fresh output directory
as described in [the experiment record](../../docs/6SVC_CYANA_EXPERIMENT.md).
The four source records are derived from native archive lines 33, 315,
317 and 333, with numeric distances 4.34, 1.80, 2.91 and 1.66 Å. The
annotated and clean inputs differ only by removal of ` UPL SET TO 8A`
on the third line. The UPL variants deliberately reuse the LOL bytes
under a different extension to exercise filename semantics.

| Input | Expected directions | Observed directions (source order) |
| --- | --- | --- |
| LOL annotated | L L L L | U L U U |
| LOL clean | L L L L | U L U L |
| UPL annotated | U U U U | U L U U |
| UPL clean | U U U U | U L U L |

L = lower; U = upper. All four conversions completed with zero errors
and 19 warnings, preserving every author-pair/value identity without
preserving the intended directions. The evaluation checkout `5e4aeaa`
passed all engineering gates. The per-fact report is hash-bound in the
experiment record; the reduced output files have not been re-read here.

The extension has no observed effect; the annotation causally changes
the subsequent restraint direction. Installed-source inspection identifies the wrong source of the extension:
archive-only mutable filename state is used in native subtype detection
and remediation. See the [installed-source inspection](../../docs/6SVC_CYANA_EXPERIMENT.md#installed-source-inspection--2026-11-24).
The annotation classifier is consistent with the causal result; the exact
dynamic grammar path has not been traced. The four omitted
restraints from the original full source are a separate question.

## Candidate patch qualification

The two-module [filename-propagation.patch](filename-propagation.patch)
is a local candidate only. It passes patch application and Python syntax
compilation against the supplied image source; the extension helper also
passes nine isolated cases with a representative whitelist. Build a
separate image from the exact tested base, without overwriting it. From the
evaluation repository, with the original source archive retained locally:

```sh
(
  set -eu
  repo=$PWD
  base=bmrb-extract/utils-nmr:upstream-merged
  candidate=bmrb-extract/utils-nmr:cyana-filename-fix
  test "$(docker image inspect --format '{{.Id}}' "$base")" = \
    sha256:4e73d8051dfd98adcca5511b839ffb15ff1d6c0e1f5d242eb35f3f8fa67a8300
  work=$(mktemp -d "$repo/analysis/cyana-fix.XXXXXX")
  tar -xzf analysis/cyana-installed-source.tar.gz -C "$work"
  cd "$work/opt/py-wwpdb_utils_nmr"
  git apply --check "$repo/issues/CYANA-LOWER-BOUND/filename-propagation.patch"
  git apply "$repo/issues/CYANA-LOWER-BOUND/filename-propagation.patch"
  docker build --platform linux/amd64 --network none --pull=false \
    -t "$candidate" -f - . <<'DOCKERFILE'
FROM bmrb-extract/utils-nmr:upstream-merged
COPY wwpdb/utils/nmr/NmrDpMrSplitter.py /opt/py-wwpdb_utils_nmr/wwpdb/utils/nmr/NmrDpMrSplitter.py
COPY wwpdb/utils/nmr/NmrDpRemediationLegacyMr.py /opt/py-wwpdb_utils_nmr/wwpdb/utils/nmr/NmrDpRemediationLegacyMr.py
DOCKERFILE
)

DOCKER_DEFAULT_PLATFORM=linux/amd64 \
BMRB_EXTRACT_BMRB_UTILS_NMR_IMAGE=bmrb-extract/utils-nmr:cyana-filename-fix \
  just cyana-6svc-probe --out analysis/6svc-cyana-probe-filename-fix
```

If all four probes preserve the intended direction, run the full source
experiment against the same candidate image:

```sh
DOCKER_DEFAULT_PLATFORM=linux/amd64 \
BMRB_EXTRACT_BMRB_UTILS_NMR_IMAGE=bmrb-extract/utils-nmr:cyana-filename-fix \
  just cyana-6svc --out analysis/6svc-cyana-full-filename-fix
```

The candidate image with ID
`sha256:a3383103385210114eb5bc2bf99c18f4ff286cd610c9f97118f1cbefcd134992`
passed all four reduced arms (16/16 facts, exit 0) on 2026-11-24.
Annotated and clean STAR hashes are identical within each suffix. See the
[patched qualification record](../../docs/6SVC_CYANA_EXPERIMENT.md#patched-image-reduced-qualification--2026-11-24)
for reported hashes and scope. The full-source candidate is not yet tested.

The full experiment may still exit 1 if the independent omission issue
persists. The candidate must not reverse any bounds or regress the UPL
control; complete scientific preservation additionally requires resolving
all omissions. No upstream issue has been filed and no upstream checkout
or hosted service has been modified.
