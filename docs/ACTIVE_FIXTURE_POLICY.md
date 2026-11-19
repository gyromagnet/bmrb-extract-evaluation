# Active scientific fixtures

The active fixture corpus contains independently sourced material, constructed positive and negative controls, and original-source matched studies. Small source fixtures remain local because format coverage, negative controls, and independent scientific correspondence depend on exact bytes.

| Collection | Recorded status and role | Expected consumers |
| --- | --- | --- |
| `test_files/scraped/` | 62 collected scientific candidates, including qualified source identity and explicitly unverified origins; tracked by `manifest.tsv` and `sources.tsv` | Source inventory, reader coverage evaluation and candidate packet selection |
| `test_files/synthetic/positive/` | 56 constructed/derived cases; `valid-shaped` and `unqualified-candidate` are not scientific pass declarations | Official packet assembler, isolated parser controls and selected positive reader investigations |
| `test_files/synthetic/negative/` | 16 malformed, ambiguous or retained rejected inputs | Negative reader, validation and diagnostics checks |
| `test_files/matched/` | Original paired 2L9R and 2MTX scientific baselines and their source evidence | Matched-source and independent preservation/geometry qualification |
| `test_files/qualification/shifts/` | Independently bounded STAR/NEF shift controls | Scientific shift contracts and regression reproductions |

The scraper source manifest records upstream paths/commits, source blob SHA-1, local target blob SHA-1, and source confidence. The synthetic manifests record input purpose, format, expected handling and provenance. [Official obligations](../coverage/scope-v1.toml) and [the packaged catalog](../src/bmrb_extract_evaluation/data/official-cases.json) decide which candidates contribute to the current test denominator. **A candidate appearing in a manifest is not evidence that its converter behavior or scientific semantics is qualified.**

## Known integrity gaps

The current local Git blobs for `peaks/topspin/coffee_peaklist.xml`, `peaks/xwinnmr/erythromycin_peak.txt`, and `restraints/saxs/ALDH7A1SAXS.dat` differ from their recorded source hashes. Their active manifest entries are explicitly classified `byte-identity-drift-unresolved`; their original source identities remain recorded. Independent acquisition or explanation of the drift is needed before restoring any byte-exact claim.

Offline fixture integrity checks run with the normal test suite. Decisions to remove a particular scientific candidate require its scope obligation and actual consumers to be identified; a missing direct unit test alone does not establish that it is unnecessary.
