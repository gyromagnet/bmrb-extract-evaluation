# Scientific invariants

1-based AMBER atom indices and r1/r2/r3/r4 in Å with rk2/rk3.

- Resolve all generated file references against the same construct. Account for additions, omissions, duplicates and numerical changes at source-record level.
- Preserve entity, chain, component, atom and isotope identities, assigned shifts in ppm, uncertainty, ambiguity and null values.
- Preserve logical constraint membership and averaging, atom selections, numerical values, units, bounds, weights and uncertainties.

Verify indexed pairs against topology and compare r2/r3 with the GROMACS low/up1 after exact nm→Å conversion. Check force-function differences separately. Source precision defines the initial comparison. Apply any justified tolerance at the field level and record it with the source and output location.
