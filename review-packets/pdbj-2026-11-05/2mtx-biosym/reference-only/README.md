# 2MTX / BMRB 25190 original-source candidate

These files are an offline, provenance-linked candidate for qualification stage 1.
They are not a scientifically certified positive deposition. `packet.json` binds
source names, sizes, SHA-256 values, declared types and original download URLs.
`references/sources.json` does the same for the complete archival display and
BMRB atom-nomenclature table. Original source bytes are retained unchanged.

The BIOSYM specimen is the existing archival extraction. Compared with the
complete native block in the retained Grid display, its only line differences
are stripped trailing whitespace. It is not claimed byte-identical to the
original deposited upload. The complete display includes a 162-row submitted
hydrogen-name to entry-name map with coordinates.

The original BMRB entry contains 134 shifts, metadata and no restraint loops.
Its supported shifts/metadata view is therefore an identity operation: no rows,
frames or bytes are removed. It must not be confused with a separately generated
combined BMRB/PDB entry that includes processed restraints.

Prepare a fresh candidate (the output packet must not already exist):

```sh
just matched-bundle \
  --collection test_files/matched/2mtx \
  --out analysis/2mtx-candidate \
  --archive-map test_files/matched/2mtx/references/2mtx-original-display.html \
  --archive-map-url 'https://restraintsgrid.bmrb.io/NRG/MRGridServlet?pdb_id=2mtx&program=MR+format&request_type=org_mr_file'
```

Inspect `correspondence.json`: reciprocal accessions, 21 sequence components,
133 exact shift atom names and one archival terminal-H alias. All 162 mapping
coordinates must match within 0.001 angstrom per axis, allowing combined printed
rounding; this tolerance does not relax restraint bounds. The correspondence
report explicitly retains unchecked scientific dimensions.

Independently observe the supported BIOSYM geometry:

```sh
just biosym-geometry \
  --shifts test_files/matched/2mtx/bmr25190_3.str \
  --coordinates test_files/matched/2mtx/2MTX.cif \
  --restraints test_files/matched/2mtx/2MTX_biosym.mr \
  --nomenclature test_files/matched/2mtx/references/bmrb-atom-nomenclature.tbl \
  --report analysis/2mtx-geometry.json
```

This command exits 1 because the bounded profile cannot certify full
qualification. It preserves numeric fields and source line numbers. Wildcard
averaging, chirality, force functions, coordinate chemistry and experimental fit
remain unverified. Bounds and observed violations are never adjusted.

Run only the local conversion, retaining evidence separately:

```sh
DOCKER_DEFAULT_PLATFORM=linux/amd64 just evidence \
  --file coordinates:co-cif=analysis/2mtx-candidate/baseline-2mtx-biosym/files/00_2MTX.cif \
  --file chemical_shifts:nm-shi=analysis/2mtx-candidate/baseline-2mtx-biosym/files/01_bmr25190_3.str \
  --file restraints:nm-res-bio=analysis/2mtx-candidate/baseline-2mtx-biosym/files/02_2MTX_biosym.mr \
  --target onedep --instances bmrb_local --out analysis/2mtx-evidence
```

This candidate is separate from the official test-set index. Compare the input
hashes in its attempt ledger with the prepared packet, then inspect the final
native reports and source/output accounting. Conversion success alone never
qualifies the candidate. No hosted submission is included in these commands.
