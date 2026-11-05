# 1pqx-nef

PDBj conversion 8000226; scientific verdict: **not reviewed**.

Official NEF/PDB corpus pair for PDB 1PQX. Source format is NEF 1.1, produced by PDBStat. This is a conversion-failure example: 954 shift rows, 1544 distance-restraint rows and 178 dihedral-restraint rows in the input are absent from the downloaded .str, which contains only a 91-residue NEF sequence loop. Do not treat completed/Warning as scientific preservation.

`inputs/` contains exact submitted bytes. `outputs/` contains exact downloaded
artifacts and the original ZIP. Source/extraction provenance and complete archive
parents are in `reference-only/`. See manifest.json for upload types and hashes.

NMR findings:
- Anomalous chemical shift: 10 (level 4).

Geometry findings:
- close_contact: 19.
- torsion: 203.
- planes: 8.

