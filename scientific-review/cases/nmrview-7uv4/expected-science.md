# Scientific invariants

NMRView aromatic 2D axis names, volumes, intensities and status.

- Resolve all generated file references against the same construct. Account for additions, omissions, duplicates and numerical changes at source-record level.
- Preserve entity, chain, component, atom and isotope identities, assigned shifts in ppm, uncertainty, ambiguity and null values.
- Preserve logical constraint membership and averaging, atom selections, numerical values, units, bounds, weights and uncertainties.
- Preserve dimensionality, axis/isotope order, positions in ppm, assignment alternatives, intensity/volume signs, errors and units or arbitrary scale where declared.

Verify header/order, assignment identities and nullable fields. Compare only to the same source spectrum saveframe. Source precision defines the initial comparison. Apply any justified tolerance at the field level and record it with the source and output location.
