# Shift-profile expected serialization

The expected STAR files are unit-test serializations, not native acceptance
artifacts or scientific certificates. Their shape comes from the retained local
converter outputs; the scientific expectations come from the independently
inspected authored sources and the explicit profile.

The original STAR/NEF expected files remove generated dangling metadata IDs from
v9 outputs and omit runtime signatures. The corrected STAR seed expected file
uses its v10 serialization, also without the runtime signature. Actual native
runs, image identities, source hashes and repeatability evidence remain under
`analysis/shift-core-v1-qualified/`; tests never substitute these expected files
for actual generated artifacts in qualification.
