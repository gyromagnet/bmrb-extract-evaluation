# Real-file scientific review packets

This directory intentionally versions the selected, credential-checked PDBj
input/output pairs requested for coworker manual scientific review. Private
execution state, session maps, HARs and request traces remain outside Git.

The [2026-11-05 packet set](pdbj-2026-11-05/README.md) contains fifteen downloaded pairs:

| Case | Input coverage | PDBj conversion |
| --- | --- | --- |
| 6R28 | mmCIF coordinates and unified NMR-STAR | 8000223 |
| 2MTX / BMRB 25190 | mmCIF, STAR shifts and BIOSYM restraints | 8000224 |
| 2L9R / BMRB 17484 | mmCIF, derived shift view and explicit CNS Hbond subset | 8000225 |
| 1PQX | PDB coordinates and NEF 1.1; observed data-loss example | 8000226 |
| 7UV4 / BMRB 31016 | mmCIF, STAR shifts, XPLOR restraints and NMRVIEW peaks | 8000230 |
| 7UV4 / BMRB 31016 | mmCIF, STAR shifts, XPLOR restraints and PONDEROSA peaks | 8000231 |
| 6SVC / BMRB 34432 | mmCIF, STAR shifts, CYANA restraints and position-only SPARKY-save derivative | 8000233 |
| 6QBZ / BMRB 27085 | mmCIF, STAR shifts and unrecognized DANGLE restraints | 8000232 |
| 2BUG / BMRB 6696 | mmCIF, STAR shifts and native ARIA restraints | 8000240 |
| 2N7H / BMRB 25334 | mmCIF, STAR shifts and native ARIA XML restraints | 8000241 |
| 6BJF / BMRB 30371 | mmCIF, STAR shifts and CYANA NOA | 8000243 |
| 6SVC / BMRB 34432 | mmCIF, STAR shifts, CYANA restraints, XEASY peaks and PROT topology | 8000245 |
| 5NIQ / BMRB 34119 | mmCIF, STAR shifts and 311-row SYBYL subset | 8000257 |
| 6SVC / BMRB 34432 | mmCIF, STAR shifts, CYANA restraints and SPARKY peaks with original volumes | 8000252 |
| 1D3Z / BMRB 5387 | mmCIF, STAR shifts and native DYNAMO NOEs | 8000258 |

Start with the set README, case READMEs and validation reports. Record conclusions
in the supplied review worksheet. All scientific verdicts start as `not_reviewed`.
The NEF and DANGLE cases document conversion failures. 15 blocked attempts are filed separately. See the [35 requested upload routes](pdbj-2026-11-05/requested-route-coverage.md)
for downloaded, failed, prepared and specimen-only coverage.

Inputs, outputs, source/extraction provenance, original download ZIPs and findings
are preserved byte-for-byte from the curated handoff. Historical `analysis/`
paths in manifests identify original evidence locations; review files are now
available under each case's `inputs/` and `outputs/`, with supporting records in `work/` or the original reference directories.
The monolithic distribution ZIP is not duplicated here.

Verify all packet files from the set directory:

```sh
cd review-packets/pdbj-2026-11-05
shasum -a 256 -c checksums.sha256
```

[Frontend acquisition coverage](pdbj-2026-11-05/format-acquisition-matrix.csv)
records remaining gaps and separates specimen availability, completed runs,
and scientific review.
