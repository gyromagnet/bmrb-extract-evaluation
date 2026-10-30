# Matched CNS hydrogen-bond baseline

This baseline connects original PDB 2L9R coordinates, BMRB 17484 shifts and a
38-record direct hydrogen-bond excerpt from the matching public restraint
archive. It is a bounded source/preservation control, not a complete positive
deposition. The official 66-packet corpus and its previous verdicts are unchanged.

## Reproduce the independent source audit

From the evaluation repository, choose a fresh output directory:

```sh
just matched-cns --source test_files/matched/2l9r --out analysis/2l9r-source-new
```

This verifies source hashes and gzip identity, retains the complete originals,
checks reciprocal accession links and 69-residue molecular identity, and builds
`matched-2l9r-hbonds/packet.json`. The shift-only derivative excludes precisely
two RDC frames (91 observations) and their declaration; all remaining 31 frames'
scalar and loop facts are compared against the original. All 806 shifts resolve
in every one of the 20 models. Ambiguity codes remain 580 code 1 / 226 code 2;
matching these declared assignments does not establish stereospecific correctness.

The restraint excerpt is exactly lines 1856–1893. Each record has singleton O–HN
or O–N selections. CNS HN is mapped to coordinate H. The independent checker
uses target-minus and target-plus bounds, in Å, retaining every original limit.
The [Xplor-NIH distance-restraint documentation](https://nmr.cit.nih.gov/xplor-nih/xplorMan/node389.html)
describes the selection/three-real syntax and HN naming; the full potential must
still be specified separately before claiming equivalent structure calculations.

Across 38 pairs × 20 models, all 760 distances are retained in `source-audit.json`.
There are 129 raw bound violations; the maximum is 0.11913218255495117 Å.
Three lie between 0.1 and 0.2 Å; none exceed 0.2 Å. These are descriptive bins,
not a newly selected pass tolerance. The
[wwPDB restraint-validation methodology](https://pmc.ncbi.nlm.nih.gov/articles/PMC11162339/)
reports violations from 0.1 Å and distinguishes small, medium and large bins.
This audit also retains the 126 smaller raw violations. No bounds were widened.

## Run the packet locally

The independently tested converter image is selected explicitly:

```sh
BMRB_EXTRACT_BMRB_UTILS_NMR_IMAGE=bmrb-extract/utils-nmr:qualification-20261030-v16 \
just evidence \
  --file coordinates:co-cif=analysis/2l9r-source-new/matched-2l9r-hbonds/files/00_2l9r.cif \
  --file chemical_shifts:nm-shi=analysis/2l9r-source-new/matched-2l9r-hbonds/files/01_shift-view.str \
  --file restraints:nm-res-cns=analysis/2l9r-source-new/matched-2l9r-hbonds/files/02_hbonds.tbl \
  --target onedep --out analysis/2l9r-native-new --instances bmrb_local
```

Run the same command again to retain a second distinct attempt. The final
campaign is `analysis/2l9r-cns-hbond-v16/`. Its attempts
`14f7b179-9b01-441e-82c8-0248291e591b` and
`21b76633-3e0b-4868-b9ad-a17abdae1f34` use image
`sha256:37ab33fc09be9b55d7c5bffa698e6132439aaf67e3c91dc9404c07d2adc035eb`.
All recorded artifact hashes and input hashes were checked. Both attempts pass
all three independent preservation comparisons and produce byte-identical outputs.
The STAR SHA-256 is
`f5f17ce124ee759dd2c75c595e76d93a7a2bd303965dca4208b217420d0abcc1`;
the coordinate SHA-256 equals the original source identity. The retained
`independent-review.json` records these checks and keeps warning-free and
full-deposition qualification false. Earlier exploratory v10–v15 attempts are
separate evidence and must not be mixed into a same-environment repeat.

To compare a particular retained output independently, use another fresh output
directory and the actual STAR/CIF paths printed by its ledger:

```sh
just matched-cns --source test_files/matched/2l9r --out analysis/2l9r-compare-new \
  --result-star /absolute/path/to/attempt/output/C_8000001_nmr-data.str \
  --result-cif /absolute/path/to/attempt/output/C_8000001_model.cif
```

`preservation.json` checks all supplied shift fields with a molecular-key bijection,
records source/output row IDs, permits filling only the uniquely established
missing chain A, and accounts for absent all-dot nullable columns. It checks all
38 pair identities, CNS HN provenance, targets, lower/upper bounds and unit weights,
and all 23,780 atom_site records including every model, occupancy and B factor.
This supplied-artifact comparison explicitly does not attest native execution;
that evidence is retained separately in `runs.jsonl` and the native artifacts.

## Converter repair and warning dispositions

The original converter discarded 58 supplied methyl author atom labels during
canonical atom/chain reconstruction. v16 preserves them for unchanged,
unexpanded observations, including their Original_PDB naming provenance;
annotation and actual remapping keep their existing rules. The real workflow
regression uses the repository's existing matched 2L9R input. Repeat checks also
exposed PyNMRSTAR's randomized ordering of tags absent from its schema; a local
schema copy now gives those tags stable lexical order without altering the shared
dictionary or loop values. No experimental
shift values, ambiguity codes, restraint bounds or coordinates were changed.

Native conversion retains three warning records per phase (five after cross-phase
aggregation). Their dispositions are deliberately separate from record preservation:

- Missing NOE/ROE distance restraints: expected for this explicitly named
  hydrogen-bond excerpt. It prevents claiming completeness of the original
  deposition; the parent archive remains available for the next profile.
- LEU19 HD13 = −0.28 ppm: this is the original supplied value, preserved unchanged.
  The converter reports nearby TRP51 aromatic geometry, which is consistent with
  a possible shielding explanation. Experimental correctness remains unverified;
  proximity alone does not prove the explanation.
- LEU64: the source CD1/CD2 shifts (25.325 / 23.254 ppm) do not support the
  converter's coordinate rotamer inference conclusively. Preserve the values
  and flag the conformational uncertainty; no stereospecific reassignment is
  justified by this test.

Full parent CNS force/averaging semantics, remaining NOE/torsion/RDC categories,
full dictionary conformance and the experimental correctness of every assignment
remain open. The strict warning-free explicit-shift qualification gate is unchanged.
No full-deposition or whole-corpus qualification is issued here.

The final fork passes `just fix`, all 43 compiled parser checks and 137 full-suite
tests with no failures or skips (249.003 seconds). Its v16 image is active as
`local-fork`.

Evaluation validation passes 297 tests with no skips, 74% coverage, architecture,
scope and package-build checks. The isolated wheel check also prepares this
matched source profile outside either source checkout.

The CYANA demonstration archives were considered but excluded: their README
restricts the example data to CYANA use without written permission. No executable
or example data from that package are part of this baseline.
