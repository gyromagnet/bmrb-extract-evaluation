> Historical acquisition campaign (November 5, 2026). The `review-packets/` tree described here is preserved at `archive/review-evidence-before-cleanup-20261123` and is no longer part of the active checkout. The current reviewer-facing corpus is `scientific-review/`. See [HISTORICAL_EVIDENCE.md](HISTORICAL_EVIDENCE.md).

# Real-source packets for manual scientific review

The November 5 acquisition campaign prioritized exact real inputs and PDBj
outputs for review. Its comparison target was BMRB development, not BMRB
production. Those historical target choices do not describe the later November 19
paired PDBj/BMRB production dossier or current deployment status. The campaign
supplemented the official scope without promoting synthetic fixtures to qualified coverage.

## Packet selection and coverage

| Family | Source set | Current disposition |
| --- | --- | --- |
| BIOSYM | 2MTX / BMRB 25190 | Input/output pair in v2 review bundle |
| CNS hydrogen bonds | 2L9R / BMRB 17484 | Explicit excerpt, complete parents included; v2 review bundle |
| Unified STAR | 6R28 | Original coordinate/unified-STAR pair in v2 review bundle |
| Unified NEF + PDB coordinates | Official NEF corpus, 1PQX | PDBj 8000226 retrieved; output content-loss finding, requires review |
| NMRVIEW peaks + XPLOR restraints | 7UV4 / BMRB 31016 | PDBj 8000230 completed; detailed findings acknowledged for retrieval |
| PONDEROSA peaks + XPLOR restraints | 7UV4 / BMRB 31016 | PDBj 8000231 completed; detailed findings acknowledged for retrieval |
| XEASY peaks, CYANA UPL/ACO, `.prot` | Official CYANA manual-calculation demo | Matching full producer set acquired; modern shift prerequisite unresolved |
| SPARKY peaks | Existing GB1 and Harms lab specimens | Genuine specimens retained; matching full submission context still needed |
| NMRPIPE/PIPP peaks | Existing NMRPipe specimen | Full matched set needed; one selector does not prove both dialects |
| AMBER restraints + topology | 2HOU and official NEF/Amber candidates | Matching topology absent; no unrelated topology substitution |
| ARIA text | 1PQX producer-labelled ARIA `.tbl` | PDBj 8000229 rejected this CNS/XPLOR grammar under native ARIA selector |

The source archive for the CYANA manual calculation contains coordinates,
sequence, shifts, three peak lists, UPL and ACO restraints from the same run.
Its sequence and `.prot` are byte-identical to the older official demo inputs.
The old BMRB export is a separately documented artifact, not a fabricated modern
STAR file. PDBj 8000227 (`.prot` plus matching PDB topology, BMRBdep) failed;
8000228 (legacy BMRB shift route) produced blocking errors and was not approved.
These failures do not establish a working XEASY/CYANA input/output packet.

## Additional frontend coverage obligations

After the historical OneDep baseline, acquire genuine packets for:

- Peaks: OLIVIA, SPARKY save/ornament, TOPSPIN, VNMR, XWINNMR, header-based tables.
- Restraints: CHARMM, ISD, ARIA XML, CYANA NOA, Schrödinger/ASL, generic tables
  (including advertised MARDIGAS/AQUA variants), and SAXS profiles.
- Assigned shifts: ARIA, GARRET, NMRPIPE, OLIVIA, PIPP, PPM/CAMRA, NMR-STAR V2,
  NMRVIEW, XEASY and generic/SPARKY tables, through their permitted workflows.
- Perturbed chemical shifts as a separate BMRBdep workflow group.
- Matching AMBER, CHARMM, GROMACS, PDB and XEASY companion/mapping inputs where
  required. Missing molecular/index correspondence remains a blocker.

Keep DYNAMO, PALES and TALOS as distinct scientific-content cases despite their
shared selector. Keep ordinary CYANA restraints separate from NOA; ARIA XML
separate from native ARIA text and ARIA-produced CNS syntax. Unknown/automatic
detection is a separate intake test, not another proven file grammar.

## Evidence and observed defects

Campaign root: `analysis/pdbj-format-expansion-20261105/`.
Source archives, pinned Git files, original downloads, extraction provenance,
private sessions, request traces and run ledgers are retained separately.
Share only the explicitly built review ZIP, which excludes credentials/traces.

The official NEF 1PQX source contains 954 chemical-shift rows, 1,544 distance
restraint rows and 178 dihedral restraint rows. The downloaded `.str` from
8000226 contains NEF sequence data only (91 residues), with none of those data
loops. This is an input/output content-loss observation, not a validated positive
NEF conversion. The exact cause remains unassigned between converter, API and
evaluation configuration; source/outputs and report evidence support inspection.

BMRB 31016 explicitly links PDB 7UV4, whose CIF reciprocally lists BMRB 31016.
Their 60-residue canonical sequences match exactly. Peak tables were decoded
from original STAR saveframes with PyNMRSTAR; parent file hashes and saveframe
names are recorded. The matching original restraint archive was decompressed,
and NOE subfile lines 167–270 were copied exactly. Numerical data were not edited.
The complete original BMRB entry is the shift input and still contains embedded
peak tables; the separately submitted table is a decoded copy of one of them.
Review should check re-merging/duplication as well as explicit peak ingestion.
Initial progress for 8000230/8000231 reported OK, but later detailed reports expose
30 missing-data and 16 unusual-data findings plus 76 torsion findings each.
The handoff retains both observations; no warning-free claim follows from OK.

Acquisition and output retention preserve exact bytes and hashes. Every review
worksheet starts at `not_reviewed`; successful execution, download permission,
row counts and scientific correctness remain distinct.
