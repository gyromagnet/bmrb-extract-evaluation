# Scientific invariants

GROMACS 1-based atom order, low/up1/up2 in nm and precision-loss regression.

- Resolve all generated file references against the same construct. Account for additions, omissions, duplicates and numerical changes at source-record level.
- Preserve entity, chain, component, atom and isotope identities, assigned shifts in ppm, uncertainty, ambiguity and null values.
- Preserve logical constraint membership and averaging, atom selections, numerical values, units, bounds, weights and uncertainties.

Compare bounds with the AMBER derivative using exact factor 10. Check averaging identity, upper plateau and weights separately. Source precision defines the initial comparison. Apply any justified tolerance at the field level and record it with the source and output location.
