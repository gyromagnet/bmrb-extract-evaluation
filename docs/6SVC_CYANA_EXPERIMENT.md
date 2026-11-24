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
correctly directed facts and a net shortfall of four records. The independent record-level comparison below resolves the missing identities and confirms no duplication across bound directions. The combined output matches the
same loss counts after including the upper-only source. The all-upper model
matches 678/690 in LOL and 1,281/1,293 in both; each has 12 missing and eight
excess facts relative to that counterfactual. Identical aggregate counts do
not establish identity of the discrepant records across arms.

| Arm | Attempt UUID | Output SHA-256 |
| --- | --- | --- |
| UPL | 4e79752e-dffc-4058-928c-808521782fbd | `01916679771f92a585c19ca3b8571e5e44a49370cd2d6a8ff2d5a00494a6d917` |
| LOL | b86c1356-8046-497e-9bdd-bcc8bdcec0f2 | `d03fcd490d296af21a5bdbac58fbf007655eb15a79a95b98c99f2fa4cb3ab59f` |
| Both | 3a0910d7-54b7-4379-bbcd-f8ddfdcf2923 | `0e4e79469b9d29aef661cab222d07274fdc2a028b5d04c12963514a6225070ad` |

The three fresh STAR outputs, three merge reports and three stdout logs were supplied for independent inspection. All nine files matched the SHA-256 and size entries in their corresponding run ledgers; all STAR hashes match the table above. Generated attempt artifacts remain outside Git.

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


## Independent output inspection

The supplied archive `6svc-cyana-upstream-evidence.tar.gz` was inspected
against the pinned native V1 bytes (decompressed SHA-256
`b7d0972767a959e057aa3e9a610fb233234be76649726c93cb744618d1b574ba`).
For each STAR distance loop, group by list and logical restraint ID,
verify all members agree on author endpoint pair and bound direction/value,
and retain the file name, constraint type and potential declared in the
saveframe. The native LOL contains 690 unique unordered author-pair/value
facts; the native UPL contains 603 unique facts. Comparing the per-source
multisets confirms the two individual arms exactly equal their corresponding
lists in the combined arm. The LOL output has no extra pair/value facts
after stripping bound direction, and precisely four omitted source facts.

| Native archive line | Endpoint 1 | Endpoint 2 | Bound (Å) |
| ---: | --- | --- | ---: |
| 678 | 13 LYS HD3 | 24 TYR QE | 1.26 |
| 686 | 15 MET HG3 | 22 VAL HA | 1.22 |
| 689 | 17 ARG HG3 | 18 ASN H | 0.92 |
| 699 | 25 PHE QD | 32 SER HB3 | 0.51 |

Each omitted explicit endpoint pair occurs in another retained pseudoatom
group, with the same numeric value but wrong upper-bound direction: LYS
QD / TYR QE (list 1 ID 637), MET QG / VAL HA (644), ARG QG / ASN H
(646), PHE QD / SER QB (655). The omitted records' original meaning
is not proved redundant by this membership. IDs refer to the LOL-only
output, not the input line numbers. No claim about correct OR logic or
averaging follows.

| Source | Output constraint type | Potential | Logical IDs | Members |
| --- | --- | --- | ---: | ---: |
| LOL | NOE | upper-bound-parabolic | 678 | 1,046 |
| LOL | NOE (lower bound) | lower-bound-parabolic | 8 | 13 |
| UPL | NOE | upper-bound-parabolic | 570 | 890 |
| UPL | general distance | upper-bound-parabolic | 33 | 79 |

The merge reports preserve the original LOL name `bundleShort.lol` and
its staged name `2_bundleShort.lol` (LOL-only) or `3_bundleShort.lol`
(combined), with type nm-res-cya, subtype dist_restraint. Thus upload
filename stripping is not established. Merge reports contain nine
chemical-shift warnings each (five unusual shifts/rotamer observations,
four unusual/rare assignments), no errors, and no direction/omission
warnings. The aggregate backend summary counts 18 warnings; other
stage reports were not supplied. The stdout logs do not expose effective
extension or direction state.

| Arm | Merge JSON SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| UPL | `d0d68ccb34c201c2ed8bb7e45d607dd8069f10a554f96a43db0c9155584c8653` | `37f1e09dfc6ecef729776d77218c9b55c6f3874b50cb1f36bc9f0f784d70cd58` |
| LOL | `b2f25d624697497b5c08bbed58ce5cc8d789d6daceff1d6636953d95b7e69e0d` | `950a56dda48544e64a33a0c62aebd75eb3bbbaa9e5d7b9348c83d50a41870b02` |
| Both | `92e76ac1c5046b10745f420ba3086c4fbd3677945cfe4fc4e35c924af3bb0581` | `429fdd371b8173f90f2404e9bf124f72682cf2968d5045ab3a3b012b147bf6a4` |

### Direction-state boundary

The first occurrence of the inline annotation `UPL SET TO 8A` is
native archive line 317; it occurs on 35 source lines. The low-distance
classification before and after that boundary is exact:

| Source region | Values ≤ 1.8 Å | Correct lower | Wrong upper | Omitted |
| --- | ---: | ---: | ---: | ---: |
| 33–316 | 8 | 8 | 0 | 0 |
| 317–722 | 23 | 0 | 19 | 4 |

All 659 values greater than 1.8 Å are upper bounds. The eight preserved
lower-limit source lines are 56, 156, 225, 252, 254, 274, 308, 315.
This pattern is consistent with magnitude fallback before the first
annotation and an upper-bound state persisting thereafter. Correlation
does not prove the parser's runtime state.

At the inspected public source revision, the listener's
[comment classifier](https://github.com/wwPDB/py-wwpdb_utils_nmr/blob/21e68d4611d22242cb2f7714f323cfbf0ec37fbf/wwpdb/utils/nmr/mr/CyanaMRParserListener.py#L150-L205)
sets `cur_dist_type` to upl or lol when it recognizes those tokens,
unless its inline-comment guard or explicit opposite extension applies.
The [remediation dispatch](https://github.com/wwPDB/py-wwpdb_utils_nmr/blob/21e68d4611d22242cb2f7714f323cfbf0ec37fbf/wwpdb/utils/nmr/NmrDpRemediationLegacyMr.py#L1473-L1504)
has the per-file original name but derives `cya_file_ext` from the
splitter's [mutable current-original-filename state](https://github.com/wwPDB/py-wwpdb_utils_nmr/blob/21e68d4611d22242cb2f7714f323cfbf0ec37fbf/wwpdb/utils/nmr/NmrDpMrSplitter.py#L8695-L8755)
rather than from that argument. This is a plausible extension-propagation
defect, not yet a demonstrated execution trace in the tested image.
An effective explicit LOL extension should suppress upper inference.

### Minimal causal probe

Use original native lines 33, 315, 317 and 333 in that order, retaining
their exact records and inline comments. Make separate derived packets:
the four rows as a .lol or .upl, each with and without the one literal
annotation. The four-arm factorial design isolates filename and annotation
effects while preserving the same restraint facts, coordinates, shifts
and reader selector. Both LOL arms must yield four lower bounds; both
UPL arms must yield four upper bounds. The UPL arms are deliberately
relabelled diagnostic controls, not archived UPL data.

The raw four-row payload is 483 bytes, SHA-256
`03eb8ff11f904bdca5efb1ca0da96c1d7f2db037260df3a145451fc5cab463e2`.
Removing only the leading space and phrase yields 469 bytes, SHA-256
`89d17b18cb57a1aec311ebd88773a80fded0cca221b94f13ba1c645968a3354f`.
Each case uses the same basename with its controlled extension.

```sh
DOCKER_DEFAULT_PLATFORM=linux/amd64 \
BMRB_EXTRACT_BMRB_UTILS_NMR_IMAGE=bmrb-extract/utils-nmr:upstream-merged \
  just cyana-6svc-probe --out analysis/6svc-cyana-probe-20261124
```

The command records the exact expected and observed directional facts,
including omitted and extra facts, not just totals. Each new case
directory retains the existing collector's image identities, input
manifests, output hashes, reports and logs. A scientific failure exits 1
after recording all four outcomes. `--prepare-only` stages but does
not convert; use a different new output directory for the actual run.
These are derived diagnostic fixtures, not full-deposition inputs.

### Observed causal probe results — 2026-11-24

The clean evaluation commit `5e4aeaac4a32112be89d14dc7c3f30289d21eb40`
passed `just fix`, `just check` and `just build` (390 passed, one skipped;
137 scope requirements; 695 immutable files). The same utils-nmr 5.4.6
image ID as the full-source experiment was reported in all four arms.
Each conversion completed with zero errors and 19 warnings. The scientific
command exited 1 as intended because all four arms failed. All four
undirected source pair/value facts and their multiplicities are preserved
in each arm (five member rows); only direction differs.

| Arm | Lower | Upper | Correct | Wrong |
| --- | ---: | ---: | ---: | ---: |
| LOL annotated | 1 | 3 | 1 | 3 |
| LOL clean | 2 | 2 | 2 | 2 |
| UPL annotated | 1 | 3 | 3 | 1 |
| UPL clean | 2 | 2 | 2 | 2 |

| Native line | Author pair | Distance (Å) | LOL annotated | LOL clean | UPL annotated | UPL clean |
| ---: | --- | ---: | --- | --- | --- | --- |
| 33 | 6 LYS HA – 6 LYS HD2 | 4.34 | Upper | Upper | Upper | Upper |
| 315 | 23 TYR HB2 – 34 PHE HA | 1.80 | Lower | Lower | Lower | Lower |
| 317 | 22 VAL HA – 23 TYR QD | 2.91 | Upper | Upper | Upper | Upper |
| 333 | 11 TRP HE3 – 24 TYR HB3 | 1.66 | Upper | Lower | Upper | Lower |

Changing only the filename suffix has no effect on the directional facts
for either payload. Removing only the literal annotation changes the
subsequent 1.66 Å fact from upper to lower for both suffixes. The clean
payload exactly follows magnitude-based inference at 1.8 Å. These paired
observations demonstrate the ineffective suffix and causal effect of the
annotation in the tested conversion pathway, including the reverse error
for deliberately relabelled UPL inputs. They do not identify the internal
state variable or function at which the extension ceases to be effective.

| Arm | Attempt UUID | Output SHA-256 |
| --- | --- | --- |
| LOL annotated | `7a873e9b-17fd-46d0-97dc-c6aaa2f3f788` | `c0a1d0d111c41d4811066d2fd8198150a5fca8bc352c1cfb29d3016b7c3bf5dd` |
| LOL clean | `f43b290a-25c7-4080-b47e-00b4b533f2a2` | `cbc60c54f0072c1eeab8700df28f1451f15b0a08e55e32ad6e9c3df772ee40b2` |
| UPL annotated | `6f9d44ec-4a5d-4c83-a08f-f53154ac97f8` | `a195433042b24ca12fcac61ee933aab52c459fe215aabe55d5611826b006d851` |
| UPL clean | `a72119fd-7169-4335-a11f-e78e931aa55f` | `bcaae1e6f45b32279a36d9608e777442c2e7754196bec4a0f63455a06f7c953a` |

The operator's supplied `result.json` has SHA-256
`24a9e27f9537caca532f50e7290470eb6a4e14ae689159c07da80c184cdc5726`.
The per-fact outcomes and input/image identities were reviewed from that
report; fresh reduced STAR bytes have not been separately checked.

The next diagnostic is the installed image revision and reader/parser
trace (`file_ext`, `upl_or_lol`, `cur_dist_type`, `cur_comment_inlined`).
A candidate fix must make explicit per-file direction authoritative and
prevent incidental inline annotations from changing it. The separate
four-record omission in the full file still requires scientific review.


## Installed-source inspection — 2026-11-24

The source archive extracted from the tested image has SHA-256
`dd983c9a82e0506811269f8d7b6344068d937c4b444488bc71c5fcbf2fd07b3f`.
The files reside beneath `/opt/py-wwpdb_utils_nmr/wwpdb/utils/nmr/`.

| File | Declared version | SHA-256 |
| --- | --- | --- |
| NmrDpMrSplitter.py | 5.4.6 | `71bbb992c2a24c6ac87cd43bf455d7104e61b5c37aa6c76971b289a59af36987` |
| NmrDpRemediationLegacyMr.py | 5.4.6 | `7730c2a9a6c38c70a1bb121036214629dcdd079f3126b535078f0ccc8d62be1d` |
| mr/CyanaMRReader.py | 1.2.0 | `8a1b1d9f959fa12a08ef9cce4b00dae0bc7e5b9e3f1ec4c586b2fd96114a808e` |
| mr/CyanaMRParserListener.py | 1.1.1 | `735e47aba8865063e5cdf0833f3c69d0fbc2c512a122a737a7f3e2edf1ef0979` |

The splitter initializes its archive filename field to None (1615).
Only the public MR extraction path assigns it from an input filename
(3273), after ordinary native files have been skipped (3249–3262).
Native subtype detection separately reads the actual original filename
(2807–2813), then drops that argument before constructing the reader
(2838–2840, 2377–2387, 5862–5865). Remediation likewise reads the
per-file original name (1026–1033) but uses the splitter's archive-state
extension (1484–1492). The reader passes the constructor extension
into the listener (222–228); its separate original filename parameter
only labels saveframe output (232–236).

With no explicit effective extension, the single-value listener
branches use inferred direction or the 1.8 Å threshold (444–482).
The comment classifier (156–205) recognizes UPL and sets direction
state unless the inline guard or explicit opposite extension applies.
The paired probes demonstrate that the inline annotation is effective
in this pathway. The exact dynamic grammar route and parser state
have not been traced. An explicit LOL extension prevents this
particular UPL classifier from setting the wrong state.

The [candidate patch](../issues/CYANA-LOWER-BOUND/filename-propagation.patch)
passes the per-file original name through initial detection and retry,
uses that name during remediation, and makes existing extension
normalization a pure helper. It does not change parser comment handling,
restraint deduplication or archive extraction classification fallback.
It has passed clean application to the extracted source, syntax
compilation of both modified modules and nine isolated extension-helper
cases using a representative extension whitelist; the subsequent reduced
end-to-end qualification passed. No claim is made that the patch
resolves the four omitted logical restraints or every direction issue
in other formats. See the [candidate qualification procedure](../issues/CYANA-LOWER-BOUND/README.md).


## Patched image reduced qualification — 2026-11-24

Evaluation commit `a9b9e75254342b307a16fe542bee3becc0ea608b`,
clean. The original image ID was verified before patch application and
a separate image was built with both patched modules:

`bmrb-extract/utils-nmr:cyana-filename-fix`
(image ID `sha256:a3383103385210114eb5bc2bf99c18f4ff286cd610c9f97118f1cbefcd134992`).

The initial attempt before image build produced no conversion outputs.
The subsequent run in `analysis/6svc-cyana-probe-filename-fix-retry`
completed all four arms and exited 0 with `all_preserved: true`.

| Arm | Expected | Matched | Missing | Excess | Lower | Upper | Warnings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| LOL annotated | 4 | 4 | 0 | 0 | 4 | 0 | 18 |
| LOL clean | 4 | 4 | 0 | 0 | 4 | 0 | 18 |
| UPL annotated | 4 | 4 | 0 | 0 | 0 | 4 | 19 |
| UPL clean | 4 | 4 | 0 | 0 | 0 | 4 | 19 |

All four conversions report zero validation errors and five member rows.
The patched outputs preserve the original author-pair/value identities,
multiplicity and direction (expansion and averaging not qualified).
For each suffix, the annotated and clean variants have identical reported
STAR hashes. Restoring filename propagation alone corrects the observed
magnitude-based and annotation-dependent direction defects in the reduced
case without editing the parser listener.

| Arm | Attempt UUID | Output SHA-256 |
| --- | --- | --- |
| LOL annotated | `d3539b15-2f87-430a-94cc-1716e3ccc492` | `378a42af9edb51b20b54f92a314abb2ca336807f86a5956ba5160cb8ddea39bc` |
| LOL clean | `e0fb2b94-9f9e-4b4f-97ea-0737ee6795d3` | `378a42af9edb51b20b54f92a314abb2ca336807f86a5956ba5160cb8ddea39bc` |
| UPL annotated | `d7e6e454-e80f-48d0-810c-6720ca5b495c` | `9ebe7596c8c28c4e1da9d2d8fb2425297cd3621c592007b6fa278f662f53e9f9` |
| UPL clean | `df0e7fea-0952-4fb2-95c7-a5f5d2b388d5` | `9ebe7596c8c28c4e1da9d2d8fb2425297cd3621c592007b6fa278f662f53e9f9` |

Operator-supplied build and execution transcript SHA-256:
`753b907901d94ac29a7d77936352801000efcfb92d7c0e85265964bf431396a5`.
The transcript's structured assessment was inspected; the raw patched
STAR bytes have not been separately re-read. Full-source experiments
remain outstanding; this is not qualification of all CYANA conversions.
