# Verified original PIPP study source URLs

Both entries contain full deposited experimental PIPP/XIPP-format peak table text inside NMR-STAR `_Spectral_peak_list.Text_data` saveframes. The HTML preview and full STAR source were directly inspected, but original bytes were not downloaded to this runtime. These are not claims of producer filesystem-original file byte identity.

## BMRB 30091 / PDB 5JYT

- Full original STAR (verified): https://bmrb.io/ftp/pub/bmrb/entry_directories/bmr30091/bmr30091_3.str
- Original native peak data: `spectral_peak_list_1` file label `n15noesy_V24.PCK`; `spectral_peak_list_2` file label `c13noesy_v25.PCK`; includes 3D `DATA DIMCOUNT`, `VARS`, `FORMAT` and peak assignments.
- Coordinates: https://files.rcsb.org/download/5JYT.cif
- wwPDB experimental restraint archive: https://files.wwpdb.org/pub/pdb/data/structures/divided/nmr_restraints/jy/5jyt.mr.gz

## BMRB 30093 / PDB 5JYV

- Full original STAR (verified): https://bmrb.io/ftp/pub/bmrb/entry_directories/bmr30093/bmr30093_3.str
- Eight spectral peak saveframes; `spectral_peak_list_2` has `n15noesy_v8.PCK` with 3D assignments. `spectral_peak_list_1` and `_5` contain `a.PCK` 4D experimental native tables.
- Two distinct molecular components; CikA PIPP-local numbering offset +612 and KaiB PIPP-local numbering offset +200 are explicitly annotated in deposited source.
- Coordinates: https://files.rcsb.org/download/5JYV.cif
- wwPDB experimental restraint archive: https://files.wwpdb.org/pub/pdb/data/structures/divided/nmr_restraints/jy/5jyv.mr.gz

Archive filenames `5jyt.mr.gz` and `5jyv.mr.gz` were independently confirmed in the public wwPDB FTP mirror directory listing: https://ftp.kaist.ac.kr/pdb/data/structures/divided/nmr_restraints/jy/

These are source-only leads; the original STAR, CIF, and `.mr.gz` files must be acquired together and their sequences, PIPP peak assignments, restraint naming, residue/chain indices, and duplicate NMR-STAR peak inclusion cross-checked before a packet is marked ready. No hosted upload is authorized.

To acquire all raw parents and extract all PIPP tables with SHA-256/provenance, run the included **`acquire_pipp_sources.py`** locally with network access. It does not communicate with either BMRB-Extract public service.
