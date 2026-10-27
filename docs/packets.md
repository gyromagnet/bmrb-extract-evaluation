# Official packet set and optional stress suite

The default builder now selects the official scope. Use `just corpus-build` for
66 current candidates and `just corpus-audit` for missing/blocked obligations.
The original 144-packet matrix below is retained as the explicit stress suite:
`just corpus-stress-build`. For historical output directories use --suite stress
when invoking check/run. See CORPUS_SCOPE.md for the canonical requirements.

## What is implemented

This package builds an offline, immutable-by-checksum set of candidate NMR Extract submissions from **your own** `bmrb-extract-evaluation/test_files` checkout and from already downloaded original-source packets in `bmrb_extract_backend/analysis/submission-packets`.

The generated suite includes:

- One format-isolated OneDep packet for each of the **12 named restraint categories**, with a coordinate model and chemical shift data.
- One format-isolated OneDep packet for each of the **8 named peak-list categories**, with an additional CNS restraint file to satisfy the OneDep requirement.
- The full **12 × 8 = 96** restraint/peak pair matrix, using the same synthetic coordinate/shift reference.
- Explicit peak reader-selector variants (8), multiple-restraint and multiple-peak stress cases (12), and three dialect variants (ARIA XML documented form, DYNAMO documented table form, SPARKY ornament).
- BMRB-only NMR-STAR and NEF workflows, and a synthetic NEF OneDep workflow.
- Two negative/ambiguous-format diagnostic cases. Historical `Unknown` is **not** counted as a distinct positive format.
- Preservation and reuse of prior provenance-linked archive downloads, and candidate 6R28/8ONU separate, unified, BMRB-only and replacement-chemical-shift packets when their files exist.
- Hashes and provenance for every source file, a machine-readable `suite.json`, a `packets.jsonl` ledger, `checksums.sha256`, a scraped-source provenance inventory, a named-format source coverage inventory, and one `packet.json` per packet.

The synthetic reference consists of explicitly labeled A1–A31 and B1–B3 residues. Its 340 model atom identifiers and 191 assignments are checked for consistent names and residue identities. Specific synthetic shifts agree with the A12/A24 assignments and peak positions in the curated example fixtures. **The model is not experimentally refined or geometrically validated.** Native source data is kept byte-for-byte; it is not silently altered to make inconsistent inputs appear valid.


## Commands

Run from the evaluation checkout after `uv sync --locked`:

```sh
just collect-packets --evaluation-root . --out analysis/submission-packets --only 1VII
just packets build --evaluation-root . --collected analysis/submission-packets --out analysis/nmr-packets
just packets check --out analysis/nmr-packets --only restraint-cyana
just packets run --out analysis/nmr-packets --only restraint-cyana --instances pdbj_local
```

Collection may download original sources. Building is offline and checks source
hashes. Execution verifies packet input hashes and sizes before starting the
client. The collector retains the `1VII_evaluation.cif` collision repair.
No manual copying of scripts into the backend is needed.

A process exit status is separate from native validation and scientific
comparison. Hosted submissions remain opt-in and require explicit authorization.

## Validation levels

1. **Self-contained:** all referenced bytes copied into the packet directory.
2. **Static reference check:** the generated model and shift assignment keys agree; the selected fixture contains expected signature markers.
3. **Backend client dry-run:** upload roles and codes accepted by `bmrb_extract_evaluation.corpus_submission`.
4. **Local conversion:** real parser/converter executes and produces artifacts.
5. **Two hosted conversions:** same exact hash manifest submitted independently.
6. **Scientific comparison:** normalized sequences, atom assignments, peaks, restraints and coordinate correspondence checked against both local and hosted outputs.

The consolidation acceptance built 144 packets against the real corpus and
verified parity with the original builder. Installed-wheel construction and a
selected client dry-run passed. One BMRB-local chemical-shift packet completed;
its four rows were preserved within the independent checker's 12-field scope.
This does not qualify every packet, the restraint/peak matrix, coordinate
geometry, full deposition validity, or either hosted instance.

## Known limitations to resolve before scientific sign-off

- Amber and GROMACS numeric atom indices need topologies mapping them to the same atoms in the coordinate model. This remains unresolved for the synthetic controls.
- PIPP shares the backend's peak upload code (`nm-pea-pip`) with NMRPIPE, so the reader identity must be checked separately.
- PALES and TALOS both map to `nm-res-dyn` in the currently inspected backend; this is a parser-selection question, not proof of support.
- The underlying positive fixtures were designed as parser smoke inputs and are not necessarily genuine experimental files; documentation-derived ARIA/DYNAMO alternatives have been added.
- The generated coordinate geometry is not an NMR structure; physical restraint satisfaction is not verified.
- Provenance-linked archive packets do not automatically become valid OneDep inputs. In particular, 6R28/8ONU `.mr` files can contain archival wrappers, and NMR-STAR entries may not be suitable as separate chemical-shift uploads without extraction.
- Original-source experimental relationships are retained and documented, but not all formats currently have a fully recovered, validated original deposition counterpart. Consult `real-source-format-coverage.json` after running on your evaluation checkout.
- The `Unknown` historical categories need sampling/classification from real uploaded files, not creation of a fictitious new parser grammar.
- Remote submissions must be done sparingly until the one-packet pilot passes. This script has no GitHub Actions dependency.
