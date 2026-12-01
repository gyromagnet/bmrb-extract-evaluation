# Source acquisition and limitations

This record summarizes source evidence and unresolved provenance questions for the 26 hosted BMRB-Extract cases. It describes acquisition findings, not local scientific validation results.

## Source evidence

| Source | Established evidence | Remaining limitation |
| --- | --- | --- |
| [5JYT / BMRB 30091](cases/pipp-30091/README.md) | Deposited STAR, CIF and MR; two PIPP 3D tables extracted from exact STAR byte ranges. All 1,324 shifts map to the 106-residue KaiB construct. | Native PIPP atom groups and reader behavior are unverified. |
| [5JYV / BMRB 30093](cases/pipp-30093/README.md) | Deposited STAR, CIF and MR; eight PIPP tables, including 4D spectra. All 2,637 shifts map to 223 residues. CikA PIPP 1–117 corresponds to chain A author 613–729; the deposited KaiB offset maps PIPP 201–306 to chain B author 1–106. | Some spectrum-specific sample, isotope, chain and atom assignments remain unresolved. |
| [5LG9 / BMRB 34022](cases/aria-peaks-5lg9/README.md) | Native nitrogen-edited ARIA XML matches its decompressed archive range; CIF and STAR match staged files; 1,925 shifts agree. | Carbon-edited XML is damaged; no usable same-study restraint table is present; unified STAR download returned HTTP 404. |
| 2BUG, 2N7H, 6SVC | Archived ARIA text/XML and CYANA UPL match exact decompressed source ranges. The 6SVC archive also contains ACO, LOL and CCO files. | Additional restraint semantics and some author nomenclature mappings remain unqualified. |
| 6YEG / BMRB 27468 | Native TALOS-N 4.21 prediction table, MR, CIF and STAR were recovered. The TALOS sequence matches 185 BMRB positions; the coordinate sequence has 180 positions, lacking GMPET near the N-terminus. | The `chemicalshifts` precursor is unverified. Author-number matching resolves 655 of 963 shifts; 308 hydrogen names remain unmatched. |
| [1P7F PALES lead](cases/pales-unmatched/README.md) | Depositor archive contains measured GB3 RDCs in five alignment media. | Not a verified native PALES input or same-study shift/PALES bundle. |

An NIH PALES 2.1 example provides `dc_1IGD.tab` and `1IGD_H_s.pdb`. Under its documented +5 residue offset, 38 of 41 RDC rows match; LEU7, GLU19 and ALA24 do not. The 56-residue declared sequence has six mismatches with the 55-residue reference in the aligned span. This was an excluded acquisition lead, not a matched positive control. [Distribution reference](https://spin.niddk.nih.gov/bax/software/PALES/index.html).

| NIH PALES file | SHA-256 |
| --- | --- |
| `pales.linux.tar.Z` | `f7e3ee17a00c1b085d727dab6b9fe951eb6aba2bfb638135667b1208a74b2cb3` |
| `pales/linux/dc_1IGD.tab` | `ce1f5938c7d9151584b8a25b9350c1853a2d740fd90590f4cacc1e83da8b0b80` |
| `pales/linux/1IGD_H_s.pdb` | `651d83566a0f949ad0b240bbfdfdc0ad758bb9cc574592bdcd4e41980dc723c6` |

## Unresolved provenance and interpretation

| Format | Evidence and limitation |
| --- | --- |
| [AMBER](cases/amber-6nom/README.md) / [GROMACS](cases/gromacs-6nom/README.md) | The 6NOM derivatives share 263 indexed intervals and 715 matching index/name entries; one topology atom name lacks a literal coordinate match. Original parameterized atom order, topology/includes, force functions and averaging semantics remain unverified. The 2HOU and 1C05 leads also lack complete producer input context. |
| ROSETTA | The 6VLJ archive lists `ProcA28_noe.tbl`, and its remediated STAR identifies XPLOR-NIH/CNS restraints. The local `6VLJ.cst` specimen has no established depositor origin. [Archive record](https://doi.org/10.2210/pdb6vlj/pdb) |
| [TALOS 1D3Z](cases/talos-1d3z/README.md) | The TALOS+ 3.80F1 prediction table references `../1d3z.talos`; the exact precursor and refinement use remain unestablished. |
| [SYBYL](cases/sybyl-5niq/README.md) | Literal atom matching selected 311 of 455 source records; 144 omissions, prime-marked atom names, two unmatched shift atoms and a sequence mismatch remain unresolved. |
| [NMRPipe 8SG2](cases/nmrpipe-8sg2/README.md) | The 375-row native peak table passes the historical header/record check. Earlier PDBj conversion 8000273 reported 2,910 parsed CYANA restraints and five unparsed records without identifying their source rows. |
| XPLOR-NIH, ARIA, BIOSYM, DYNAMO, NOA | Source-specific wildcard, pseudoatom, chain, atom-name, ambiguity and contribution-group semantics remain incompletely qualified. The 6SVC UPL uses author residue numbers; XEASY uses label indices. |
| [SPARKY](cases/sparky-6svc/README.md) | The SPARKY list is a transformed representation with ARTINA-derived volumes; the SPARKY ornament fixture retains positions only. Neither establishes a native producer export. |

## Corpus boundaries

The staged source archive and historical hosted outputs remain available. The current XPLOR-only and CYANA-only submissions omit unrelated or duplicated peak/PROT companions; CCPN and NMRPipe companion restraints have explicit restraint roles. Shift-only STAR views omit selected peak saveframes without changing the retained shift bytes or metadata. Unified STAR and NEF submissions contain coordinates and one unified input.

The `analysis/review-coverage-20261105/Unbound.xlsx` workbook contains shift worksheets, not original OneDep format-usage statistics. The [format tallies](../../../examples/format-coverage-plan.csv) are provisional; sampling period, population, duplicates and joint counts are unverified. [Corpus scope](../../../docs/CORPUS_SCOPE.md).
