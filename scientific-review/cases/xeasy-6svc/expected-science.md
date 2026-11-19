# Scientific invariants

XEASY 3D axis order, positions in ppm, signed volumes, assignments and PROT map.

- Resolve all generated file references against the same construct. Account for additions, omissions, duplicates and numerical changes at source-record level.
- Preserve entity, chain, component, atom and isotope identities, assigned shifts in ppm, uncertainty, ambiguity and null values.
- Preserve logical constraint membership and averaging, atom selections, numerical values, units, bounds, weights and uncertainties.
- Preserve dimensionality, axis/isotope order, positions in ppm, assignment alternatives, intensity/volume signs, errors and units or arbitrary scale where declared.

Resolve assignment form atom.residue and preserve signed volume, axis identity and the assignment index semantics. Compare to the SPARKY derivatives only on shared fields. Source precision defines the initial comparison. Apply any justified tolerance at the field level and record it with the source and output location.
