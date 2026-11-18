# Manual scientific review protocol

**Scope:** independently assess scientific validity and source-to-output
fidelity for completed and rejected BMRB Extract submission packets at PDBj
and BMRB.io. Automated conversion success, native validation status, and
matching output hashes are **not** scientific approval.

Each review packet must preserve the exact original input bytes, every required
companion file, the output as actually retrieved from the hosted instance,
validation reports, workflow and uploaded file-type selections, version/resource
metadata when observable, hashes, and relevant source documentation. Pair
like-for-like submissions when comparing deployments. Keep site-specific
attempts, review annotations and any internal credentials separate.

## Review procedure

1. **Check identity and admissibility:** verify packet hashes, declared
   workflow/dialect, required companion files, polymer/model correspondence,
   completeness and any documented constraints on the source format.
2. **Read the original scientific data:** enumerate assigned shifts, spectral
   peaks, distance/dihedral/RDC restraints, topology and coordinate entities,
   list/saveframe relationships and metadata as applicable. Preserve units,
   uncertainties, ambiguity/averaging conventions and source locations.
3. **Read the converted data independently:** examine output artifacts rather
   than relying only on the converter's reports. For each source fact, record
   preserved, explicitly transformed with justification, rejected with a
   meaningful diagnostic, absent, invented, ambiguous or not assessable.
4. **Apply scientific judgment:** compare atom and residue correspondence,
   stereospecificity, proton equivalence, physical plausibility, restraint
   definitions, reference conventions, units and statistically unusual values.
   Check source invalidity separately from incorrect rejection, partial success
   and output loss. Resolve acceptable transformations explicitly.
5. **Reconcile reports and sites:** determine whether native diagnostic
   messages identify actual discrepancies and whether PDBj and BMRB differ
   in supported scientific content. Record deployment and version uncertainty.
6. **Record independent disposition:** `not_reviewed`, `inconclusive`,
   `scientifically_preserved`, `scientific_discrepancy`, or `expected_rejection`.
   Name the reviewer, review date, exact source/output hashes, checked content,
   unchecked properties, and reasons for each verdict. A partial review never
   promotes an entire deposition to qualified status.
7. **Register actionable findings:** link each defect or uncertainty involving
   a `yokochi47` component or deployment to a stable entry in
   [`UPSTREAM_ISSUES.md`](../UPSTREAM_ISSUES.md). Keep the report state separate
   from the scientific-review verdict. Do not modify upstream implementations.

Automation may assist with checksums, comparisons, structure validation,
source/output counts, semantic extraction and workbooks. **Only manual
scientific review can decide whether a transformation is scientifically
acceptable**; unreviewed or unavailable facts remain unknown. Do not rewrite
input/output bytes to make a review pass. Redact private tokens from reportable
reproduction packages.
