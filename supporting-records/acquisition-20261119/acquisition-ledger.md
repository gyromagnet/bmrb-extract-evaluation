# Acquisition ledger, 2026-11-19

**Acquisition only**. No API session, upload or conversion was initiated at either public service in this work.

## Native PIPP

Searches included exact 2LKL PCK filenames, original NMR Restraints Grid block 529126, web/article supplements, and indexed GitHub code. The 2LKL archive only provides an XPLOR-derived summary identifying n15noesy.PCK (638 NOEs), not the original file bytes.
BMRB30091/PDB5JYT spectral_peak_list_2.Text_data is a genuine original experimental XIPP/PIPP-format native table with heading c13noesy_v25.PCK, dimensional axis descriptors, peak identifiers, intensities, and assignments. BMRB30093/PDB5JYV saveframe 2 likewise contains n15noesy_v8.PCK. The latter lists CikA local peak residue numbers with explicit +612 sequence offset; 5JYV has two entities. See external-leads.csv.
Neither full STAR parent nor PIPP table was retrievable into this execution container. Confirm full source and coordinate/restrain correspondence before submission; do not extract from web snippets.

## TALOS and PALES

Inspected test_files/scraped/restraints/talos/1d3z_pred.tab directly: TALOS+ version 3.80F1, first residue 1, full 76-aa ubiquitin sequence, PHI/PSI/DPHI/DPSI/S2/CLASS fields. Pair only provisionally with 1D3Z/BMRB5387; the precursor ../1d3z.talos is missing and no proof exists that these predictions were used in refinement.
Inspected test_files/scraped/restraints/pales/ubiquitin_rdc.tbl directly: the stated ubiquitin sequence has positions 5-7 VAL LYS THR but the measured coupling rows state residues 5-7 GLU ALA ASP. Internal construct contradiction, cannot use as a matched ubiquitin RDC packet. asyn_PALES.in explicitly refers to alpha-synuclein; keep as a separate syntax specimen. Historical PALES 1IGD is a reference GB3 structure in the literature, not by itself a deposited matched shift/RDC set. Check experimental 1P7F MR before assigning a matching coordinate set.

## NMRPipe, ARIA, AMBER, GROMACS and SYBYL

8SG2/BMRB31080: the original native NMRPipe table was extracted from spectral_peak_list_2.Text_data, 375 tuples recovered in prior hosted output and zero local syntax errors; five unparseable companion restraints make the original manual review weak. Retain the old case as regression.
5LG9/BMRB34022: original archived nnoesy_xpk.xml extracted unchanged from gzip-decompressed 5lg9.mr.gz byte range [1922,730936), 729014 bytes. A second cnoesy XML was problematic/truncated. Previous packet lacks required restraints and PDB and shift constructs differ by one residue. 6NOM ARIA XML derivative retains 1153 positions and volumes, loses source assignments/uncertainties: useful syntax control only.
6NOM AMBER and GROMACS both encode experimental XPLOR-family restraints in generated parameterized topology with 715 atom indices; not original experimental producer topologies. GROMACS conversion rounded input restraint bounds to integer Angstroms (263 pairs). Keep precision-loss case and obtain depositor's topology/includes to assert native matching.
5NIQ native SYBYL original has 455 lines, of which 311 selected literal lines map to current atom names; 144 excluded. Original parent in sybyl-5niq/parents/. A complete native table must retain the others and reconcile GLU1 prime naming.
7UV4 NMRView and PONDEROSA extracted from BMRB31016 source STAR. That complete STAR also contains the peaks in its own spectral loops: explicit upload overlaps the same observations and can duplicate them. Retain full parent, plan shift-only STAR derivative only with exact transformation and retained source.
Unified 1PQX NEF prior output lost its 954 shift, 1544 distance and 178 torsion records; 6R28 unified NMR-STAR paired positive case retained. Do not treat conversion completion as scientific preservation.

## Sources not acquired

Full PIPP BMRB30091 and BMRB30093 NMR-STAR input, native extracted Text_data, same-study MR restraint archives, original 5LG9 MR parent, original depositor AMBER/GROMACS topology/includes, clean alternate NMRPipe packet, native complete SYBYL producer table, authentic matched experimental PALES RDC, and a proof TALOS prediction table was used in refinement.
The requested source-packets/2026-11-05/README.md was not present in the Git-tracked main revision. Earlier review-packets/pdbj-2026-11-05 evidence remains intact. SHA-256 in the detailed manifest is from the previous source dossier and not newly calculated; unrecorded hashes can be calculated offline using verify_packet_hashes.py.

Source technical reference: https://spin.niddk.nih.gov/bax-apps/NMRPipe/table/ ; https://aria.pasteur.fr/documentation/input-format/version-2.2/spectrum ; https://bmrb.io/bmrb/linking.shtml
