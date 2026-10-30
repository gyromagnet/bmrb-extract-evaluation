# Matched public-source 2L9R / BMRB 17484 candidate

These are original public deposition bytes, not converter-generated test data.
`sources.json` binds accessions, URLs, sizes and SHA-256 identities. The compressed
restraint archive is retained as well as its exact gzip decompression. Coordinate
and shift entries name each other; their 69-residue sequence and all 806 explicit
shift atom identities agree in all 20 coordinate models.

The parent restraint archive contains several concatenated formats/categories.
It must not be submitted as a homogeneous CNS distance file. The reproducible
`matched-cns` command extracts only its contiguous lines 1856–1893: 38 direct
hydrogen-bond distance records. All other parent records remain outside this
profile, retained in their original archive. It removes the two RDC frames
(91 observations) and their Data_set declaration from the shift upload, checking
that all retained frame scalars and loop values are unchanged. The original
BMRB entry remains intact here.

The selected CNS records use singleton O–HN and O–N selections, distances in Å,
and target/minus/plus numbers. HN maps to this coordinate file's backbone H;
there are no wildcards, pseudoatoms, ensemble averages or ambiguous selections
in this excerpt. Arithmetic lower/upper intervals are measured directly in every
model. The original full force potential, force constants and the remaining
restraint categories are not established by this subset.

Original sources: [PDB 2L9R](https://www.rcsb.org/structure/2L9R),
[BMRB 17484](https://bmrb.io/data_library/summary/index.php?bmrbId=17484).
See [the qualification report](../../../docs/MATCHED_CNS_BASELINE.md) for commands,
warning dispositions and limits. This candidate does not replace the official
66-packet set or certify a complete deposition.
