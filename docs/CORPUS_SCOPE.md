# Test packet corpus scope

The normative scope is [scope-v1.toml](../coverage/scope-v1.toml). It defines
required workflow, reader, interaction and scientific-content coverage. The
current builder does not enforce it yet. Existing packets are retained; this
scope reclassifies their obligations rather than deleting the 96-pair matrix.

## Evidence and limits

The local [historical counts](../examples/format-coverage-plan.csv) total 1,398
restraint records and 300 peak records, including 13 and 8 unknown respectively.
The original collection period, population, unit (files or depositions), and
handling of multiple files per deposition are not established by that CSV.
These are provisional prioritization counts, not independently verified recent
OneDep market shares. No joint restraint/peak frequencies were found in the
sources consulted; products of their marginal percentages are not observed
pair frequencies.

| Format group | Provisional records | Share including unknown |
| --- | ---: | ---: |
| XPLOR-NIH, CYANA, CNS, AMBER restraints | 1,313 / 1,398 | 93.9% |
| XEASY, SPARKY, ARIA, NMRVIEW peaks | 275 / 300 | 91.7% |

The [wwPDB FAQ](https://www.wwpdb.org/deposition/faq) and
[tutorial](https://west.wwpdb.org/deposition/tutorial) require coordinates,
chemical shifts and restraints for a complete NMR structure deposition; peaks
are encouraged. This makes no-peak structure bundles first-class positive cases.
The [2023 wwPDB remediation description](https://www.ebi.ac.uk/pdbe/news/wwpdb-news-nmr-restraint-remediation-conforms-standard-nmr-star-and-nef-format)
prioritizes unified NMR-STAR/NEF, requires matched atoms/sequences and identifies
valid topology or mapping information as necessary for index-dependent formats.
Its supported restraint list includes BIOSYM, CHARMM and ISD, which are missing
from the current 12-label suite. This historical support list is evidence for
reader obligations, not proof of support in every currently installed image.

[CYANA documentation](https://cyana.org/wiki/Tutorials) lists both XEASY and
NMRView peak formats. [ARIA conversion documentation](https://aria.pasteur.fr/documentation/input-format/version-2.2/conversion-xml-file)
accepts several source peak formats and produces its own XML representation;
[ARIA spectra](https://aria.pasteur.fr/documentation/input-format/version-2.1/spectrum)
encode peaks and assignments. Thus producer families are not restricted to
same-name restraint/peak pairs. Workflow compatibility still requires matching
scientific contents; filename or software-name agreement is insufficient.

## Included positive workflows

| Workflow | Required combinations |
| --- | --- |
| OneDep separated | Matched coordinates + shifts + restraints, with and without peaks; topology when required |
| OneDep unified | Coordinates + complete NEF, and coordinates + complete NMR-STAR; each with/without embedded peaks |
| BMRB-only | NEF and NMR-STAR shift inputs without coordinates; include multiple shift lists |
| Replacement shifts | Coordinates + original NMR-STAR + replacement shifts; unchanged and changed-shift controls |
| Coordinate compatibility | PDB and mmCIF on representative controls, not every format pair |

The three unified content requirements are sequence, assignments and restraints;
format-valid syntax alone does not establish a complete deposition. BMRB-only
and replacement cases describe this converter's contracts, not all data that
BMRB deposition systems accept. A missing or inconsistent input is not silently
supplied from an unrelated entry.

## Format and combination selection

1. Require a positive control and targeted negative for every supported reader
   in a pinned capability inventory, regardless of historical frequency. The
   manifest names 14 restraint families after separating the CNS/XPLOR alias
   from grammar coverage and adding BIOSYM, CHARMM and ISD. Eight historically
   counted peak families are the minimum. Other advertised readers, including
   OLIVIA, TopSpin, VNMR and XWINNMR, need individual controls or an explicit
   unsupported disposition. They do not automatically expand the pair matrix.
2. Require the 4 x 4 common-format matrix: XPLOR-NIH/CYANA/CNS/AMBER restraints
   crossed with XEASY/SPARKY/ARIA/NMRVIEW peaks. This is a deliberate interaction
   design informed by marginal counts, not a claim that all 16 are common actual
   workflows. Every positive bundle must have matched contents.
3. Add ARIA restraints + ARIA XML peaks as a required producer-workflow case.
   CYANA + XEASY and CYANA + NMRView already fall inside the 16 cases.
4. Test each remaining peak family against one fixed independently checked CNS
   reference bundle. Test each rare restraint family without optional peaks.
   Additional pairs become required only when a real-source bundle or a specific
   interaction defect justifies them. ROSETTA and ARIA remain reader requirements
   even where not in the common restraint set.
5. Of the existing 96 cross pairs, 17 are required selected interactions and 79
   become optional stress cases. This count describes pair selection only;
   individual reader, no-peak, unified and scientific-content obligations are
   separate and may share a packet. It is not the final corpus packet count.

AMBER remains high priority despite mapping gaps. Its four common-format pairs
remain required-but-blocked until a verified topology/index mapping exists.
Apply the same prerequisite rule to GROMACS and CHARMM reader cases. Do not
reduce the denominator to make incomplete scientific bundles appear complete.
DYNAMO, TALOS and PALES require independent dialect evidence despite shared
upload selectors. NMRPIPE and PIPP selector ambiguity also needs an explicit
control. CNS bytes submitted under XPLOR are an alias test, not a new grammar.

## Scientific breadth without combinatorial expansion

Cover distance, torsion and RDC data; ambiguity; multiple lists; 2D/3D/4D peaks;
protein and nucleic-acid systems; chains and author numbering; modified residues;
and ensemble consistency on representative matched controls. Do not multiply
all of those dimensions by every format/workflow. Include at least one original
experimental bundle per primary workflow, plus original-source examples for
common native reader families. Documentation examples can close an isolated
reader-test gap but cannot satisfy original-source coverage.

## Negative, optional and excluded cases

Missing mandatory contents, wrong selectors, unmapped indices, incompatible
sequences, malformed syntax, inconsistent units/precision, duplicate/conflicting
observations and missingness distinctions are required diagnostic/preservation
cases. Mixed unified plus separate inputs and incomplete replacement inputs are
workflow-rejection tests under the current client contract.

Unknown historical uploads need classification; unknown is not a grammar.
Unrelated-accession mixtures, topology-only, peak-only, coordinate-only and
restraint-only packets do not count as complete positive OneDep submissions.
They can be useful negative or bounded conversion probes. Loading all eight peak
families or all twelve historical restraint labels at once is optional stress,
not a representative required deposition. Raw FID processing, dense-spectrum
reconstruction and arbitrary BMRB experimental data are outside this scope.

## Execution and completeness

Use this sequence: individual readers and complete no-peak workflows; unified
and replacement workflows; the selected interaction pairs; then justified
optional stress. All required cases stay visible as pass, fail, blocked,
not-evaluated or not-applicable. Report input integrity, provenance, scientific
correspondence, native outcome, diagnostics and preservation separately.

Qualify locally first. Three-instance comparison means one explicitly identified
local profile plus the two hosted targets; additional local deployment profiles
are separate configuration checks. Nothing here authorizes hosted submissions.
