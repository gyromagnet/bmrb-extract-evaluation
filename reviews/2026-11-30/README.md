# BMRB-Extract release review, November 30, 2026

PDBj production, BMRB production and BMRB development reported NMR utility 5.4.9, MAXIT 11.400, PDBx dictionary 5.419, coordinate and NMR CCD dated November 21, and shift statistics dated November 25. The targeted tests reused the November 24 reproductions and their explicit selectors.

- BMRB-Extract 0.10.1 changes the default selector for a conventional .str upload when another NMR file is present. Converted files with recognized nmr-data names keep the unified selector. The release also changes help-desk error responses. The API replays set selectors explicitly. [BMRB-Extract release PR](https://github.com/yokochi47/bmrb-extract/pull/132)
- NMR utility 5.4.9 propagates the original CYANA extension, recognizes legacy shift saveframes through their principal loop, preserves submitted shift Entity_ID in conversion-server mode, clears shift foreign keys when their labels are missing, and corrects GROMACS decimal counting. It also adds support for attaching earlier warnings to unparsed-data diagnostics. [NMR utility release PR](https://github.com/yokochi47/py-wwpdb_utils_nmr/pull/430)
- MAXIT/CCD main remained at the October 8 commit used for the November 24 review. The deployed CCD and shift-statistics dates advanced. [MAXIT/CCD commit](https://github.com/yokochi47/maxit-ccd/commit/4b8b4bda5aaaa697acc84ef141b8910cb49138ec)

| Report | Finding | PDBj | BMRB production | BMRB development |
| --- | --- | ---: | ---: | ---: |
| [#121 CYANA direction](https://github.com/yokochi47/bmrb-extract/issues/121) | Fixed for the retained 6SVC records. All 686 have matching lower bounds, with zero flipped to upper bounds. | 8000372 | 8900070 | 8900021 |
| [#122 CYANA record identity](https://github.com/yokochi47/bmrb-extract/issues/122) | The same four source records remain absent as separate logical restraints. Their expanded atom pairs and bound values occur in retained groups 645, 652, 654 and 663. This confirms the overlap described upstream. Independent equivalence of the restraint functions remains unverified. | 8000372 | 8900070 | 8900021 |
| [#123 Legacy shift loop](https://github.com/yokochi47/bmrb-extract/issues/123) | Fixed for the fixture. The legacy saveframe is recognized and all four source assignments appear across six output rows because ALA HB expands into HB1, HB2 and HB3. | 8000370 | 8900078 | 8900020 |
| [#124 8SG2 companion restraints](https://github.com/yokochi47/bmrb-extract/issues/124) | The five rejected source rows now appear with 0 Å upper bounds. The unparsed-data diagnostic is absent. A positive interatomic distance cannot satisfy an upper bound of 0 Å. | 8000373 | 8900071 | 8900023 |
| [#125 GROMACS precision](https://github.com/yokochi47/bmrb-extract/issues/125) | Fixed. All 263 lower, upper and upper-linear-limit triples match the source after conversion from nm to Å. Row 1 gives 1.704, 3.222 and 3.722 Å. | 8000374 | 8900072 | 8900019 |
| [#126 Shift Entity_ID](https://github.com/yokochi47/bmrb-extract/issues/126) | Fixed. All six values remain 1. | 8000371 | 8900069 | 8900022 |
| [#127 Shift foreign keys](https://github.com/yokochi47/bmrb-extract/issues/127) | Fixed. Both optional IDs are unknown and the output contains no dangling sample-condition or chemical-shift-reference labels. | 8000371 | 8900069 | 8900022 |

For 8SG2, the source records are lines 1487, 2973, 2974, 2986 and 2990 of
`8sg2-distance_H-bond.upl`. Each has a data-column value of 0.00. The prior
PDBj STAR output in conversion 8000346 contained 3,119 logical restraints and
the new output contains 3,124. The new five have upper bounds of 0.0 in STAR.
Two of the output author residue labels use NH2 where the source uses AMI.

See [the machine-readable issue audit](issue-audit.json) for hosted attempt IDs,
restraint groups and parsed output measurements. Early development-session
creation timeouts and a BMRB production processing HTTP 500 cleared on retry.
The dossier replays use the original 26 packets on the two production hosts.
The targeted development runs are recorded in the issue audit.

## Other tracked controls

- The separate 6SVC UPL dossier case preserved all 603 upper-bound facts on PDBj 8000382 and BMRB production 8900080.
- A01 ran both conversion tasks on PDBj 8000392, BMRB production 8900089 and BMRB development 8900024. All three sessions failed final validation on the same missing GLY H atom. The legacy missing-shift-loop error seen on 5.4.8 was absent.
- The matched shift-only NEF case completed with validation OK on PDBj 8000393, BMRB production 8900091 and BMRB development 8900025.
- The historic wwPDB V2 archive findings concern retained files whose converter build is unknown. The release evidence here covers fresh hosted conversions.
- The earlier development UI upload-count discrepancy and the local evaluation report-schema failure were outside the matched converter replay. The reviewed web change adjusts the suggested selector.

## Refreshed scientific review packets

BMRB production completed coordinate conversion on all 26 cases, including
the CCPN case after a transient processing HTTP 500. The November 19
chemical-component dictionary failure was absent. Both production hosts
completed 25 sessions and supplied 25 official ZIPs. The 5LG9 ARIA peaks
packet failed final validation on both hosts because the available packet
lacks a qualifying restraint set. Its two packets contain conversion
responses and diagnostics.

[Scientific review dossier](scientific-review/README.md) ·
[Hosted results](scientific-review/hosted-results.csv) ·
[November 19 baseline](../../scientific-review/README.md)

## Verify the dossier

Run the offline verifier from the repository root.

```sh
uv run python -m bmrb_extract_evaluation.review_export verify \
  --source reviews/2026-11-30/scientific-review \
  --records reviews/2026-11-30/supporting-records
```
