# Scientific reviewer guide

The review asks whether each deployment correctly interprets the supplied grammar and preserves the observations, their relationships and their scientific meaning. Review source against each deployment first. Then compare the deployments against one another using the same files, semantics and settings.

The [hosted campaign results](HOSTED_RESULTS.md) are the entry point for the executed paired tests. The steps below describe how to inspect, interpret and repeat an attempt independently.

## Select and inspect a case

1. Open the [case index](review-index.csv). Start with 2L9R for a bounded conventional separated upload, 6R28 for unified STAR and 1PQX for a known-loss NEF regression.
2. Open the case directory under [cases](cases). Read its summary, `provenance.md`, `expected-science.md` and `validation/preflight-report.json`. For molecular and record-level findings use `validation/correspondence.json`.
3. Use the [coverage matrix](coverage-matrix.csv) to identify shared companions, distinct producer syntax and cases that exercise the same facts in other representations. Coordinate and assigned-shift companions recur across cases so each packet can be used independently. The CYANA case isolates restraints, while the XEASY case adds its peak and assignment files. Each 7UV4 peak route uses a different spectrum. The SPARKY, AMBER and GROMACS derivative arms isolate representation effects.
4. From the repository root, use the environment provisioned by `just sync` and run the offline check.

   ```sh
   uv run --offline python scientific-review/tools/preflight.py
   uv run --offline python scientific-review/tools/preflight.py --case cns-2l9r
   ```

The preflight verifies upload and parent hashes, exact transformations where checkable, paths and role manifests, supported syntax, record counts and duplicate keys within bounded profiles. It checks explicit shift/coordinate links, the 2L9R ensemble, 6SVC numbering, unified references, 6NOM topology indices and PIPP parent/assignment evidence. An integrity finding invalidates the affected packet until resolved. A parser limitation or data gap limits the scientific claim. The report records both. The hosted campaign intentionally exercised incomplete staged specimens as negative or diagnostic inputs. Their readiness labels retain the limits of the source evidence. Snapshot drift returns a nonzero exit. Review unexpected differences before refreshing any snapshot.

## Submit a ready case

Follow the exact file-to-selector table in the case's `submission.md`. Use only the physical files in that case's `inputs/` that appear in `submission.json`. Source archives, raw references and previously generated outputs live outside the upload directory. The [service instructions](SERVICES.md) cover the browser workflow, command preview and collection for each host.

**Ready for submission** means the case can be used for its specified input experiment. **Ready for scientific evaluation** requires the resulting artifacts or an attributable failure, along with the run conditions and feedback. **Scientifically validated** requires a completed record-level comparison of the supported facts and expert disposition of every material exception. A valid negative regression may show that a service fails.

## Evaluate the outputs

1. Record input hashes, options, dates, service identity, reported software and resource versions, warnings, errors, omission counts and conversion IDs in the case's `feedback.json`. Save the original archive and all retrievable reports in the corresponding service's attempt directory and add a manifest matching the [schema](output-manifest.schema.json).
2. Map each input entity, chain, residue and atom to the generated model and data file using explicit identifiers. Account for label and author numbers and isotope identity. Verify every output reference against the appropriate entity, frame, list and coordinate model.
3. For shifts and peaks, review assigned atoms, signed values, dimension and nucleus order, intensity versus volume, ambiguity, uncertainty and missing values. A blank, zero, unknown and inapplicable value have separate meanings. Compare corresponding records, including repeated observations with the same assignment.
4. For restraints, group the alternatives under the original logical constraint and compare the represented atom sets and operator. Preserve averaging rules, symmetry, weights and bounds. A different number of output members can represent an equivalent constraint after a documented expansion. Never interpret an OR alternative as a set of independent simultaneous constraints. Check target, lower and upper limits separately. Record units and tolerance per quantity. Compare exact decimal values after unit conversion first, then document any rounding and its scientific effect.
5. For unified files, compare counts per category and list, and trace the IDs and cross-references. For 1PQX, the historical PDBj output lost all 954 shift, 1,544 distance and 178 torsion source records. That is a regression target. Check the current artifacts independently. [Historical run and inventories](../review-packets/pdbj-2026-11-05/1pqx-nef/README.md)
6. Compare source to PDBj, source to BMRB production and both deployments directly. Use the [offline comparison commands](#offline-comparison-commands). Log service-specific operational findings separately from field-level discrepancies. Agreement on a shared loss still fails the corresponding source preservation check.

## Offline comparison commands

```sh
uv run --offline python scientific-review/tools/compare.py SOURCE.str OUTPUT.str > comparison.json
uv run --offline python scientific-review/tools/compare.py PDBJ.str BMRB.str > parity.json
just matched-cns --source test_files/matched/2l9r --out /tmp/2l9r-review \
  --result-star /absolute/path/to/output.str --result-cif /absolute/path/to/model.cif
```

The first tool inventories frame loops and compares exact record multisets for supported categories, preserving null markers and allowing numeric spelling changes for enumerated fields. It reports frame and loop-row locations and invokes the repository's stricter STAR shift oracle where applicable. It can flag unmatched data when a converter renumbers or changes representations. Resolve those changes against a documented mapping before assigning a verdict. Compare NEF-to-STAR category counts with the repository's [independent NEF history](../review-packets/pdbj-2026-11-05/1pqx-nef/content-inventory.json), then verify source-group and atom correspondence manually. The dedicated CNS tool also checks direct pairs and ensemble coordinate preservation. See the [2L9R method](../docs/MATCHED_CNS_BASELINE.md).

For the matched 6NOM derivatives, `tools/indexed_controls.py` accepts the AMBER topology, AMBER restraint, GROMACS topology and GROMACS restraint in that order. It compares the 1-based atom maps and r2/r3/r4 against low/up1/up2 after the exact nm-to-Å conversion. Review reference-function and averaging differences before claiming scientific equivalence. For XEASY versus SPARKY use a common peak dimension and source-observation map, and record fields intentionally absent in either projection.

## Record the decision

Use [reviewer-decisions.csv](decisions/reviewer-decisions.csv), one row per case and comparison. Add rows for individual discrepancies. Record the invariant, the source and output record locations, the input and output values with units or null state, the precision or tolerance, and a path to evidence. Classify the transformation as exact preservation, scientifically equivalent representation, expected documented transformation, information loss, scientific inconsistency or unresolved.

| Verdict | When to use it |
|---|---|
| Pass | Verified scoped invariants and accounted for all applicable observations. |
| Pass with documented transformation | Verified scoped invariants after a justified and traceable normalization, mapping or unit change. |
| Fail | Proved scientific inconsistency, unaccounted omission or addition, or incorrect rejection of valid scoped input. |
| Inconclusive | Conversion, output, or evidence is insufficient to evaluate an invariant. |
| Blocked | A required input, workflow, reader or interpretation remains unavailable. |
