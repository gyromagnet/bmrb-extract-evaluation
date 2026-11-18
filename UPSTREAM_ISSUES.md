# Upstream issue register

This is the **central register** for bugs, suspected flaws, validation anomalies,
and other actionable observations involving repositories maintained by
[yokochi47](https://github.com/yokochi47) or the PDBj/BMRB deployments that
may depend on them. Every newly identified issue must be entered here, even if
its root cause or repository ownership is unresolved. Detailed reports can
live in `docs/findings/`; this file remains the complete index.

**Purpose:** preserve evidence for eventual reporting to the maintainer and
operators, **not** implement fixes in this repository. Do not alter upstream
converter source, patch official container images, or treat a local fork's
behavior as official behavior. No GitHub issue has been filed merely because an
item appears here.

## Recording and classification rules

- Allocate a stable `YOKO-NNNN` ID. Record date observed; exact hosted endpoint
  and conversion/session ID, or local image ID and upstream source revision;
  source/support-file SHA-256s; selected upload types and workflow; raw artifact
  paths and relevant log/report excerpts; a minimal reproduction when possible.
- Distinguish **confirmed implementation defect**, **hosted discrepancy**,
  **validation behavior**, **expected rejection**, **scientific-review candidate**,
  and **undetermined**. Observed behavior is not a demonstrated cause.
- Hosted failures belong to the observed deployment until responsibility can
  be traced to an exact upstream component. A local container is a diagnostic
  comparator, not proof of what is deployed at PDBj or BMRB.
- Keep converter acceptance, automated data checks, and **manual scientific
  review** distinct. Leave `scientific_verdict: not_reviewed` until a reviewer
  inspects the original input and output, identifies discrepancies, and records
  a signed/attributed disposition. Never label a scientific anomaly a confirmed
  correctness defect solely from a native status or warning count.
- Each item remains open until explicitly classified and documented. Reporting
  state is independent: `not_reported`, `reported`, `acknowledged`, `resolved`,
  or `not_upstream`. Preserve original evidence when upstream changes.
- Existing `docs/findings/`, acquisition notes, and immutable run artifacts
  remain authoritative detailed evidence. Do not include credentials or private
  session data in this register.

## Issue index

| ID | Candidate owner / observed surface | Classification | Observed evidence | Reporting |
| --- | --- | --- | --- | --- |
| YOKO-0001 | `py-wwpdb_utils_nmr` — local XEASY parser | **Confirmed implementation defect** | Both tested images raise `AttributeError` for `exptlMethod` | not_reported |
| YOKO-0002 | `py-wwpdb_utils_nmr` — local NEF peak validator | **Confirmed robustness defect**, invalid/complex input | `list index out of range` internal error in `__testCsValueConsistencyInPkLoop` | not_reported |
| YOKO-0003 | `py-wwpdb_utils_nmr` — local NEF translator | **Validation/rejection observation**; conformance unverified | Translation rejects `24B` sequence code and does not produce STAR | not_reported |
| YOKO-0004 | PDBj conversion 8000226; component unassigned | **Scientific-review candidate** — apparent content loss | Original 1PQX NEF shift/restraint loops absent from retrieved STAR | not_reported |
| YOKO-0005 | PDBj conversion 8000200; component unassigned | **Hosted discrepancy**, root cause unknown | Four input assigned shifts missing from preview; raw output inaccessible | not_reported |
| YOKO-0006 | PDBj conversion 8000229; component unassigned | **Reader/dialect compatibility observation** | ARIA-labelled `.tbl` rejected under native ARIA selector | not_reported |
| YOKO-0007 | PDBj/BMRB approved shift-only conversions 8000222/8900013 | **Scientific-review candidate** — identifier preservation | `_Atom_chem_shift.Entity_ID` changes from `1` to `.` in both outputs | not_reported |
| YOKO-0008 | PDBj conversions 8000230/8000231 | **Scientific-review candidate** — detailed diagnostics | Completed cases report missing/unusual/torsion findings | not_reported |
| YOKO-0009 | BMRB production conversions 8900010/8900011 | **Hosted workflow discrepancy**, component unassigned | Localized conversion failure during shift-only/A01 controls | not_reported |
| YOKO-0010 | `py-wwpdb_utils_nmr` — local 6R28 consistency report | **Validation behavior difference**, not proven defect | Upstream 5.4.7 reports `Chem_shift_ref.Atom_group='0'` enumeration mismatch | not_reported |
| YOKO-0011 | BMRB development — MAXIT coordinate conversion; `maxit-ccd` image candidate | **Confirmed hosted execution failure**; deployment/package root cause not proven | 2BUG model conversion fails with missing/inaccessible `/opt/maxit/data/binary/*.odb`; NMR task aborted | not_reported |

## Evidence and next investigation for each item

### YOKO-0001 — XEASY parser reads missing `exptlMethod`

- **Observed:** 2026-11-17, `real/peaks/xeasy/rosetta_aro.peaks`, OneDep
  separated workflow, identical input bundles in the two local profiles.
- **Component:** `yokochi47/py-wwpdb_utils_nmr`,
  `wwpdb/utils/nmr/pk/XeasyPKParserListener.py`, line 777,
  `fillSpectralDimWithLabels()`.
- **Result:** `NmrDpUtility exit 1`, `AttributeError` for
  `XeasyPKParserListener.exptlMethod` in both local 5.4.4 and 5.4.7 image
  comparisons. Neither run generated a conversion report or STAR output.
- **Evidence:**
  `analysis/corpus-profiles/{pdbj-20261021,upstream-frozen}/d322024c0afb0206/`
  (`results.json`, preserved stdout and image identities).
- **Next:** retain a minimal self-contained XEASY example and exact source hash
  for the eventual upstream report. Do not modify the installed converter.
- **Scientific verdict:** `not_reviewed`; execution failed before reviewable output.

### YOKO-0002 — NEF validator reports an internal index error

- **Observed:** 2026-11-17, `real/unified/nef/CCPN_Commented_Example_0_2.nef`.
- **Component:** `yokochi47/py-wwpdb_utils_nmr`,
  `NmrDpUtility.__testCsValueConsistencyInPkLoop()`.
- **Result:** `list index out of range` is recorded as `internal_error` while
  processing a declared 15-dimensional dummy peak spectrum with nine available
  dimension rows. This fixture also has other invalid or ambiguous features;
  the internal exception is not proof that the input should be accepted.
- **Evidence:**
  `analysis/corpus-profiles/upstream-frozen/4a4e08be1a465464/workspace/case-001/log/C_8000001_nmr-data-str_deposit.json`
  and `C_8000001_nmr-data.stdout.log`.
- **Next:** isolate the dimensional inconsistency and confirm that a controlled
  invalid input receives an actionable diagnostic rather than an internal error.
- **Scientific verdict:** `not_reviewed`.

### YOKO-0003 — CCPN sample NEF rejected during translation

- **Observed:** 2026-11-17, same NEF file and profile pair as YOKO-0002.
- **Result:** `no NMR-STAR output produced`; final translation reports
  `invalid literal for int() with base 10: '24B'`. The input also contains
  noninteger sequence codes, an absent `_nef_sequence.index`, conflicting
  residue identities and other errors. The shared coordinate model is unrelated
  to the NEF sequence. Neither version produces a final STAR file.
- **Evidence:**
  `analysis/corpus-profiles/{pdbj-20261021,upstream-frozen}/4a4e08be1a465464/`;
  consistency and deposit JSONs and stdout log.
- **Next:** determine the expected NEF treatment of insertion-code-like
  sequence identifiers before deciding whether this is a converter defect,
  expected rejection or diagnostic-quality issue. Do not silently modify the
  upstream source or turn the specimen into a purported positive control.
- **Scientific verdict:** `not_reviewed`.

### YOKO-0004 — 1PQX PDBj NEF output lacks experimental loops

- **Observed:** PDBj conversion `8000226`.
- **Result:** the original submitted NEF has 954 shift rows, 1,544 distance
  restraint rows and 178 dihedral rows. The retrieved NMR-STAR contains sequence
  data only, with none of those experimental loops. The root cause and input
  validity remain under review; no upstream repository has been assigned.
- **Evidence:** `docs/REAL_PACKET_ACQUISITION.md` and preserved
  `analysis/pdbj-format-expansion-20261105/` source/output pair.
- **Next:** expert manual comparison of the exact packet, input/output facts,
  validation report and workflow options; identify the first loss stage.
- **Scientific verdict:** `not_reviewed`.

### YOKO-0005 — PDBj preview lacks four assigned shifts

- **Observed:** PDBj conversion `8000200`, 2026-10-21.
- **Result:** four input shifts are present in the source, but the failed-session
  preview shows none and the report says mandatory shifts are missing. Raw
  generated output is not available, so content loss in that raw file is **not
  established**. The historical 612-byte fixture was subsequently classified
  as a legacy negative case, not a qualified modern submission.
- **Evidence:** `docs/findings/PDBJ-0001-atom-chem-shift-missing.md`.
- **Next:** inspect raw output via authorized read-only retrieval if possible;
  resolve interpretation and metadata completeness before root-cause assignment.
- **Scientific verdict:** `not_reviewed`.

### YOKO-0006 — ARIA producer syntax rejected by hosted reader

- **Observed:** PDBj conversion `8000229`.
- **Result:** a producer-labelled ARIA `.tbl` in CNS/XPLOR grammar was rejected
  under the native ARIA file selector. This does not establish that the declared
  selector promises to support that grammar. Later local tests used different
  supporting input context and cannot establish hosted regression or a fix.
- **Evidence:** `docs/REAL_PACKET_ACQUISITION.md` and preserved packet evidence.
- **Next:** compare advertised dialect behavior against producer documentation
  and exact uploaded type and support files.
- **Scientific verdict:** `not_reviewed`.

### YOKO-0007 — Entity_ID missing from two approved hosted conversions

- **Observed:** PDBj `8000222` and BMRB development `8900013`, 2026-11-05.
- **Result:** all six assigned-shift rows retain their chemical-shift values,
  but each source `_Atom_chem_shift.Entity_ID` is `1` and each output value is
  `.`. Whether this is scientifically justified by the deposition context
  requires review; native `OK` does not certify identifier preservation.
- **Evidence:** `docs/HOSTED_DOWNLOAD_FINDINGS_20261105.md` and retained
  `analysis/paired-hosted/positive-shifts-01/` comparison package.
- **Next:** manual scientific disposition of entity mapping and auxiliary
  assembly information; separate accepted representation change from loss.
- **Scientific verdict:** `not_reviewed`.

### YOKO-0008 — 7UV4 detailed findings despite completed processing

- **Observed:** PDBj `8000230` (NMRVIEW) and `8000231` (PONDEROSA).
- **Result:** initial progress indicated completion, while detailed reports
  show 30 missing-data, 16 unusual-data, and 76 torsion findings per case.
  Warning presence alone is not an implementation or scientific defect.
- **Evidence:** `docs/REAL_PACKET_ACQUISITION.md`, preserved original STAR,
  paired source files, and local review worksheets.
- **Next:** manual row-by-row interpretation, especially duplicated peak input
  when the complete original STAR already contains embedded peak tables.
- **Scientific verdict:** `not_reviewed`.

### YOKO-0009 — BMRB production conversions diverge from other environments

- **Observed:** production `8900010` (shift-only) and `8900011` (A01),
  2026-11-05. Production is a separate comparison cohort from BMRB development.
- **Result:** NMR conversion failed in the first case; coordinate conversion
  failed in the second. Version, deployment and configuration differences remain
  unresolved. Do not assign these failures to `yokochi47` code prematurely.
- **Evidence:** `docs/HOSTED_DOWNLOAD_FINDINGS_20261105.md`, historical
  `analysis/paired-hosted/production-*-20261105/` controls.
- **Next:** only if within the approved campaign, compare exact packets and
  worker versions with PDBj and BMRB development; no upstream repair work.
- **Scientific verdict:** `not_reviewed`.

### YOKO-0010 — 6R28 diagnostic added in upstream 5.4.7

- **Observed:** local PDBj-20261021 vs upstream-frozen profile, 2026-11-17.
- **Result:** identical intermediate files and identical substantive STAR
  values; final STAR differs only in ordering of two `_Entry` tags. New report
  includes `Chem_shift_ref.Atom_group='0'` `enum_mismatch` while both conversion
  summaries remain `Warning`, six warnings, zero errors. New diagnostic may be
  legitimate and is **not** presently a confirmed defect.
- **Evidence:**
  `analysis/corpus-profiles/comparison/pdbj-20261021-vs-upstream-frozen/e4a440c2c13f8286.json`
  and corresponding result/report and STAR files.
- **Next:** assess dictionary rules and actual values during scientific review.
- **Scientific verdict:** `not_reviewed`.

### YOKO-0011 — BMRB development MAXIT cannot read required binary dictionaries

- **Observed:** 2026-11-18, BMRB development
  `https://dev.extract.bmrb.io`, OneDep separated submission `2bug-aria`.
  The server reported `convert_model=failed` at 2026-11-18 21:21:59 UTC;
  `convert_nmr_data=aborted`, `execution_status=failed`,
  `validation_status=unknown`, and `status=rejected`. The official download
  returned `ConversionNotCompleted`. The original attempt's private recovery
  checkpoint is retained locally; **do not commit or share the session token**.
  The remote conversion ID is not established in this register.
- **Input identity / exact selected upload types:** `target_depsys=onedep`;
  `coordinates:co-cif` = `2BUG.cif`, SHA-256
  `cffdd340a2accbd4610a1042bd41f508b7f6c4471ee71446c042f434b5cff279`;
  `chemical_shifts:nm-shi` = `bmr6696_3.str`, SHA-256
  `60f4e3f1418bc258c421379239396469c34d22fdef8f83934b7116ff994d6085`;
  `restraints:nm-res-ari` = `2bug-aria-native.mr`, SHA-256
  `ead709d534a4b9b164f801977ab2958dba4ead101414c012b738e991fc98a94e`.
  These were checked against the frozen historical PDBj input manifest before
  submission.
- **Read-only recovery:** a query to `GET /api/log` with
  `task=convert_model` for the **existing** BMRB development session returned
  four log lines, verbatim:

  ```text
  NdbToken::Read: Can't find /opt/maxit/data/binary/ndb_tokens.odb
  SpaceGroup::Read: Can't find /opt/maxit/data/binary/space_group.odb
  CategoryMapping::Read: Can't find /opt/maxit/data/binary/ndb_cif.odb
  ++ERROR - Read chemical component dictionary failed.
  ```

- **Observed comparison:** historical PDBj production conversion `8000240`
  completed on 2026-11-05 with this same input bundle and downloaded model and
  NMR outputs (18 NMR validation warnings; no scientific verdict). PDBj reported
  MAXIT `11.400`, utils-nmr `5.4.5`, coordinate/NMR CCD `2026-10-31`, and
  PDBx dictionary `5.418`. BMRB development reported MAXIT `11.400`,
  utils-nmr `5.4.7`, coordinate/NMR CCD `2026-11-14`, and PDBx dictionary
  `5.419`. Matching MAXIT version strings do **not** establish identical image
  digests, filesystem contents, or runtime permissions. utils-nmr did not
  execute after the model task failed.
- **Plausible source-level cause, NOT confirmed on the deployment:**
  `yokochi47/maxit-ccd/Dockerfile` runs `make binary` and then
  `chmod -R 644 data/binary`. Applying mode `0644` recursively to directories
  removes their traversal/execute bit. The image later uses `cp -a data /opt/`,
  preserving permissions, and places the result under
  `/opt/maxit/data`. In
  `yokochi47/bmrb-extract/prefect/flows/core/process_session.py`, the MAXIT
  conversion is executed with Docker `-u <worker UID>:<worker GID>`.
  If that effective user cannot bypass directory permissions, binary dictionary
  files may be present but unreadable, producing "Can't find" diagnostics.
  Alternatively, the actual deployed image may omit the files, mount a
  different directory, or differ from the inspected source. Neither the
  effective deployed UID/GID nor the image digest and on-disk permissions have
  been observed. Attribute the confirmed failure to **BMRB development** until
  the operator verifies the origin.
- **Suggested maintainer/operator checks:** capture the deployed
  `MAXIT_CCD_IMAGE` reference and immutable digest; inspect
  `/opt/maxit/data/binary` and each named `.odb` file **inside that image**;
  check directory traversal and file readability under the exact Docker
  `-u` identity used by the Prefect worker; compare against the working PDBj
  deployment. If the inspected Dockerfile is used, preserve execute/search
  permissions for directories while keeping data files readable (e.g.,
  `find data/binary -type d -exec chmod 755 {} +` and
  `find data/binary -type f -exec chmod 644 {} +`). Verify that
  `make binary` actually generated all required resources, and run a
  non-root image smoke test before rebuilding/redeploying. Do **not** change
  original packet bytes or silently substitute images in this evaluation.
- **Evidence:**
  `analysis/bmrb-dev-stage6-2bug-20261118/2bug-aria/hosted-run/runs.jsonl`
  and its per-attempt progress ledger (failure states, version snapshot,
  recorded input bundle);
  `analysis/bmrb-dev-2bug-model-log-20261118/model-log-summary.json`
  and `model-log-redacted.txt` (server log);
  `analysis/bmrb-dev-2bug-diagnostic-redacted.json` (filtered first-pass
  diagnosis);
  `review-packets/pdbj-2026-11-05/2bug-aria/work/manifest.json`
  (successful PDBj reference and SHA-256s).
  Upstream source inspected: `yokochi47/maxit-ccd/Dockerfile` and
  `yokochi47/bmrb-extract/prefect/flows/core/process_session.py`.
  These source inspections are hypotheses about the deployment, **not**
  proof of its currently deployed code or image.
- **Reproduction:** use the exact archived inputs and upload types shown
  above. The 2026-11-18 attempt is already recorded, and the server can be
  inspected with read-only `/api/log`. Do not rerun unchanged while the
  environment remains defective. After operator confirmation/repair, execute
  a **new, explicitly authorized** BMRB development submission, preserve
  both attempts, and compare model output, NMR conversion, validation and
  release artifacts against the historical PDBj baseline.
- **Reporting:** `not_reported`. **Scientific verdict:** `not_reviewed`.
  Missing MAXIT runtime resources are a conversion infrastructure failure,
  not evidence that the 2BUG deposition is scientifically incorrect.

## Unattributed historical fork findings

`STATUS.md` documents nine historical defects addressed in an independently
modified local converter fork, as well as later local changes for author-label
preservation and NEF molecular-table handling. Those historical experiments
**do not establish** that each issue exists in the currently pinned upstream
repository or on either hosted deployment. Keep their original history and
proof, and create a separate numbered entry here for each one **if and when**
upstream or hosted evidence confirms it. Do not patch upstream to reproduce
fork-only behavior or silently adopt fork fixes as the evaluation baseline.
