# Explicit shift conversion controls

These are authored scientific conversion controls with values declared in ppm.
They are not experimental observations or complete archival depositions.

- `nef-shifts-only.nef` removes the final restraint saveframe from the retained
  synthetic NEF specimen. Sequence, shifts and retained metadata are unchanged.
- `star-shifts-only.str` retains the original six synthetic shifts and molecular
  identity, adding explicit serialization IDs, matching parent pointers,
  a declared diamagnetic state, and explicit unknown condition/reference IDs.
- `provenance.json` binds originals, derivatives and transformations to hashes.

Original specimens remain under `test_files/synthetic/positive/`. The two
missing archival metadata references remain a documented qualification boundary;
no physical sample conditions or experimental referencing values were invented.
The executable profile and evidence requirements are described in
[`SHIFT_CORE_QUALIFICATION.md`](../../../docs/SHIFT_CORE_QUALIFICATION.md).
