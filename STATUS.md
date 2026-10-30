# Evaluation status

The official scope still contains 137 requirements and 66 packet candidates;
17 selected interactions remain required. Its candidates are **not scientifically
qualified positive depositions**. The [fixture review](docs/FIXTURE_QUALIFICATION.md)
documents producer contracts, repaired inputs and unresolved consistency gaps.

Local qualification repaired nine confirmed defects in the converter fork:
missing experiment-method initialization, the standalone XEASY translator,
empty parent list identities, self-alignment of the wrong sequence and nullable
unknown content in diagnostic reports, discarded translation report paths,
absent optional assembly annotation columns, empty required shift lists, and
unavailable output-statistics metadata rejected by the report schema. The backend schema is synchronized.
Original user edits and seed tools were archived before integration.

The rebased fork's v9 image passed 133 fork tests and admits all 43 native
accelerators. The fresh full v9 corpus campaign selected all 66 candidates:
52 conversions completed (seven native OK, 37 warnings, eight errors), and
14 remain blocked. There were no runtime/report-analysis failures and no native
outcome changes from the hash-identical v8 inputs. All 50 separate shift inputs
pass the bounded 13-field accounting profile. Evaluation passes 235 tests with
no skips, architecture/scope/build gates and 71% coverage.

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
