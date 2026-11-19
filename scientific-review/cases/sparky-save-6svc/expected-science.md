# Scientific invariants

SPARKY ornament grammar and position-only projection.

- Resolve all generated file references against the same construct. Account for additions, omissions, duplicates and numerical changes at source-record level.
- Preserve entity, chain, component, atom and isotope identities, assigned shifts in ppm, uncertainty, ambiguity and null values.
- Preserve logical constraint membership and averaging, atom selections, numerical values, units, bounds, weights and uncertainties.
- Preserve dimensionality, axis/isotope order, positions in ppm, assignment alternatives, intensity/volume signs, errors and units or arbitrary scale where declared.

Compare only ordered ppm axes and positions. Preserve missing assignments, heights and volumes as missing. Source precision defines the initial comparison. Apply any justified tolerance at the field level and record it with the source and output location.
