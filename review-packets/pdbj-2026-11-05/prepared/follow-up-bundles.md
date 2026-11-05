# Study-backed follow-up bundles

Fourteen prepared bundles cover the 15 remaining requested selectors. Every
case carries exact inputs and the proposed workflow. The `work/` directories
hold hashes, source retrieval records, archive byte ranges, selected source
rows, atom maps, and local grammar evidence where applicable.

- Native CCPN, bare, and NMRPipe peak tables were recovered from 6NOM, 8EP5,
  and 8SG2. Deposited residue numbers and identities match across all 47, 15,
  and 188 residues respectively. The recorded STAR fields were decoded as
  UTF-8 without rewriting the text. Restraint payloads are exact archive
  byte slices.
- The 6SVC bare table preserves all 1,411 original positions, volumes, and
  assignment labels with a new header and peak IDs. The 6NOM ARIA XML
  preserves two-dimensional positions and volumes from the deposited CCPN
  table. Original assignments remain in the reference table. The 5LG9
  restraint companion remains unavailable.
- The AMBER, GROMACS, PDB topology, and Rosetta variants derive from 263
  complete single-pair 6NOM restraints. The exact lower and upper bounds
  are retained. Format-specific force and transition parameters are listed
  separately from the scientific limits. The 715-atom topologies were
  generated from deposited model 1 using OpenMM and ParmEd, with atom order
  verified after reload. They are derivatives.
- Five native shift encodings are tested using subsets of the same deposited
  6NOM backbone data and the same OneDep coordinates and restraints. The
  XEASY subset includes only rows with supplied uncertainties. The NMRView
  encoding is a format probe. Original PIPP peaks remain unavailable and
  the shared peak selector is exercised by native NMRPipe data.

The new cases are unexecuted. Local file, topology, syntax, and submission
structure checks do not establish hosted acceptance or scientific fidelity.
Earlier failures and the original specimens remain available for comparison.

| Upload code | Prepared follow-up |
| --- | --- |
| `nm-res-amb` | [6nom-study-amber](6nom-study-amber/README.md), [6nom-study-pdb-topology](6nom-study-pdb-topology/README.md) |
| `nm-aux-amb` | [6nom-study-amber](6nom-study-amber/README.md) |
| `nm-shi-ari` | [6nom-aria-shifts](6nom-aria-shifts/README.md) |
| `nm-pea-ari` | [6nom-aria-spectrum-derivative](6nom-aria-spectrum-derivative/README.md) |
| `nm-pea-ccp` | [6nom-native-ccpn](6nom-native-ccpn/README.md) |
| `nm-pea-bar` | [6svc-bare-volume-derivative](6svc-bare-volume-derivative/README.md), [8ep5-native-bare-peaks](8ep5-native-bare-peaks/README.md) |
| `nm-res-gro` | [6nom-study-gromacs](6nom-study-gromacs/README.md) |
| `nm-aux-gro` | [6nom-study-gromacs](6nom-study-gromacs/README.md) |
| `nm-shi-npi` | [6nom-nmrpipe-shifts](6nom-nmrpipe-shifts/README.md) |
| `nm-pea-pip` | [8sg2-native-nmrpipe-peaks](8sg2-native-nmrpipe-peaks/README.md) |
| `nm-shi-vie` | [6nom-nmrview-shifts](6nom-nmrview-shifts/README.md) |
| `nm-aux-pdb` | [6nom-study-pdb-topology](6nom-study-pdb-topology/README.md) |
| `nm-shi-pip` | [6nom-pipp-shifts](6nom-pipp-shifts/README.md) |
| `nm-res-ros` | [6nom-study-rosetta](6nom-study-rosetta/README.md) |
| `nm-shi-xea` | [6nom-xeasy-shifts](6nom-xeasy-shifts/README.md) |
