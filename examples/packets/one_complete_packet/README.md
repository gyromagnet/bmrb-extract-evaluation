# Standalone four-file OneDep intake packet

Contains coordinates, chemical shifts, DYNAMO-formatted distance restraints,
and an ARIA 2.1-style peak list. The model and chemical shifts use the same
reference atom identifiers and the peak positions were constructed to match
selected synthetic chemical shifts.

No wwPDB or BMRB Extract acceptance, physical restraint satisfaction, or
scientific correctness is claimed. The generated coordinate geometry is not
experimentally determined.

From bmrb_extract_backend after unpacking this ZIP (modify `p` location):

```sh
p=/path/to/nmr-packet-suite/examples/one_complete_packet
uv run python -m scripts.corpus_evidence \
    --file "coordinates=$p/reference_model.cif" \
    --file "chemical_shifts=$p/reference_shifts.str" \
    --file "restraints:nm-res-dyn=$p/documented_dynamo_noes.tab" \
    --file "peaks:nm-pea-any=$p/documented_aria_spectrum.xml" \
    --target onedep --dry-run
```
