# Manual-review source packet acquisition — 19 November 2026

27 candidate folders and 117 byte-identical source/reference files copied from the existing evaluation Git object store, without modifying any earlier evidence.
**No new submission has been made to https://bmrb-extract.pdbj.org/ or https://extract.bmrb.io/.** The historical reports were inspected only.

Use file-detail-manifest.csv for precise per-file role, original filenames, git SHA-1, historically recorded SHA-256, source URL, derived archive member where known, and OneDep upload codes. A blank SHA-256 means the full bytes were preserved as Git blobs but not independently SHA-256-hashed in this session. Run verify_packet_hashes.py after checkout.
Use coverage.csv for per-format completeness/improvements/deficiencies, external-leads.csv for specific native experimental sources not yet downloaded, acquisition-ledger.md for checks and negative searches.
Inputs/ contains candidate upload files; parents/ and diagnostics/ are reference only. A producer-format derivative is not equivalent to the original native file. TALOS predictions are not measurements or proof of actual refinement use. PIPP sources are URLs only until full download and validation. PALES diagnostic has an internally inconsistent sequence and must not be paired with ubiquitin.

Original five-year OneDep spreadsheet was read but is not committed in a public repository. It contains 12 named restraint labels (including XPLOR-NIH/CNS), 8 named peak labels and Unknown buckets. Restraints, peaks, shifts and unified formats remain distinct in coverage.csv.

Download whole branch ZIP from: https://github.com/gyromagnet/bmrb-extract-evaluation/archive/refs/heads/manual-review-source-corpus-20261119.zip
