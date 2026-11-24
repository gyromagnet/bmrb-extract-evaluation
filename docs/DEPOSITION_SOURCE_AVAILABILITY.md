# Public availability of original deposition source files

The wwPDB publishes released structural models and related experimental information, including NMR restraints and chemical shifts. Its archive documents NEF, NMR-STAR and **native refinement-program formats** for NMR data. The RCSB download service also exposes legacy `<pdb-id>.mr.gz` NMR restraint files for entries where present.

**This does not establish that every original OneDep upload can be downloaded byte-for-byte.** Native-format archive content may be historical, annotated, combined, transformed or incomplete relative to the submitter's individual files; entry coverage varies. Public PDB coordinate files, NMR-STAR/NEF, original native restraint text, BMRB entry files and unpublished/session-only uploads are distinct provenance classes.

## Primary public references

- [wwPDB PDB Archive Downloads](https://www.wwpdb.org/ftp/pdb-ftp-sites) — official download layout; native NMR refinement-program formats and unified data.
- [RCSB PDB File Download Services](https://www.rcsb.org/docs/programmatic-access/file-download-services) — file types and examples, including `.mr.gz` NMR restraints.
- [wwPDB Processing Procedures and Policies](https://www.wwpdb.org/documentation/policy) — deposited experimental data and release/biocuration rules.
- [wwPDB Deposition FAQ](https://www.wwpdb.org/deposition/faq) — OneDep input requirements and session handling.
- [wwPDB NMR remediation](https://www.wwpdb.org/documentation/remediation) — standardized NMR-STAR/NEF material and relevant historical transformations.
- [RCSB note on restraint file versions](https://www.rcsb.org/news/5764422099cccf72e74ca271) — Version 1 original-format restraints versus Version 2 harmonized files.

## Implications for scientific evaluation

For each candidate study, search the relevant PDB/BMRB accession's public experimental-data holdings and any native-format restraint files before reconstructing inputs from normalized output. Record exact URL, retrieval date, archive version, byte hash, embedded file boundaries, original program/dialect, coordinate correspondence and chain/residue/atom mapping. Classify the result as a publicly archived native file unless independent provenance proves it is the original submitted upload.

Archived `.mr.gz` material is especially valuable for reader tests, but it cannot by itself establish that the original OneDep packet contained every required coordinate, chemical-shift, peak, topology or parameter file. Some original files and session artifacts may be unavailable publicly. Do not silently synthesize missing companions or label normalized NMR-STAR reconstructions as native originals.

The [source records](../supporting-records/) distinguish original bytes, derived views, assumptions and evidence limitations. The [scientific qualification plan](../PLAN.md) requires independently verified matched bundles before a positive control counts toward scientific coverage.

The executable public archive-pair investigation and its limitations are described in [wwPDB reviewed-restraint archive pairs](WWPDB_REVIEW_PAIRS.md).
