# Evaluation status

## Current evaluation boundary (2026-11-17)

Primary targets are the existing PDBj and BMRB.io deployments. The
upstream `yokochi47/py-wwpdb_utils_nmr` image is the local default
diagnostic reference; prior local fork revisions are historical only.
The frozen upstream image has passed the 6R28 basic conversion control.
The ARIA/CYANA local probes completed; XEASY raises an upstream parser
exception; the NEF control contains malformed data and an internal
validator exception. See `UPSTREAM_ISSUES.md`. Conversion outcomes and
native reports are not scientific certification. Final scientific
verdicts require original input/output manual review under
`docs/SCIENTIFIC_REVIEW_PROTOCOL.md`.


Current priority is real-source PDBj input/output pairs for coworker manual
scientific review.
The new source retrieval inventory is `source-packets/2026-11-05/README.md`: 12
original depositions plus ARTINA, CCPN, DYNAMO, PALES and developer examples.
6SVC supplies new SPARKY/XEASY/CYANA submission candidates. Sources are not
conversion results; PIPP original PCK acquisition and experimental topology
correspondence remain open. Original XML truncations are explicitly recorded.
 The expanded six-pair bundle is
`analysis/pdbj-format-expansion-20261105/pdbj-real-file-pairs-v3.zip`.
It preserves the three v2 cases and adds 1PQX NEF/PDB plus matched 7UV4 NMRVIEW
and PONDEROSA peaks. The 1PQX output loses all supplied shift/restraint loops;
this is a flagged failure example, not a qualified NEF conversion. Three blocked
attempts are a separate appendix and are not counted as input/output pairs.
All scientific verdicts remain not reviewed. Exact inputs/outputs, provenance,
findings, reports, hashes and a worksheet are included; private sessions/traces
are excluded. See [the acquisition plan](docs/REAL_PACKET_ACQUISITION.md).

Matching CYANA producer files are acquired, but modern shift conversion remains
blocked. AMBER lacks matching topology. SPARKY and NMRPIPE/PIPP need verified
full companion sets. The campaign's format-acquisition-matrix.csv records all
frontend upload routes without equating file specimens to scientific coverage.

Instance parity scope is PDBj versus BMRB-Dev only. BMRB production is deferred
because it has not been updated; prior production evidence remains historical.
Hosted approval/retrieval is implemented with explicit reviewed-results opt-in.
The earlier synthetic shift-only control showed Entity_ID loss; see
[the November 5 findings](docs/HOSTED_DOWNLOAD_FINDINGS_20261105.md).

The official scope still contains 137 requirements and 66 packet candidates;
17 selected interactions remain required. Its candidates are **not scientifically
qualified positive depositions**. The [fixture review](docs/FIXTURE_QUALIFICATION.md)
documents producer contracts, repaired inputs and unresolved consistency gaps.

Historical experiments with the locally modified converter fork addressed nine issues:
missing experiment-method initialization, the standalone XEASY translator,
empty parent list identities, self-alignment of the wrong sequence and nullable
unknown content in diagnostic reports, discarded translation report paths,
absent optional assembly annotation columns, empty required shift lists, and
unavailable output-statistics metadata rejected by the report schema. The backend schema is synchronized.
Original user edits and seed tools were archived before integration.

Current focus is the [matched CNS baseline](docs/MATCHED_CNS_BASELINE.md), extending
the [explicit shift core](docs/SHIFT_CORE_QUALIFICATION.md).
Two separate constructed seeds pass `explicit-shifts-v1`, each with two distinct,
byte-identical native attempts. They account for six STAR and three NEF shift
observations, relationships, precision, uncertainty, missingness and metadata.
These are scoped scientific conversion controls, not full dictionary/deposition
certificates or replacements for the 66 official candidates. Two unavailable
archival calibration/condition references remain explicitly unknown.

The 2L9R/BMRB 17484 direct CNS hydrogen-bond profile now has immutable public
sources, an independently checked shift-view extraction and all-model geometry.
Two v16 attempts preserve 806 shifts, 38 pairs/bounds/weights and all 23,780
coordinate records, with byte-identical outputs. All 760 distances are retained:
129 raw violations, three at 0.1–0.2 Å and none above 0.2 Å. Five aggregated native
warnings retain explicit dispositions; full parent force/NOE/torsion/RDC semantics
and experimental assignment correctness remain open. Evaluation passes 297 tests,
74% coverage and the architecture/scope/build/isolated-wheel checks.
The v16 fork repairs author-label loss and randomized extension-tag ordering;
its full suite passes 137 tests without failures or skips and admits all 43 native
accelerators. The `local-fork` image remains historical evidence and is no longer the evaluation default.

The v10 fork repairs generated dangling shift metadata references and validation
of NEF-derived molecular tables without redundant Seq_ID. Its full suite passes
135 tests with no skips and admits all 43 native accelerators. The v10 results remain retained. Evaluation previously passed 277 tests with no skips,
architecture/scope/build gates and 73% coverage; isolated wheels build identical
core packets and qualify the retained native evidence.

The last full official campaign remains v9: 52 conversions completed (seven
native OK, 37 warnings, eight errors), and 14 blocked. There were no runtime or
report-analysis failures and no native outcome changes from hash-identical v8
inputs. All 50 separate shift inputs pass bounded 13-field accounting.

The [per-packet v9 review](docs/CORPUS_QUALIFICATION_V9.md) records all 66 verdicts:
38 failed, 28 unverified, zero fully qualified. All 38 failed source audits have
coordinate/restraint conflicts; one also contains intentionally malformed XML.
Unsupported CNS/XPLOR selections now remain unverified instead of being mislabeled
as invalid source syntax, explaining the change from 43 failed / 23 unverified.
That audit correction does not repair input bytes or close scientific gaps.

Source checks now expose geometric contradictions and unsupported dialects.
The current geometry remains an atom-inventory control. AMBER/GROMACS/CHARMM
mapping prerequisites, PIPP peak-reader support and selected dialects stay
blocked. Full dictionary, original-program, ambiguity and physical qualification
remain open. Source/output subset matches never substitute for those properties.

[PDBJ-0001](docs/findings/PDBJ-0001-atom-chem-shift-missing.md) retains its historical
input hash and artifact-access limits. A malformed modern source fixture is now
confirmed; the failed hosted session is still not proven to be a converter bug.
No new hosted submissions have been performed.

Repository consolidation and historical recovery evidence remain documented in
[REPOSITORY_CONSOLIDATION.md](docs/REPOSITORY_CONSOLIDATION.md). Current local run
artifacts are under analysis/qualification-20261030-v9-full/; matched-source
evidence is under analysis/baseline-2mtx-stage1/. Historical snapshots remain
separate.


Stage 1 now has an offline matched 2MTX/BMRB 25190 candidate, immutable source
preparation and independent bounded correspondence/BIOSYM geometry tools.
All 134 shifts have explicit atom correspondence (133 exact names, one archived
terminal-H alias); 162 archived naming-map coordinates agree. Of 143 BIOSYM
records, 86 support exact-atom measurements: 49 within bounds and 37 violations.
The other 57 remain unverified. Full producer semantics and fidelity remain open;
the official scientific positives have not been replaced.

Final-phase inspection exposed an additional nullable-output-statistics schema
mismatch, now repaired in the fork and backend. Backend validation retains both
initial-input and final-output diagnostics with repeated-item deduplication;
otherwise rejected input could disappear from the final report. The full backend
gates pass. Intermediate final-only campaigns remain separate from the new
multiphase campaign; retained-report reanalysis is not fresh native acceptance.

Packet checks now fail for incomplete, unchecked, non-submittable or empty
selections. Both installed wheels pass the isolated official-build and selected
client dry-run check with the correct evaluation repository root.

Seven explicit upload-route packets are assembled in
[source-packets/2026-11-05/packets](source-packets/2026-11-05/packets/README.md):
header-table, PONDEROSA and save peaks; other-text restraints; ARIA, PIPP and
NMRView shifts. ARIA XML and save peaks are authorized documented derivatives.
Six routes await hosted execution; PONDEROSA retains its existing review pair.
All remain scientifically not reviewed.
