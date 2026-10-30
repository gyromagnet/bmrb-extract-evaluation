# Full v9 corpus qualification review

All 66 official candidates were selected. Fourteen retain explicit execution blockers; all 52 executable packets were run freshly on `bmrb_local`. No hosted submission was made.

Converter image: `sha256:204fc73559e846349e3cb70175fa29127a77dfb7829ed212b3147463c8c03832`.

Input manifests match the preceding v8 multiphase campaign byte for byte. The native run and original artifacts remain under `analysis/qualification-20261030-v9-full/`; machine-readable packet decisions are in `qualification-review.json` there. Historical campaigns remain separate.

## Results and interpretation

```json
{
  "execution": {
    "blocked_or_pending": 14,
    "completed": 52
  },
  "native": {
    "blocked_or_pending": 14,
    "error": 8,
    "ok": 7,
    "warning": 37
  },
  "native_changes_from_v8": 0,
  "packets": 66,
  "qualification": {
    "failed": 38,
    "unverified": 28
  },
  "qualified": 0,
  "record_subset_matched": 1,
  "shift_fields": {
    "preserved": 50
  },
  "source": {
    "failed": 38,
    "unverified": 28
  }
}
```

A failed verdict records an observed problem under the stated bounded profile; it is not a claim that every format or scientific property was examined. An unverified verdict means evidence remains missing, not that the packet is valid. Negative controls have a different purpose from positive depositions; native rejection alone does not qualify their diagnostic attribution.

The source audit was corrected during review: unsupported CNS/XPLOR constructs are unknown semantics, not evidence of invalid syntax. Other files continue to be checked. This accounts for the change from the historical 43 failed / 23 unverified to 38 failed / 28 unverified without changing source bytes. The native execution path was unchanged.

For example, `restraint-cns` has a direct distance of 45.613 Å against a 5.000 Å upper limit. `restraint-cyana` also has 68.416 Å against 4.500 Å. These packets cannot be promoted to positive scientific baselines on native acceptance. A violation is an observation needing a disposition; no bounds were adjusted.

## Independent profiles and limits

- Packet integrity: declared sizes/hashes and safe packet-relative paths.
- Source contracts: documentation-based bounded STAR/CIF, table, peak and restraint checks; original-program execution and full dictionary compliance remain unverified.
- Geometry: direct unambiguous distances in the supplied single-model coordinates. Wildcard, pseudoatom and ensemble averaging are not guessed.
- Output: retained converter artifacts, supported record subsets, atom inventories and strict shift-field accounting. A subset match is not full semantic preservation.
- Native results: initial and final phases retained by the multiphase backend. Warning/error items remain in each attempt’s native JSON reports; zero execution errors is not zero scientific concerns.

The current [CYANA distance contract](https://www.cyana.org/wiki/Distance_restraint_file) specifies Å limits and optional positive relative weights. The [XEASY contract](https://www.cyana.org/wiki/XEASY_peak_list_file) specifies dimension-dependent observation and assignment columns, with zero denoting an unassigned atom. The [BMRB shift dictionary](https://bmrb.io/dictionary/tag.php?tagcat=Atom_chem_shift) distinguishes assignment ambiguity, identifiers, isotope, value, uncertainty and author labels. These contracts were checked during this review; the implemented subsets do not cover all those semantics.

## Per-packet decisions

| Packet | Native result / errors | Source verdict | Shift accounting |
| --- | --- | --- | --- |
| [bmrbdep-nef11](#bmrbdep-nef11) | ok / 0 | unverified | not checked |
| [bmrbdep-nmrstar-shifts](#bmrbdep-nmrstar-shifts) | ok / 0 | unverified | preserved |
| [cross-amber--aria](#cross-amber--aria) | blocked / — | unverified | not checked |
| [cross-amber--nmrview](#cross-amber--nmrview) | blocked / — | unverified | not checked |
| [cross-amber--sparky](#cross-amber--sparky) | blocked / — | unverified | not checked |
| [cross-amber--xeasy](#cross-amber--xeasy) | blocked / — | unverified | not checked |
| [cross-aria--aria](#cross-aria--aria) | error / 4 | unverified | preserved |
| [cross-cns--aria](#cross-cns--aria) | warning / 0 | failed | preserved |
| [cross-cns--nmrview](#cross-cns--nmrview) | warning / 0 | failed | preserved |
| [cross-cns--sparky](#cross-cns--sparky) | warning / 0 | failed | preserved |
| [cross-cns--xeasy](#cross-cns--xeasy) | warning / 0 | failed | preserved |
| [cross-cyana--aria](#cross-cyana--aria) | warning / 0 | failed | preserved |
| [cross-cyana--nmrview](#cross-cyana--nmrview) | warning / 0 | failed | preserved |
| [cross-cyana--sparky](#cross-cyana--sparky) | warning / 0 | failed | preserved |
| [cross-cyana--xeasy](#cross-cyana--xeasy) | warning / 0 | failed | preserved |
| [cross-xplor-nih--aria](#cross-xplor-nih--aria) | ok / 0 | unverified | preserved |
| [cross-xplor-nih--nmrview](#cross-xplor-nih--nmrview) | ok / 0 | unverified | preserved |
| [cross-xplor-nih--sparky](#cross-xplor-nih--sparky) | warning / 0 | unverified | preserved |
| [cross-xplor-nih--xeasy](#cross-xplor-nih--xeasy) | ok / 0 | unverified | preserved |
| [multi-amber-distance-dihedral](#multi-amber-distance-dihedral) | blocked / — | unverified | not checked |
| [multi-aria-cns](#multi-aria-cns) | error / 2 | failed | preserved |
| [multi-aria-nmrview](#multi-aria-nmrview) | warning / 0 | failed | preserved |
| [multi-aria-xml](#multi-aria-xml) | blocked / — | unverified | not checked |
| [multi-ccpn-ponderosa](#multi-ccpn-ponderosa) | warning / 0 | failed | preserved |
| [multi-cyana-noa](#multi-cyana-noa) | blocked / — | failed | not checked |
| [multi-cyana-upper-lower](#multi-cyana-upper-lower) | warning / 0 | failed | preserved |
| [multi-nmrpipe-pipp](#multi-nmrpipe-pipp) | blocked / — | failed | not checked |
| [multi-xeasy-sparky](#multi-xeasy-sparky) | warning / 0 | failed | preserved |
| [multi-xplor-cns](#multi-xplor-cns) | warning / 0 | failed | preserved |
| [negative-peak-malformed-xml](#negative-peak-malformed-xml) | error / 2 | failed | preserved |
| [negative-restraint-ambiguous](#negative-restraint-ambiguous) | error / 1 | unverified | preserved |
| [peak-aria](#peak-aria) | warning / 0 | failed | preserved |
| [peak-ccpn](#peak-ccpn) | warning / 0 | failed | preserved |
| [peak-nmrpipe](#peak-nmrpipe) | warning / 1 | failed | preserved |
| [peak-nmrview](#peak-nmrview) | warning / 0 | failed | preserved |
| [peak-pipp](#peak-pipp) | blocked / — | failed | not checked |
| [peak-ponderosa](#peak-ponderosa) | warning / 0 | failed | preserved |
| [peak-sparky](#peak-sparky) | warning / 0 | failed | preserved |
| [peak-xeasy](#peak-xeasy) | warning / 0 | failed | preserved |
| [reader-selector-aria](#reader-selector-aria) | warning / 0 | failed | preserved |
| [reader-selector-ccpn](#reader-selector-ccpn) | warning / 0 | failed | preserved |
| [reader-selector-nmrpipe](#reader-selector-nmrpipe) | warning / 1 | failed | preserved |
| [reader-selector-nmrview](#reader-selector-nmrview) | warning / 0 | failed | preserved |
| [reader-selector-pipp](#reader-selector-pipp) | blocked / — | failed | not checked |
| [reader-selector-ponderosa](#reader-selector-ponderosa) | warning / 1 | failed | preserved |
| [reader-selector-sparky](#reader-selector-sparky) | warning / 0 | failed | preserved |
| [reader-selector-xeasy](#reader-selector-xeasy) | warning / 0 | failed | preserved |
| [restraint-amber](#restraint-amber) | blocked / — | unverified | not checked |
| [restraint-aria](#restraint-aria) | error / 4 | unverified | preserved |
| [restraint-biosym](#restraint-biosym) | error / 4 | unverified | preserved |
| [restraint-charmm](#restraint-charmm) | blocked / — | unverified | not checked |
| [restraint-cns](#restraint-cns) | warning / 0 | failed | preserved |
| [restraint-cyana](#restraint-cyana) | warning / 0 | failed | preserved |
| [restraint-dynamo](#restraint-dynamo) | warning / 0 | unverified | preserved |
| [restraint-gromacs](#restraint-gromacs) | blocked / — | unverified | not checked |
| [restraint-isd](#restraint-isd) | error / 4 | unverified | preserved |
| [restraint-pales](#restraint-pales) | warning / 0 | unverified | preserved |
| [restraint-rosetta](#restraint-rosetta) | warning / 0 | unverified | preserved |
| [restraint-sybyl](#restraint-sybyl) | error / 4 | unverified | preserved |
| [restraint-talos](#restraint-talos) | warning / 0 | unverified | preserved |
| [restraint-xplor-nih](#restraint-xplor-nih) | ok / 0 | unverified | preserved |
| [restraint-xplor-nih-cns](#restraint-xplor-nih-cns) | warning / 0 | failed | preserved |
| [unified-nef11-onedep](#unified-nef11-onedep) | ok / 0 | unverified | not checked |
| [variant-aria-peak-documented](#variant-aria-peak-documented) | warning / 0 | failed | preserved |
| [variant-dynamo-documented](#variant-dynamo-documented) | warning / 0 | unverified | preserved |
| [variant-sparky-ornament](#variant-sparky-ornament) | blocked / — | failed | not checked |

### bmrbdep-nef11

Verdict: **unverified**. Purpose: positive-intent candidate. Manifest SHA-256: `30386fcb624fbaf17569b087e6d7097138e36d7900dcee16675aa4ef529743ef`.

Native: **ok**, errors: 0. Runner: `succeeded`.

- `files/00_nef_1_1_minimal.nef` (`nm-uni-nef`): bounded STAR token and loop structure. SHA-256 `602c480233e2387943c11ad4b7e1c45d91ae6f9e5a354d172401383ef2c27b34`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- None established by the implemented subset.

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Native internal error diagnostics prevent a clean execution claim

Remaining evidence / next actions:

- Treat absent coordinates according to this workflow; a shift-only submission does not require structure validation. Validate all applicable metadata and relationships instead.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- coordinate-dependent consistency: no model supplied

### bmrbdep-nmrstar-shifts

Verdict: **unverified**. Purpose: positive-intent candidate. Manifest SHA-256: `6a6b7c2d281c2dbc1753fd117df26a795a91aef2d9ded9808bfc497505be3aae`.

Native: **ok**, errors: 0. Runner: `succeeded`.

- `files/00_assigned_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `2d2d62eedb6304f8be12ddf4aa70367141fa0dfc2385bfe413a7ecc938d585ca`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- None established by the implemented subset.

Supported record subset combined result: `True`. This includes the native-OK evidence gate and is not a scientific certificate.


Strict shift-field accounting: **preserved**, 6 matched / 6 source / 6 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Treat absent coordinates according to this workflow; a shift-only submission does not require structure validation. Validate all applicable metadata and relationships instead.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- coordinate-dependent consistency: no model supplied

### cross-amber--aria

Verdict: **unverified**. Purpose: positive-intent candidate. Manifest SHA-256: `c93de735a96a29859973b0a7df5d8819455b336ad44ab216c197aa74b1fc1ad1`.

Native: **blocked**, errors: not executed. Runner: `blocked`; prerequisite: `verified-topology-mapping`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.rst` (`nm-res-amb`): no independently supported syntax profile. SHA-256 `6dc39e7aededc02892680c018a5fc1599cc1732df9ad202828fbe63bd2a3b92c`.
- `files/03_peaks.xml` (`nm-pea-any`): XML well-formedness (not schema or producer conformance); ARIA required observation elements. SHA-256 `08b2cc79347575849b5d33239502777d9fb9c727d94645ff427e158ca3297450`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- None established by the implemented subset.

Remaining evidence / next actions:

- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Resolve the recorded execution prerequisite: verified-topology-mapping.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.rst: restraint geometry and atom mapping

### cross-amber--nmrview

Verdict: **unverified**. Purpose: positive-intent candidate. Manifest SHA-256: `607cbfe5f3d56dc16706ffc55d2eb9daace817e30049af5e551bac9021c85b4b`.

Native: **blocked**, errors: not executed. Runner: `blocked`; prerequisite: `verified-topology-mapping`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.rst` (`nm-res-amb`): no independently supported syntax profile. SHA-256 `6dc39e7aededc02892680c018a5fc1599cc1732df9ad202828fbe63bd2a3b92c`.
- `files/03_example.xpk` (`nm-pea-any`): NMRView header structure. SHA-256 `dbcdfcc00954fbb2b1c2aa4045a0a197e38196201cd071ed00a75ecdf3d6e2bf`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- None established by the implemented subset.

Remaining evidence / next actions:

- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Resolve the recorded execution prerequisite: verified-topology-mapping.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.rst: restraint geometry and atom mapping

### cross-amber--sparky

Verdict: **unverified**. Purpose: positive-intent candidate. Manifest SHA-256: `5fb36f228f8eac490523827590e79abcb553a174dd6aca6122ea1df20197f9ec`.

Native: **blocked**, errors: not executed. Runner: `blocked`; prerequisite: `verified-topology-mapping`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.rst` (`nm-res-amb`): no independently supported syntax profile. SHA-256 `6dc39e7aededc02892680c018a5fc1599cc1732df9ad202828fbe63bd2a3b92c`.
- `files/03_peaks.list` (`nm-pea-any`): no independently supported syntax profile. SHA-256 `bc3962f22cbb3273365d936dec1791b03a0911800803461ed7ebb421dc9f00f7`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- None established by the implemented subset.

Remaining evidence / next actions:

- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Resolve the recorded execution prerequisite: verified-topology-mapping.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.rst: restraint geometry and atom mapping

### cross-amber--xeasy

Verdict: **unverified**. Purpose: positive-intent candidate. Manifest SHA-256: `1ef4ebb829eb292bad1a2e70c80275b6a198913a53d8ba7d00f419becc3f958e`.

Native: **blocked**, errors: not executed. Runner: `blocked`; prerequisite: `verified-topology-mapping`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.rst` (`nm-res-amb`): no independently supported syntax profile. SHA-256 `6dc39e7aededc02892680c018a5fc1599cc1732df9ad202828fbe63bd2a3b92c`.
- `files/03_noesy.peaks` (`nm-pea-any`): XEASY 3D header, row width, finite positions and volume. SHA-256 `16dee2a70d02a85da1b118747456ce6a4ac6714aca05591fc999e1a0da1b6127`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- None established by the implemented subset.

Remaining evidence / next actions:

- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Resolve the recorded execution prerequisite: verified-topology-mapping.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.rst: restraint geometry and atom mapping

### cross-aria--aria

Verdict: **unverified**. Purpose: positive-intent candidate. Manifest SHA-256: `86c2ed14d690ebe2aa28b622716174fdf4304575fe01270532fc7884ec673e41`.

Native: **error**, errors: 4. Runner: `failed`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_ambiguous.assign` (`nm-res-ari`): no independently supported syntax profile. SHA-256 `c293c940270822c2c2054f78a70a2075efcae92b175647f9f3938881b3b0089c`.
- `files/03_peaks.xml` (`nm-pea-any`): XML well-formedness (not schema or producer conformance); ARIA required observation elements. SHA-256 `08b2cc79347575849b5d33239502777d9fb9c727d94645ff427e158ca3297450`.

Native error attribution (phase occurrences retained):

- C_8000001_nmr-data-str_deposit.json / format_issue: Could not interpret '02_ambiguous.assign (2_02_ambiguous.assign)' as an ARIA restraint file: [Syntax error] line 2:7 token recognition error at: assign (resid 12 and name HA) (resid 24 and name HN) 3.0 0.7 0.7        ^ [Syntax error] line 2:0 mismatched input 'assign' expecting {<EOF>, 'ref_spec:', 'p'} assign (resid 12 and name HA) (resid 24 and name HN) 3.0 0.7 0.7 ^^^^^^ The restraint file '02_ambiguous.assign (2_02_ambiguous.assign)' (ARIA) looks like an XPLOR-NIH/CNS restraint file, which has distance restraints. Did you accidentally select wrong format? Please re-upload the restraint file.
- C_8000001_nmr-data-str_merge.json / format_issue: Could not interpret '02_ambiguous.assign (2_02_ambiguous.assign)' as an ARIA restraint file: [Syntax error] line 2:7 token recognition error at: assign (resid 12 and name HA) (resid 24 and name HN) 3.0 0.7 0.7        ^ [Syntax error] line 2:0 mismatched input 'assign' expecting {<EOF>, 'ref_spec:', 'p'} assign (resid 12 and name HA) (resid 24 and name HN) 3.0 0.7 0.7 ^^^^^^ The restraint file '02_ambiguous.assign (2_02_ambiguous.assign)' (ARIA) looks like an XPLOR-NIH/CNS restraint file, which has distance restraints. Did you accidentally select wrong format? Please re-upload the restraint file.
- C_8000001_nmr-data-str_merge.json / missing_mandatory_content: Deposition of restraints used for the structure determination is mandatory. Please verify uploaded restraint files, ['2_02_ambiguous.assign', '3_03_peaks.xml'], are consistent with the coordinates and re-upload valid restraint file(s).
- C_8000001_nmr-data-str_merge.json / content_mismatch: The restraint file is not recognized properly nm-res-ari. Please fix the file so that it conforms to the format specifications.

Observed source/consistency failures:

- None established by the implemented subset.

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:03:27.103427+00:00', 'detail': 'error; errors=4, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'failed'}
- evidence: Native internal error diagnostics prevent a clean execution claim

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Obtain a complete original producer export and its matching molecular context; resolve dialect/numbering before attributing native rejection to the converter.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_ambiguous.assign: restraint geometry and atom mapping

### cross-cns--aria

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `9f867149fd343617b495b286cc23db6019e296f38579bb55ea5fc5a9a4d1585c`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-cns`): CNS assign/OR distance subset. SHA-256 `d0eb12c028f2a75641463e5942489a2456cf26db0f41468d6590d42ae5807415`.
- `files/03_peaks.xml` (`nm-pea-any`): XML well-formedness (not schema or producer conformance); ARIA required observation elements. SHA-256 `08b2cc79347575849b5d33239502777d9fb9c727d94645ff427e158ca3297450`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_distance.tbl:1: distance 45.613 A exceeds upper bound 5.000 A

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:03:33.705799+00:00', 'detail': 'warning; errors=0, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl:2: ambiguous-restraint averaging and geometry

### cross-cns--nmrview

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `1d42789c74e32063cdadb2892a783d9019bc241ce92fec23aa79c94cd3b190c9`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-cns`): CNS assign/OR distance subset. SHA-256 `d0eb12c028f2a75641463e5942489a2456cf26db0f41468d6590d42ae5807415`.
- `files/03_example.xpk` (`nm-pea-any`): NMRView header structure. SHA-256 `dbcdfcc00954fbb2b1c2aa4045a0a197e38196201cd071ed00a75ecdf3d6e2bf`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_distance.tbl:1: distance 45.613 A exceeds upper bound 5.000 A

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:03:40.260085+00:00', 'detail': 'warning; errors=0, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl:2: ambiguous-restraint averaging and geometry

### cross-cns--sparky

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `5b1597868e94f73fb105f072c694a8471cd76b454d2edcdfc1f78254e7271214`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-cns`): CNS assign/OR distance subset. SHA-256 `d0eb12c028f2a75641463e5942489a2456cf26db0f41468d6590d42ae5807415`.
- `files/03_peaks.list` (`nm-pea-any`): no independently supported syntax profile. SHA-256 `bc3962f22cbb3273365d936dec1791b03a0911800803461ed7ebb421dc9f00f7`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_distance.tbl:1: distance 45.613 A exceeds upper bound 5.000 A

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:03:46.858805+00:00', 'detail': 'warning; errors=0, warnings=2', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl:2: ambiguous-restraint averaging and geometry

### cross-cns--xeasy

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `fd3026c6fc8551b8596aab2203732338f03459b27286ac2b8ae111887abbde30`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-cns`): CNS assign/OR distance subset. SHA-256 `d0eb12c028f2a75641463e5942489a2456cf26db0f41468d6590d42ae5807415`.
- `files/03_noesy.peaks` (`nm-pea-any`): XEASY 3D header, row width, finite positions and volume. SHA-256 `16dee2a70d02a85da1b118747456ce6a4ac6714aca05591fc999e1a0da1b6127`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_distance.tbl:1: distance 45.613 A exceeds upper bound 5.000 A

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:03:53.396246+00:00', 'detail': 'warning; errors=0, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl:2: ambiguous-restraint averaging and geometry

### cross-cyana--aria

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `f32026d6eeb85402ba030427054d04a158ce29ecaae2ab12678b9d535d5c492f`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_upper.upl` (`nm-res-cya`): CYANA upper-distance row subset. SHA-256 `1c06de7b6bf9364c8e1a962841a194054eb79142068d2a9a53ddfd95e51d2096`.
- `files/03_peaks.xml` (`nm-pea-any`): XML well-formedness (not schema or producer conformance); ARIA required observation elements. SHA-256 `08b2cc79347575849b5d33239502777d9fb9c727d94645ff427e158ca3297450`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_upper.upl:1: distance 45.613 A exceeds upper bound 5.000 A
- files/02_upper.upl:2: distance 68.416 A exceeds upper bound 4.500 A

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:03:59.540106+00:00', 'detail': 'warning; errors=0, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established

### cross-cyana--nmrview

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `460d36beef6cf39887c19ceaacd29337d6145e3cd3227ff55e47cfdcc1ebf3cc`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_upper.upl` (`nm-res-cya`): CYANA upper-distance row subset. SHA-256 `1c06de7b6bf9364c8e1a962841a194054eb79142068d2a9a53ddfd95e51d2096`.
- `files/03_example.xpk` (`nm-pea-any`): NMRView header structure. SHA-256 `dbcdfcc00954fbb2b1c2aa4045a0a197e38196201cd071ed00a75ecdf3d6e2bf`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_upper.upl:1: distance 45.613 A exceeds upper bound 5.000 A
- files/02_upper.upl:2: distance 68.416 A exceeds upper bound 4.500 A

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:04:06.676216+00:00', 'detail': 'warning; errors=0, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established

### cross-cyana--sparky

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `ccdade18b157ac3f1fb709e6909fd35f156dbc0fa454de9b95163dc534ea5897`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_upper.upl` (`nm-res-cya`): CYANA upper-distance row subset. SHA-256 `1c06de7b6bf9364c8e1a962841a194054eb79142068d2a9a53ddfd95e51d2096`.
- `files/03_peaks.list` (`nm-pea-any`): no independently supported syntax profile. SHA-256 `bc3962f22cbb3273365d936dec1791b03a0911800803461ed7ebb421dc9f00f7`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_upper.upl:1: distance 45.613 A exceeds upper bound 5.000 A
- files/02_upper.upl:2: distance 68.416 A exceeds upper bound 4.500 A

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:04:13.293168+00:00', 'detail': 'warning; errors=0, warnings=2', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established

### cross-cyana--xeasy

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `46865a11e2cf1cba302e2028e2f4f2a33e1eb7655990aa66a8f6feb0f051553d`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_upper.upl` (`nm-res-cya`): CYANA upper-distance row subset. SHA-256 `1c06de7b6bf9364c8e1a962841a194054eb79142068d2a9a53ddfd95e51d2096`.
- `files/03_noesy.peaks` (`nm-pea-any`): XEASY 3D header, row width, finite positions and volume. SHA-256 `16dee2a70d02a85da1b118747456ce6a4ac6714aca05591fc999e1a0da1b6127`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_upper.upl:1: distance 45.613 A exceeds upper bound 5.000 A
- files/02_upper.upl:2: distance 68.416 A exceeds upper bound 4.500 A

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:04:19.941334+00:00', 'detail': 'warning; errors=0, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established

### cross-xplor-nih--aria

Verdict: **unverified**. Purpose: positive-intent candidate. Manifest SHA-256: `5fe025ae60742c51262b06c537207aa2089e7258a3b0d9a7c1812da96aada7ad`.

Native: **ok**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-xpl`): no independently supported syntax profile. SHA-256 `1002bb6bacf6c24fa9bb2a9c627d6d9255dcaf68a6cd8db5ebb3597f00fd0e13`.
- `files/03_peaks.xml` (`nm-pea-any`): XML well-formedness (not schema or producer conformance); ARIA required observation elements. SHA-256 `08b2cc79347575849b5d33239502777d9fb9c727d94645ff427e158ca3297450`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- None established by the implemented subset.

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- Unsupported CNS selection; no preservation claim: (segid A and resid 12 and name HB#)

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Establish wildcard membership, pseudoatom/ambiguity and averaging rules independently, then extend the checker; lack of checker support is not invalid syntax.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl: Unsupported CNS selection; no preservation claim: (segid A and resid 12 and name HB#)

### cross-xplor-nih--nmrview

Verdict: **unverified**. Purpose: positive-intent candidate. Manifest SHA-256: `27f17e6a26dada2c2b19e2036d3afd6b40a0579fc8e4eb2f96b615c471342c7b`.

Native: **ok**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-xpl`): no independently supported syntax profile. SHA-256 `1002bb6bacf6c24fa9bb2a9c627d6d9255dcaf68a6cd8db5ebb3597f00fd0e13`.
- `files/03_example.xpk` (`nm-pea-any`): NMRView header structure. SHA-256 `dbcdfcc00954fbb2b1c2aa4045a0a197e38196201cd071ed00a75ecdf3d6e2bf`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- None established by the implemented subset.

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- Unsupported CNS selection; no preservation claim: (segid A and resid 12 and name HB#)

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Establish wildcard membership, pseudoatom/ambiguity and averaging rules independently, then extend the checker; lack of checker support is not invalid syntax.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl: Unsupported CNS selection; no preservation claim: (segid A and resid 12 and name HB#)

### cross-xplor-nih--sparky

Verdict: **unverified**. Purpose: positive-intent candidate. Manifest SHA-256: `e07991d45f35bd6d02acfc8cb78dd3c652169f183c4f55617ed90afbefd19d64`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-xpl`): no independently supported syntax profile. SHA-256 `1002bb6bacf6c24fa9bb2a9c627d6d9255dcaf68a6cd8db5ebb3597f00fd0e13`.
- `files/03_peaks.list` (`nm-pea-any`): no independently supported syntax profile. SHA-256 `bc3962f22cbb3273365d936dec1791b03a0911800803461ed7ebb421dc9f00f7`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- None established by the implemented subset.

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- Unsupported CNS selection; no preservation claim: (segid A and resid 12 and name HB#)

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Establish wildcard membership, pseudoatom/ambiguity and averaging rules independently, then extend the checker; lack of checker support is not invalid syntax.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl: Unsupported CNS selection; no preservation claim: (segid A and resid 12 and name HB#)

### cross-xplor-nih--xeasy

Verdict: **unverified**. Purpose: positive-intent candidate. Manifest SHA-256: `711d0dcf16f0e386af56ee6a2afbd4bca0c6956e9eaf071aab0a9c91fbdcbd63`.

Native: **ok**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-xpl`): no independently supported syntax profile. SHA-256 `1002bb6bacf6c24fa9bb2a9c627d6d9255dcaf68a6cd8db5ebb3597f00fd0e13`.
- `files/03_noesy.peaks` (`nm-pea-any`): XEASY 3D header, row width, finite positions and volume. SHA-256 `16dee2a70d02a85da1b118747456ce6a4ac6714aca05591fc999e1a0da1b6127`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- None established by the implemented subset.

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- Unsupported CNS selection; no preservation claim: (segid A and resid 12 and name HB#)

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Establish wildcard membership, pseudoatom/ambiguity and averaging rules independently, then extend the checker; lack of checker support is not invalid syntax.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl: Unsupported CNS selection; no preservation claim: (segid A and resid 12 and name HB#)

### multi-amber-distance-dihedral

Verdict: **unverified**. Purpose: positive-intent candidate. Manifest SHA-256: `719193787b914afa0ad4f9659851c35f9b1db0df605f66d6f72fd74fd34674a0`.

Native: **blocked**, errors: not executed. Runner: `blocked`; prerequisite: `verified-topology-mapping`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.rst` (`nm-res-amb`): no independently supported syntax profile. SHA-256 `6dc39e7aededc02892680c018a5fc1599cc1732df9ad202828fbe63bd2a3b92c`.
- `files/03_dihedral.rst` (`nm-res-amb`): no independently supported syntax profile. SHA-256 `dd139571891cd15d8b767b260f3416f6eeecb5e949a06cf4e22f88a86a948be5`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- None established by the implemented subset.

Remaining evidence / next actions:

- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Resolve the recorded execution prerequisite: verified-topology-mapping.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.rst: restraint geometry and atom mapping
- files/03_dihedral.rst: restraint geometry and atom mapping

### multi-aria-cns

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `dce5f888c035175ff1d49e9d0bc608b1dc32a63d2f08df77b699223da8863452`.

Native: **error**, errors: 2. Runner: `failed`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_ambiguous.assign` (`nm-res-ari`): no independently supported syntax profile. SHA-256 `c293c940270822c2c2054f78a70a2075efcae92b175647f9f3938881b3b0089c`.
- `files/03_distance.tbl` (`nm-res-cns`): CNS assign/OR distance subset. SHA-256 `d0eb12c028f2a75641463e5942489a2456cf26db0f41468d6590d42ae5807415`.

Native error attribution (phase occurrences retained):

- C_8000001_nmr-data-str_deposit.json / format_issue: Could not interpret '02_ambiguous.assign (2_02_ambiguous.assign)' as an ARIA restraint file: [Syntax error] line 2:7 token recognition error at: assign (resid 12 and name HA) (resid 24 and name HN) 3.0 0.7 0.7        ^ [Syntax error] line 2:0 mismatched input 'assign' expecting {<EOF>, 'ref_spec:', 'p'} assign (resid 12 and name HA) (resid 24 and name HN) 3.0 0.7 0.7 ^^^^^^ The restraint file '02_ambiguous.assign (2_02_ambiguous.assign)' (ARIA) looks like an XPLOR-NIH/CNS restraint file, which has distance restraints. Did you accidentally select wrong format? Please re-upload the restraint file.
- C_8000001_nmr-data-str_merge.json / format_issue: Could not interpret '02_ambiguous.assign (2_02_ambiguous.assign)' as an ARIA restraint file: [Syntax error] line 2:7 token recognition error at: assign (resid 12 and name HA) (resid 24 and name HN) 3.0 0.7 0.7        ^ [Syntax error] line 2:0 mismatched input 'assign' expecting {<EOF>, 'ref_spec:', 'p'} assign (resid 12 and name HA) (resid 24 and name HN) 3.0 0.7 0.7 ^^^^^^ The restraint file '02_ambiguous.assign (2_02_ambiguous.assign)' (ARIA) looks like an XPLOR-NIH/CNS restraint file, which has distance restraints. Did you accidentally select wrong format? Please re-upload the restraint file.

Observed source/consistency failures:

- files/03_distance.tbl:1: distance 45.613 A exceeds upper bound 5.000 A

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:04:53.380962+00:00', 'detail': 'error; errors=2, warnings=2', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'failed'}

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Obtain a complete original producer export and its matching molecular context; resolve dialect/numbering before attributing native rejection to the converter.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_ambiguous.assign: restraint geometry and atom mapping
- files/03_distance.tbl:2: ambiguous-restraint averaging and geometry

### multi-aria-nmrview

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `2b6ff56c92d3425b85d3392c7a7395b66660cfe53d377d0d83c1812e41ec4742`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-cns`): CNS assign/OR distance subset. SHA-256 `d0eb12c028f2a75641463e5942489a2456cf26db0f41468d6590d42ae5807415`.
- `files/03_peaks.xml` (`nm-pea-any`): XML well-formedness (not schema or producer conformance); ARIA required observation elements. SHA-256 `08b2cc79347575849b5d33239502777d9fb9c727d94645ff427e158ca3297450`.
- `files/04_example.xpk` (`nm-pea-any`): NMRView header structure. SHA-256 `dbcdfcc00954fbb2b1c2aa4045a0a197e38196201cd071ed00a75ecdf3d6e2bf`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_distance.tbl:1: distance 45.613 A exceeds upper bound 5.000 A

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:05:00.012606+00:00', 'detail': 'warning; errors=0, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl:2: ambiguous-restraint averaging and geometry

### multi-aria-xml

Verdict: **unverified**. Purpose: positive-intent candidate. Manifest SHA-256: `6d9eaca974e08aa49708d2e4fbabdbd06980b17703ee1b99d2796e1bcf65ffcc`.

Native: **blocked**, errors: not executed. Runner: `blocked`; prerequisite: `pinned-target-capability-disposition`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_ambiguous.assign` (`nm-res-ari`): no independently supported syntax profile. SHA-256 `c293c940270822c2c2054f78a70a2075efcae92b175647f9f3938881b3b0089c`.
- `files/03_distance_restraints.xml` (`nm-res-ari`): XML well-formedness (not schema or producer conformance). SHA-256 `b6ef3b33fe7d5b500497405ea3d994a520f31fdcdd20e503282ceca4c93e56d6`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- None established by the implemented subset.

Remaining evidence / next actions:

- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Resolve the recorded execution prerequisite: pinned-target-capability-disposition.
- Obtain a complete original producer export and its matching molecular context; resolve dialect/numbering before attributing native rejection to the converter.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_ambiguous.assign: restraint geometry and atom mapping
- files/03_distance_restraints.xml: restraint geometry and atom mapping

### multi-ccpn-ponderosa

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `2f78e15c6530f6f282d016b8c239d901e78caa8291ab033913e9281a981d75c9`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-cns`): CNS assign/OR distance subset. SHA-256 `d0eb12c028f2a75641463e5942489a2456cf26db0f41468d6590d42ae5807415`.
- `files/03_peaklist.txt` (`nm-pea-any`): no independently supported syntax profile. SHA-256 `64a6dd6d9976ae621495d9ad30c27739832d3a0fa3f10e818b039d61a961309e`.
- `files/04_peaks.list` (`nm-pea-any`): no independently supported syntax profile. SHA-256 `aaca8c5fd0e4999dbdb0fd3538389e2ab21dff0727a7601f0d5bcc9f4e2da132`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_distance.tbl:1: distance 45.613 A exceeds upper bound 5.000 A

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:05:06.792847+00:00', 'detail': 'warning; errors=0, warnings=2', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl:2: ambiguous-restraint averaging and geometry

### multi-cyana-noa

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `cd662e67031229fb62044d6fe698e618b43ed60563fed477e945aec1dd231901`.

Native: **blocked**, errors: not executed. Runner: `blocked`; prerequisite: `pinned-target-capability-disposition`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_upper.upl` (`nm-res-cya`): CYANA upper-distance row subset. SHA-256 `1c06de7b6bf9364c8e1a962841a194054eb79142068d2a9a53ddfd95e51d2096`.
- `files/03_cycle7.noa` (`nm-res-cya`): no independently supported syntax profile. SHA-256 `508305e1ca7adca67b608dd8df0bae9d0ae83cb7b966b07258c9d23be1d2aa1f`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_upper.upl:1: distance 45.613 A exceeds upper bound 5.000 A
- files/02_upper.upl:2: distance 68.416 A exceeds upper bound 4.500 A

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Resolve the recorded execution prerequisite: pinned-target-capability-disposition.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/03_cycle7.noa: restraint geometry and atom mapping

### multi-cyana-upper-lower

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `07c48c476290a97b21f9d9e134107e9e53f2a513242c267696af6184c2fb3cfc`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_upper.upl` (`nm-res-cya`): CYANA upper-distance row subset. SHA-256 `1c06de7b6bf9364c8e1a962841a194054eb79142068d2a9a53ddfd95e51d2096`.
- `files/03_lower.lol` (`nm-res-cya`): no independently supported syntax profile. SHA-256 `ba8049e79b5669b5aa4f8fd4283b2f363c2089a9b6f6ff01de1f8cb17a845688`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_upper.upl:1: distance 45.613 A exceeds upper bound 5.000 A
- files/02_upper.upl:2: distance 68.416 A exceeds upper bound 4.500 A

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:05:13.577785+00:00', 'detail': 'warning; errors=0, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/03_lower.lol: restraint geometry and atom mapping

### multi-nmrpipe-pipp

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `2c4726a592630322692d844d641cc13ebcf790118da029ecb8cbf300d64c0c10`.

Native: **blocked**, errors: not executed. Runner: `blocked`; prerequisite: `verified-pipp-peak-reader`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-cns`): CNS assign/OR distance subset. SHA-256 `d0eb12c028f2a75641463e5942489a2456cf26db0f41468d6590d42ae5807415`.
- `files/03_peaks.tab` (`nm-pea-any`): documented NMRPipe-family column names, row widths and numeric types. SHA-256 `c3e1c468eeb6f8ee7361e941b500d149e6525259472f91a988e4559e7a53cc1c`.
- `files/04_peaks.pck` (`nm-pea-any`): no independently supported syntax profile. SHA-256 `271df612e486cc12d5a27a454c6fe681d43e8c771acf3c4019d986e7200a98b3`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_distance.tbl:1: distance 45.613 A exceeds upper bound 5.000 A

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Resolve the recorded execution prerequisite: verified-pipp-peak-reader.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl:2: ambiguous-restraint averaging and geometry

### multi-xeasy-sparky

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `abde86c0799a810f8a693207c4b425e4e9ce2905d548fbfa32c2b37f5eac313b`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-cns`): CNS assign/OR distance subset. SHA-256 `d0eb12c028f2a75641463e5942489a2456cf26db0f41468d6590d42ae5807415`.
- `files/03_noesy.peaks` (`nm-pea-any`): XEASY 3D header, row width, finite positions and volume. SHA-256 `16dee2a70d02a85da1b118747456ce6a4ac6714aca05591fc999e1a0da1b6127`.
- `files/04_peaks.list` (`nm-pea-any`): no independently supported syntax profile. SHA-256 `bc3962f22cbb3273365d936dec1791b03a0911800803461ed7ebb421dc9f00f7`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_distance.tbl:1: distance 45.613 A exceeds upper bound 5.000 A

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:05:20.778792+00:00', 'detail': 'warning; errors=0, warnings=2', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl:2: ambiguous-restraint averaging and geometry

### multi-xplor-cns

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `af69b33eaa40f4d90f989f158065023740889931767caf12ef216f34b02e16fe`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-xpl`): no independently supported syntax profile. SHA-256 `1002bb6bacf6c24fa9bb2a9c627d6d9255dcaf68a6cd8db5ebb3597f00fd0e13`.
- `files/03_distance.tbl` (`nm-res-cns`): CNS assign/OR distance subset. SHA-256 `d0eb12c028f2a75641463e5942489a2456cf26db0f41468d6590d42ae5807415`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/03_distance.tbl:1: distance 45.613 A exceeds upper bound 5.000 A

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- Unsupported CNS selection; no preservation claim: (segid A and resid 12 and name HB#)

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Establish wildcard membership, pseudoatom/ambiguity and averaging rules independently, then extend the checker; lack of checker support is not invalid syntax.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl: Unsupported CNS selection; no preservation claim: (segid A and resid 12 and name HB#)
- files/03_distance.tbl:2: ambiguous-restraint averaging and geometry

### negative-peak-malformed-xml

Verdict: **failed**. Purpose: intentional negative control. Manifest SHA-256: `c11ad4853cb570357345040bc523db459127928855b5e6b9f90ea4129d4a681c`.

Native: **error**, errors: 2. Runner: `failed`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-cns`): CNS assign/OR distance subset. SHA-256 `d0eb12c028f2a75641463e5942489a2456cf26db0f41468d6590d42ae5807415`.
- `files/03_malformed_xml.xml` (`nm-pea-any`): XML well-formedness. SHA-256 `aaa491351329b72889bcd347c6f31fb3805236a1b8f699effb34b808b5c664e5`.

Native error attribution (phase occurrences retained):

- C_8000001_nmr-data-str_deposit.json / format_issue: The spectral peak list file '3_03_malformed_xml.xml' looks like a TOPSPIN spectral peak list file. Please re-upload the spectral peak list file. The following issues need to be fixed before re-upload. [Syntax error as a TOPSPIN spectral peak list file] line 3:0 mismatched input '<EOF>' expecting '<'
- C_8000001_nmr-data-str_merge.json / format_issue: The spectral peak list file '3_03_malformed_xml.xml' looks like a TOPSPIN spectral peak list file. Please re-upload the spectral peak list file. The following issues need to be fixed before re-upload. [Syntax error as a TOPSPIN spectral peak list file] line 3:0 mismatched input '<EOF>' expecting '<'

Observed source/consistency failures:

- files/02_distance.tbl:1: distance 45.613 A exceeds upper bound 5.000 A
- files/03_malformed_xml.xml: Malformed XML: mismatched tag: line 2, column 47

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:05:34.301313+00:00', 'detail': 'error; errors=2, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'failed'}
- evidence: Native internal error diagnostics prevent a clean execution claim

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Qualify this as a rejection/diagnostic control, not a positive deposition: isolate the intended fault and prove exact diagnostic attribution with independently valid auxiliaries.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl:2: ambiguous-restraint averaging and geometry

### negative-restraint-ambiguous

Verdict: **unverified**. Purpose: intentional negative control. Manifest SHA-256: `c538d6dc8925a1194460daa1534616602d2557810da7914a3b84f0fde65f53af`.

Native: **error**, errors: 1. Runner: `failed`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_headerless_ambiguous_table.txt` (`nm-res-oth`): no independently supported syntax profile. SHA-256 `403529c25b4f1b53c2a3f512206e22bce20e9f5a4ea2eb60e2a2fa31f2a19584`.

Native error attribution (phase occurrences retained):

- C_8000001_nmr-data-str_merge.json / content_mismatch: The restraint file '02_headerless_ambiguous_table.txt (2_02_headerless_ambiguous_table.txt)' (other) looks like an XEASY PROT assignment file, which has . Did you accidentally select wrong format? Please re-upload the restraint file. Even assuming that the format is the 'XEASY', the following issues need to be fixed. [Syntax error as an XEASY PROT assignment file] line 1:3 mismatched input 'HA' expecting Float 12 HA 24 HN 3.0 1.8 5.0    ^^

Observed source/consistency failures:

- None established by the implemented subset.

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:05:41.020287+00:00', 'detail': 'error; errors=1, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'failed'}
- evidence: Native internal error diagnostics prevent a clean execution claim

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Qualify this as a rejection/diagnostic control, not a positive deposition: isolate the intended fault and prove exact diagnostic attribution with independently valid auxiliaries.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_headerless_ambiguous_table.txt: restraint geometry and atom mapping

### peak-aria

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `f08bf563afbb705b4b3c018b8472cbc393d575f91e71a145bc7aed23893fafb9`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-cns`): CNS assign/OR distance subset. SHA-256 `d0eb12c028f2a75641463e5942489a2456cf26db0f41468d6590d42ae5807415`.
- `files/03_peaks.xml` (`nm-pea-any`): XML well-formedness (not schema or producer conformance); ARIA required observation elements. SHA-256 `08b2cc79347575849b5d33239502777d9fb9c727d94645ff427e158ca3297450`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_distance.tbl:1: distance 45.613 A exceeds upper bound 5.000 A

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:05:48.141487+00:00', 'detail': 'warning; errors=0, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl:2: ambiguous-restraint averaging and geometry

### peak-ccpn

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `3d592062de32a2c1953b20800fa65d909a37864113dbb0424da7836d4b0c23ab`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-cns`): CNS assign/OR distance subset. SHA-256 `d0eb12c028f2a75641463e5942489a2456cf26db0f41468d6590d42ae5807415`.
- `files/03_peaklist.txt` (`nm-pea-any`): no independently supported syntax profile. SHA-256 `64a6dd6d9976ae621495d9ad30c27739832d3a0fa3f10e818b039d61a961309e`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_distance.tbl:1: distance 45.613 A exceeds upper bound 5.000 A

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:05:54.879055+00:00', 'detail': 'warning; errors=0, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl:2: ambiguous-restraint averaging and geometry

### peak-nmrpipe

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `f0a4807a4fdfda2fb5049f4f407ebb1c4efa32bd3d274fb57f6a29b28580de06`.

Native: **warning**, errors: 1. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-cns`): CNS assign/OR distance subset. SHA-256 `d0eb12c028f2a75641463e5942489a2456cf26db0f41468d6590d42ae5807415`.
- `files/03_peaks.tab` (`nm-pea-any`): documented NMRPipe-family column names, row widths and numeric types. SHA-256 `c3e1c468eeb6f8ee7361e941b500d149e6525259472f91a988e4559e7a53cc1c`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_distance.tbl:1: distance 45.613 A exceeds upper bound 5.000 A

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:06:01.635966+00:00', 'detail': 'warning; errors=1, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}
- evidence: Native internal error diagnostics prevent a clean execution claim

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl:2: ambiguous-restraint averaging and geometry

### peak-nmrview

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `b6167305657db8cc1ef40ec10d5ed66659e6f1d4f7030159adf6995cdb163dea`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-cns`): CNS assign/OR distance subset. SHA-256 `d0eb12c028f2a75641463e5942489a2456cf26db0f41468d6590d42ae5807415`.
- `files/03_example.xpk` (`nm-pea-any`): NMRView header structure. SHA-256 `dbcdfcc00954fbb2b1c2aa4045a0a197e38196201cd071ed00a75ecdf3d6e2bf`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_distance.tbl:1: distance 45.613 A exceeds upper bound 5.000 A

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:06:08.403635+00:00', 'detail': 'warning; errors=0, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl:2: ambiguous-restraint averaging and geometry

### peak-pipp

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `803d9b61bd60c4f33c82532e947f35fd2787967061d1d9d4474ac8586d29a25d`.

Native: **blocked**, errors: not executed. Runner: `blocked`; prerequisite: `verified-pipp-peak-reader`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-cns`): CNS assign/OR distance subset. SHA-256 `d0eb12c028f2a75641463e5942489a2456cf26db0f41468d6590d42ae5807415`.
- `files/03_peaks.pck` (`nm-pea-any`): no independently supported syntax profile. SHA-256 `271df612e486cc12d5a27a454c6fe681d43e8c771acf3c4019d986e7200a98b3`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_distance.tbl:1: distance 45.613 A exceeds upper bound 5.000 A

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Resolve the recorded execution prerequisite: verified-pipp-peak-reader.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl:2: ambiguous-restraint averaging and geometry

### peak-ponderosa

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `6437d8a639913fc3c701579ee23235bb9d188c810aa2c0bdffe07fc41f664279`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-cns`): CNS assign/OR distance subset. SHA-256 `d0eb12c028f2a75641463e5942489a2456cf26db0f41468d6590d42ae5807415`.
- `files/03_peaks.list` (`nm-pea-any`): no independently supported syntax profile. SHA-256 `aaca8c5fd0e4999dbdb0fd3538389e2ab21dff0727a7601f0d5bcc9f4e2da132`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_distance.tbl:1: distance 45.613 A exceeds upper bound 5.000 A

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:06:15.041336+00:00', 'detail': 'warning; errors=0, warnings=4', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl:2: ambiguous-restraint averaging and geometry

### peak-sparky

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `03af62fed8944d377e3aa6a0bea79d436d0169e22415c24894924b32de477bd1`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-cns`): CNS assign/OR distance subset. SHA-256 `d0eb12c028f2a75641463e5942489a2456cf26db0f41468d6590d42ae5807415`.
- `files/03_peaks.list` (`nm-pea-any`): no independently supported syntax profile. SHA-256 `bc3962f22cbb3273365d936dec1791b03a0911800803461ed7ebb421dc9f00f7`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_distance.tbl:1: distance 45.613 A exceeds upper bound 5.000 A

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:06:21.822335+00:00', 'detail': 'warning; errors=0, warnings=2', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl:2: ambiguous-restraint averaging and geometry

### peak-xeasy

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `e422b4253d945bbfd045ab90d21c559608577c7835e51568a81e68f8f31a5c46`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-cns`): CNS assign/OR distance subset. SHA-256 `d0eb12c028f2a75641463e5942489a2456cf26db0f41468d6590d42ae5807415`.
- `files/03_noesy.peaks` (`nm-pea-any`): XEASY 3D header, row width, finite positions and volume. SHA-256 `16dee2a70d02a85da1b118747456ce6a4ac6714aca05591fc999e1a0da1b6127`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_distance.tbl:1: distance 45.613 A exceeds upper bound 5.000 A

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:06:28.505042+00:00', 'detail': 'warning; errors=0, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl:2: ambiguous-restraint averaging and geometry

### reader-selector-aria

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `9ffeafa0b83496c98a94b87d1b872f3cfbd6fb4c5179eaecbf7688849d8df2ef`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-cns`): CNS assign/OR distance subset. SHA-256 `d0eb12c028f2a75641463e5942489a2456cf26db0f41468d6590d42ae5807415`.
- `files/03_peaks.xml` (`nm-pea-ari`): XML well-formedness (not schema or producer conformance); ARIA required observation elements. SHA-256 `08b2cc79347575849b5d33239502777d9fb9c727d94645ff427e158ca3297450`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_distance.tbl:1: distance 45.613 A exceeds upper bound 5.000 A

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:06:35.143506+00:00', 'detail': 'warning; errors=0, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl:2: ambiguous-restraint averaging and geometry

### reader-selector-ccpn

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `4f91804e50c0f91362ff91692de84dd01b472b3cb2b3f5e524d2f59c4247e6fb`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-cns`): CNS assign/OR distance subset. SHA-256 `d0eb12c028f2a75641463e5942489a2456cf26db0f41468d6590d42ae5807415`.
- `files/03_peaklist.txt` (`nm-pea-ccp`): no independently supported syntax profile. SHA-256 `64a6dd6d9976ae621495d9ad30c27739832d3a0fa3f10e818b039d61a961309e`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_distance.tbl:1: distance 45.613 A exceeds upper bound 5.000 A

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:06:41.756543+00:00', 'detail': 'warning; errors=0, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl:2: ambiguous-restraint averaging and geometry

### reader-selector-nmrpipe

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `e5ce13dfddc8ce4bae1462362650267c9be3646f1f81ee28221925f6180c6dfe`.

Native: **warning**, errors: 1. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-cns`): CNS assign/OR distance subset. SHA-256 `d0eb12c028f2a75641463e5942489a2456cf26db0f41468d6590d42ae5807415`.
- `files/03_peaks.tab` (`nm-pea-pip`): documented NMRPipe-family column names, row widths and numeric types. SHA-256 `c3e1c468eeb6f8ee7361e941b500d149e6525259472f91a988e4559e7a53cc1c`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_distance.tbl:1: distance 45.613 A exceeds upper bound 5.000 A

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:06:48.455399+00:00', 'detail': 'warning; errors=1, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}
- evidence: Native internal error diagnostics prevent a clean execution claim

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl:2: ambiguous-restraint averaging and geometry

### reader-selector-nmrview

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `fcc793fe3a86c9ecc46c0001df6535f5d20607c986e8740bbd924f6d3f7cbbe6`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-cns`): CNS assign/OR distance subset. SHA-256 `d0eb12c028f2a75641463e5942489a2456cf26db0f41468d6590d42ae5807415`.
- `files/03_example.xpk` (`nm-pea-vie`): NMRView header structure. SHA-256 `dbcdfcc00954fbb2b1c2aa4045a0a197e38196201cd071ed00a75ecdf3d6e2bf`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_distance.tbl:1: distance 45.613 A exceeds upper bound 5.000 A

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:06:55.229402+00:00', 'detail': 'warning; errors=0, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl:2: ambiguous-restraint averaging and geometry

### reader-selector-pipp

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `2867fd22e8c838f486510ea08191b04766cf67dbc4b9bf403a2a5c7913876b3a`.

Native: **blocked**, errors: not executed. Runner: `blocked`; prerequisite: `verified-pipp-peak-reader`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-cns`): CNS assign/OR distance subset. SHA-256 `d0eb12c028f2a75641463e5942489a2456cf26db0f41468d6590d42ae5807415`.
- `files/03_peaks.pck` (`nm-pea-any`): no independently supported syntax profile. SHA-256 `271df612e486cc12d5a27a454c6fe681d43e8c771acf3c4019d986e7200a98b3`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_distance.tbl:1: distance 45.613 A exceeds upper bound 5.000 A

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Resolve the recorded execution prerequisite: verified-pipp-peak-reader.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl:2: ambiguous-restraint averaging and geometry

### reader-selector-ponderosa

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `d8ff2fa6246ff90c17ac22fc0f33797a85ca30b7b7d7ec74b3b69c10bb027698`.

Native: **warning**, errors: 1. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-cns`): CNS assign/OR distance subset. SHA-256 `d0eb12c028f2a75641463e5942489a2456cf26db0f41468d6590d42ae5807415`.
- `files/03_peaks.list` (`nm-pea-pon`): no independently supported syntax profile. SHA-256 `aaca8c5fd0e4999dbdb0fd3538389e2ab21dff0727a7601f0d5bcc9f4e2da132`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_distance.tbl:1: distance 45.613 A exceeds upper bound 5.000 A

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:07:01.878113+00:00', 'detail': 'warning; errors=1, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}
- evidence: Native internal error diagnostics prevent a clean execution claim

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl:2: ambiguous-restraint averaging and geometry

### reader-selector-sparky

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `ac266c0b7d13ea9b9e71cd0cc6c81e398bbce4a7810336300d4ddfda3fa118a8`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-cns`): CNS assign/OR distance subset. SHA-256 `d0eb12c028f2a75641463e5942489a2456cf26db0f41468d6590d42ae5807415`.
- `files/03_peaks.list` (`nm-pea-spa`): no independently supported syntax profile. SHA-256 `bc3962f22cbb3273365d936dec1791b03a0911800803461ed7ebb421dc9f00f7`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_distance.tbl:1: distance 45.613 A exceeds upper bound 5.000 A

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:07:08.669792+00:00', 'detail': 'warning; errors=0, warnings=2', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl:2: ambiguous-restraint averaging and geometry

### reader-selector-xeasy

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `4c8c40e0c14908e1ce06372e224efb1adb66b63d5e05062e0aa44db439e8987b`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-cns`): CNS assign/OR distance subset. SHA-256 `d0eb12c028f2a75641463e5942489a2456cf26db0f41468d6590d42ae5807415`.
- `files/03_noesy.peaks` (`nm-pea-xea`): XEASY 3D header, row width, finite positions and volume. SHA-256 `16dee2a70d02a85da1b118747456ce6a4ac6714aca05591fc999e1a0da1b6127`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_distance.tbl:1: distance 45.613 A exceeds upper bound 5.000 A

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:07:15.285020+00:00', 'detail': 'warning; errors=0, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl:2: ambiguous-restraint averaging and geometry

### restraint-amber

Verdict: **unverified**. Purpose: positive-intent candidate. Manifest SHA-256: `7f8918bdab42b06c61b5b2c40f2957d2633a996888c0dd2222187b05e87a4013`.

Native: **blocked**, errors: not executed. Runner: `blocked`; prerequisite: `verified-topology-mapping`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.rst` (`nm-res-amb`): no independently supported syntax profile. SHA-256 `6dc39e7aededc02892680c018a5fc1599cc1732df9ad202828fbe63bd2a3b92c`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- None established by the implemented subset.

Remaining evidence / next actions:

- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Resolve the recorded execution prerequisite: verified-topology-mapping.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.rst: restraint geometry and atom mapping

### restraint-aria

Verdict: **unverified**. Purpose: positive-intent candidate. Manifest SHA-256: `375d460ef47d9685dd2f4aa581f424956e32fba09757c7e6bd5fb325525ab935`.

Native: **error**, errors: 4. Runner: `failed`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_ambiguous.assign` (`nm-res-ari`): no independently supported syntax profile. SHA-256 `c293c940270822c2c2054f78a70a2075efcae92b175647f9f3938881b3b0089c`.

Native error attribution (phase occurrences retained):

- C_8000001_nmr-data-str_deposit.json / format_issue: Could not interpret '02_ambiguous.assign (2_02_ambiguous.assign)' as an ARIA restraint file: [Syntax error] line 2:7 token recognition error at: assign (resid 12 and name HA) (resid 24 and name HN) 3.0 0.7 0.7        ^ [Syntax error] line 2:0 mismatched input 'assign' expecting {<EOF>, 'ref_spec:', 'p'} assign (resid 12 and name HA) (resid 24 and name HN) 3.0 0.7 0.7 ^^^^^^ The restraint file '02_ambiguous.assign (2_02_ambiguous.assign)' (ARIA) looks like an XPLOR-NIH/CNS restraint file, which has distance restraints. Did you accidentally select wrong format? Please re-upload the restraint file.
- C_8000001_nmr-data-str_merge.json / format_issue: Could not interpret '02_ambiguous.assign (2_02_ambiguous.assign)' as an ARIA restraint file: [Syntax error] line 2:7 token recognition error at: assign (resid 12 and name HA) (resid 24 and name HN) 3.0 0.7 0.7        ^ [Syntax error] line 2:0 mismatched input 'assign' expecting {<EOF>, 'ref_spec:', 'p'} assign (resid 12 and name HA) (resid 24 and name HN) 3.0 0.7 0.7 ^^^^^^ The restraint file '02_ambiguous.assign (2_02_ambiguous.assign)' (ARIA) looks like an XPLOR-NIH/CNS restraint file, which has distance restraints. Did you accidentally select wrong format? Please re-upload the restraint file.
- C_8000001_nmr-data-str_merge.json / missing_mandatory_content: Deposition of restraints used for the structure determination is mandatory. Please verify uploaded restraint file, '2_02_ambiguous.assign', is consistent with the coordinates and re-upload valid restraint file(s).
- C_8000001_nmr-data-str_merge.json / content_mismatch: The restraint file is not recognized properly nm-res-ari. Please fix the file so that it conforms to the format specifications.

Observed source/consistency failures:

- None established by the implemented subset.

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:07:21.904875+00:00', 'detail': 'error; errors=4, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'failed'}
- evidence: Native internal error diagnostics prevent a clean execution claim

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Obtain a complete original producer export and its matching molecular context; resolve dialect/numbering before attributing native rejection to the converter.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_ambiguous.assign: restraint geometry and atom mapping

### restraint-biosym

Verdict: **unverified**. Purpose: positive-intent candidate. Manifest SHA-256: `73116539009ec4ecd90a6f0ffd3c8bd03ff7f20e40604c84d2d5eb304737c3c5`.

Native: **error**, errors: 4. Runner: `failed`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_insight_ii.txt` (`nm-res-bio`): no independently supported syntax profile. SHA-256 `834eb5524c03c1d2be07a7c10ce074bcca77ee19588e2139c3bae9c5fbc3d67c`.

Native error attribution (phase occurrences retained):

- C_8000001_nmr-data-str_deposit.json / format_issue: Could not interpret '02_insight_ii.txt (2_02_insight_ii.txt)' as a BIOSYM restraint file: [Syntax error] line 2:0 token recognition error at: NOE 12 ALA HA 24 GLY HN 1.80 5.00 ^ [Syntax error] line 2:4 mismatched input '12' expecting {<EOF>, Real, Atom_selection, Ordinal, 'restraint'} NOE 12 ALA HA 24 GLY HN 1.80 5.00     ^^
- C_8000001_nmr-data-str_merge.json / format_issue: Could not interpret '02_insight_ii.txt (2_02_insight_ii.txt)' as a BIOSYM restraint file: [Syntax error] line 2:0 token recognition error at: NOE 12 ALA HA 24 GLY HN 1.80 5.00 ^ [Syntax error] line 2:4 mismatched input '12' expecting {<EOF>, Real, Atom_selection, Ordinal, 'restraint'} NOE 12 ALA HA 24 GLY HN 1.80 5.00     ^^
- C_8000001_nmr-data-str_merge.json / missing_mandatory_content: Deposition of restraints used for the structure determination is mandatory. Please verify uploaded restraint file, '2_02_insight_ii.txt', is consistent with the coordinates and re-upload valid restraint file(s).
- C_8000001_nmr-data-str_merge.json / content_mismatch: The restraint file is not recognized properly nm-res-bio. Please fix the file so that it conforms to the format specifications.

Observed source/consistency failures:

- None established by the implemented subset.

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:07:28.610960+00:00', 'detail': 'error; errors=4, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'failed'}
- evidence: Native internal error diagnostics prevent a clean execution claim

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Obtain a complete original producer export and its matching molecular context; resolve dialect/numbering before attributing native rejection to the converter.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_insight_ii.txt: restraint geometry and atom mapping

### restraint-charmm

Verdict: **unverified**. Purpose: positive-intent candidate. Manifest SHA-256: `238905da5d3c48e216d79f9d1d67459caa756b2f7ee60c87e675615c19daee24`.

Native: **blocked**, errors: not executed. Runner: `blocked`; prerequisite: `verified-topology-mapping`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_noe.str` (`nm-res-cha`): no independently supported syntax profile. SHA-256 `4b8c9afded74b8244b9ba7430e01ce0352fcd92c15e0d08f1b569d0684b10dcd`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- None established by the implemented subset.

Remaining evidence / next actions:

- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Resolve the recorded execution prerequisite: verified-topology-mapping.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_noe.str: restraint geometry and atom mapping

### restraint-cns

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `b9d58fc0ebad741bd8157b9432b30adcca16b27109e9ef2c11b5ca46ed91e6e7`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-cns`): CNS assign/OR distance subset. SHA-256 `d0eb12c028f2a75641463e5942489a2456cf26db0f41468d6590d42ae5807415`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_distance.tbl:1: distance 45.613 A exceeds upper bound 5.000 A

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:07:34.754461+00:00', 'detail': 'warning; errors=0, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl:2: ambiguous-restraint averaging and geometry

### restraint-cyana

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `ba4dcf2b2cd83314554656967bf2d0f201b1c549cfed9d37de1a348e93559972`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_upper.upl` (`nm-res-cya`): CYANA upper-distance row subset. SHA-256 `1c06de7b6bf9364c8e1a962841a194054eb79142068d2a9a53ddfd95e51d2096`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_upper.upl:1: distance 45.613 A exceeds upper bound 5.000 A
- files/02_upper.upl:2: distance 68.416 A exceeds upper bound 4.500 A

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:07:41.458823+00:00', 'detail': 'warning; errors=0, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established

### restraint-dynamo

Verdict: **unverified**. Purpose: positive-intent candidate. Manifest SHA-256: `03f5cb0d136e7eb5c7711f4d07b771b343129308ee9be388b29a87fc8c10b7ac`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_noes.tab` (`nm-res-dyn`): documented NMRPipe-family column names, row widths and numeric types. SHA-256 `9307f252cb81804830b1fa01e745c2ede43279287e157ea250d00b06a16a6584`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- None established by the implemented subset.

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:07:48.069488+00:00', 'detail': 'warning; errors=0, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_noes.tab: restraint geometry and atom mapping

### restraint-gromacs

Verdict: **unverified**. Purpose: positive-intent candidate. Manifest SHA-256: `e8ad89d5c48bb1fc0c8ef2883e9f5a0101ff687795a4a7e975b68b07721c21dc`.

Native: **blocked**, errors: not executed. Runner: `blocked`; prerequisite: `verified-topology-mapping`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.itp` (`nm-res-gro`): no independently supported syntax profile. SHA-256 `3ab85c5ab98858867d212ddd3c404e3d36e708b44ef14bbe63b461f4d6513138`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- None established by the implemented subset.

Remaining evidence / next actions:

- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Resolve the recorded execution prerequisite: verified-topology-mapping.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.itp: restraint geometry and atom mapping

### restraint-isd

Verdict: **unverified**. Purpose: positive-intent candidate. Manifest SHA-256: `744be46bc0d266cf3a965a7a02e9271a894c6c6165538799613447ac1292b96e`.

Native: **error**, errors: 4. Runner: `failed`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.txt` (`nm-res-isd`): no independently supported syntax profile. SHA-256 `542d01d9691b3462eefd20b2b454cda9cc5bbc46483cf9d660299cccf22b45e1`.

Native error attribution (phase occurrences retained):

- C_8000001_nmr-data-str_deposit.json / format_issue: Could not interpret '02_distance.txt (2_02_distance.txt)' as an ISD restraint file: [Syntax error] line 2:3 token recognition error at: 12 ALA HA 24 GLY HN 1.80 5.00    ^^^^ [Syntax error] line 2:0 mismatched input '12' expecting {<EOF>, Distance} 12 ALA HA 24 GLY HN 1.80 5.00 ^^ The restraint file '02_distance.txt (2_02_distance.txt)' (ISD) looks like a CYANA restraint file, which has distance restraints. Did you accidentally select wrong format? Please re-upload the restraint file.
- C_8000001_nmr-data-str_merge.json / format_issue: Could not interpret '02_distance.txt (2_02_distance.txt)' as an ISD restraint file: [Syntax error] line 2:3 token recognition error at: 12 ALA HA 24 GLY HN 1.80 5.00    ^^^^ [Syntax error] line 2:0 mismatched input '12' expecting {<EOF>, Distance} 12 ALA HA 24 GLY HN 1.80 5.00 ^^ The restraint file '02_distance.txt (2_02_distance.txt)' (ISD) looks like a CYANA restraint file, which has distance restraints. Did you accidentally select wrong format? Please re-upload the restraint file.
- C_8000001_nmr-data-str_merge.json / missing_mandatory_content: Deposition of restraints used for the structure determination is mandatory. Please verify uploaded restraint file, '2_02_distance.txt', is consistent with the coordinates and re-upload valid restraint file(s).
- C_8000001_nmr-data-str_merge.json / content_mismatch: The restraint file is not recognized properly nm-res-isd. Please fix the file so that it conforms to the format specifications.

Observed source/consistency failures:

- None established by the implemented subset.

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:07:54.685078+00:00', 'detail': 'error; errors=4, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'failed'}
- evidence: Native internal error diagnostics prevent a clean execution claim

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Obtain a complete original producer export and its matching molecular context; resolve dialect/numbering before attributing native rejection to the converter.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.txt: restraint geometry and atom mapping

### restraint-pales

Verdict: **unverified**. Purpose: positive-intent candidate. Manifest SHA-256: `9a1625490ebd47168462ec26ba64930aec0ecc32899bd331872c5cacdc837a2d`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_rdc.tbl` (`nm-res-dyn`): documented NMRPipe-family column names, row widths and numeric types. SHA-256 `aee5d7f0501d8cb45e0a8320a6b033a94440e140301b6c12600a2785f25b83b2`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- None established by the implemented subset.

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:08:01.369218+00:00', 'detail': 'warning; errors=0, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Supply the matching alignment medium/tensor and independently verify RDC units, errors, weights and atom identities.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_rdc.tbl: restraint geometry and atom mapping

### restraint-rosetta

Verdict: **unverified**. Purpose: positive-intent candidate. Manifest SHA-256: `d1810d1fd0287000f9e25d382dce61b1e30a9262473caa8ca447a28d0ce6b467`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_constraints.cst` (`nm-res-ros`): no independently supported syntax profile. SHA-256 `e6e34cdda614067971185d41f2de385a05e7efa412fdcfe207a70bd084aac7c7`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- None established by the implemented subset.

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:08:08.671081+00:00', 'detail': 'warning; errors=0, warnings=2', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_constraints.cst: restraint geometry and atom mapping

### restraint-sybyl

Verdict: **unverified**. Purpose: positive-intent candidate. Manifest SHA-256: `006144b4e6b37ec49b9723e614fa68326cf69733fb710fee2f395bea0ec605f8`.

Native: **error**, errors: 4. Runner: `failed`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_restraints.txt` (`nm-res-syb`): no independently supported syntax profile. SHA-256 `4b7db16a9568fa251df6281246d4ea18fdbbb687b23eabade350e6c2573dcfa4`.

Native error attribution (phase occurrences retained):

- C_8000001_nmr-data-str_deposit.json / format_issue: Could not interpret '02_restraints.txt (2_02_restraints.txt)' as a SYBYL restraint file: [Syntax error] line 2:0 token recognition error at: DISTANCE A:12:HA A:24:HN 1.80 5.00 ^^^^^^^^^ [Syntax error] line 2:11 mismatched input '12' expecting {<EOF>, 'ATOM1'} DISTANCE A:12:HA A:24:HN 1.80 5.00            ^^
- C_8000001_nmr-data-str_merge.json / format_issue: Could not interpret '02_restraints.txt (2_02_restraints.txt)' as a SYBYL restraint file: [Syntax error] line 2:0 token recognition error at: DISTANCE A:12:HA A:24:HN 1.80 5.00 ^^^^^^^^^ [Syntax error] line 2:11 mismatched input '12' expecting {<EOF>, 'ATOM1'} DISTANCE A:12:HA A:24:HN 1.80 5.00            ^^
- C_8000001_nmr-data-str_merge.json / missing_mandatory_content: Deposition of restraints used for the structure determination is mandatory. Please verify uploaded restraint file, '2_02_restraints.txt', is consistent with the coordinates and re-upload valid restraint file(s).
- C_8000001_nmr-data-str_merge.json / content_mismatch: The restraint file is not recognized properly nm-res-syb. Please fix the file so that it conforms to the format specifications.

Observed source/consistency failures:

- None established by the implemented subset.

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:08:16.307963+00:00', 'detail': 'error; errors=4, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'failed'}
- evidence: Native internal error diagnostics prevent a clean execution claim

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Obtain a complete original producer export and its matching molecular context; resolve dialect/numbering before attributing native rejection to the converter.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_restraints.txt: restraint geometry and atom mapping

### restraint-talos

Verdict: **unverified**. Purpose: positive-intent candidate. Manifest SHA-256: `dee8d1676cd1be0acb9eb8b14dc5d91d02ad00d1d487885d7a434757cdd722f6`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_pred.tab` (`nm-res-dyn`): documented NMRPipe-family column names, row widths and numeric types. SHA-256 `b21578e7edea586b42ef43e5cf55d9c135ffe15f5211d925ce7a7944858bdb65`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- None established by the implemented subset.

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:08:23.014901+00:00', 'detail': 'warning; errors=0, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Establish prediction provenance and the prediction-to-torsion-restraint convention, including class and uncertainty handling.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_pred.tab: restraint geometry and atom mapping

### restraint-xplor-nih

Verdict: **unverified**. Purpose: positive-intent candidate. Manifest SHA-256: `2d0ad90165eded5855bf9aff252f7324120f85e3bf0285437385f8d917ec5fc2`.

Native: **ok**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-xpl`): no independently supported syntax profile. SHA-256 `1002bb6bacf6c24fa9bb2a9c627d6d9255dcaf68a6cd8db5ebb3597f00fd0e13`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- None established by the implemented subset.

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- Unsupported CNS selection; no preservation claim: (segid A and resid 12 and name HB#)

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Establish wildcard membership, pseudoatom/ambiguity and averaging rules independently, then extend the checker; lack of checker support is not invalid syntax.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl: Unsupported CNS selection; no preservation claim: (segid A and resid 12 and name HB#)

### restraint-xplor-nih-cns

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `ff5452b6b47b31e95377da150b8c664e845a450e875fff6c03558994713ee1e6`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-xpl`): CNS assign/OR distance subset. SHA-256 `d0eb12c028f2a75641463e5942489a2456cf26db0f41468d6590d42ae5807415`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_distance.tbl:1: distance 45.613 A exceeds upper bound 5.000 A

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:08:36.713472+00:00', 'detail': 'warning; errors=0, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl:2: ambiguous-restraint averaging and geometry

### unified-nef11-onedep

Verdict: **unverified**. Purpose: positive-intent candidate. Manifest SHA-256: `32c4918b2baa382a0b8212573ac413ff6e9147f8d5a42f603b3e312375751fb7`.

Native: **ok**, errors: 0. Runner: `succeeded`.

- `files/00_two_residue_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `ef5f4234bc1f8f16816cff665d51bc576470091fb3c5f6ee3db03b7af5fbcb88`.
- `files/01_nef_1_1_minimal.nef` (`nm-uni-nef`): bounded STAR token and loop structure. SHA-256 `602c480233e2387943c11ad4b7e1c45d91ae6f9e5a354d172401383ef2c27b34`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- None established by the implemented subset.

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.


Remaining evidence / next actions:

- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established

### variant-aria-peak-documented

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `a41cf4eec6bca5e24e0b4968b607ec1330aa3de8af4ce0d19da4683e61fa99f0`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-cns`): CNS assign/OR distance subset. SHA-256 `d0eb12c028f2a75641463e5942489a2456cf26db0f41468d6590d42ae5807415`.
- `files/03_documented_aria_spectrum.xml` (`nm-pea-any`): XML well-formedness (not schema or producer conformance). SHA-256 `08b2cc79347575849b5d33239502777d9fb9c727d94645ff427e158ca3297450`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_distance.tbl:1: distance 45.613 A exceeds upper bound 5.000 A

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:08:49.484798+00:00', 'detail': 'warning; errors=0, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl:2: ambiguous-restraint averaging and geometry

### variant-dynamo-documented

Verdict: **unverified**. Purpose: positive-intent candidate. Manifest SHA-256: `6b7bd6b91c7b6d558179d9831d2c4078e3d0f960e80a67055fbe2116e3ab1355`.

Native: **warning**, errors: 0. Runner: `succeeded`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_documented_noes.tab` (`nm-res-dyn`): documented NMRPipe-family column names, row widths and numeric types. SHA-256 `9307f252cb81804830b1fa01e745c2ede43279287e157ea250d00b06a16a6584`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- None established by the implemented subset.

Supported record subset combined result: `False`. This includes the native-OK evidence gate and is not a scientific certificate.

- evidence: Validation not OK: {'at': '2026-10-30T17:08:56.081002+00:00', 'detail': 'warning; errors=0, warnings=1', 'instance': 'bmrb_local', 'stage': 'validation', 'state': 'warning'}

Strict shift-field accounting: **preserved**, 191 matched / 191 source / 191 output rows. Compared fields: id, entity_assembly_id, entity_id, comp_index_id, seq_id, comp_id, atom_id, atom_type, atom_isotope_number, val, val_err, ambiguity_code, assigned_chem_shift_list_id.

Unchecked output columns: ambiguity_set_id, assign_fig_of_merit, auth_asym_id, auth_atom_id, auth_comp_id, auth_seq_id, details, entry_id, occupancy, original_pdb_atom_name, original_pdb_residue_name, original_pdb_residue_no, original_pdb_strand_id, resonance_id.

Remaining evidence / next actions:

- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_documented_noes.tab: restraint geometry and atom mapping

### variant-sparky-ornament

Verdict: **failed**. Purpose: positive-intent candidate. Manifest SHA-256: `f8b06095d083f16fe5643766cbe28b12f7797287c1b7411a7c1f8cef7fda616f`.

Native: **blocked**, errors: not executed. Runner: `blocked`; prerequisite: `pinned-target-capability-disposition`.

- `files/00_reference_model.cif` (`co-cif`): CIF lexical structure using Gemmi. SHA-256 `4b679c7f57b48598d3f46f68db6b3c559e0cff222f9707717dfef8019f9d3880`.
- `files/01_reference_shifts.str` (`nm-shi`): bounded STAR token and loop structure. SHA-256 `071a0da7d5a8fefa6d2da0c1807663d9a65f4353eb21fd831cb056eff146c0a6`.
- `files/02_distance.tbl` (`nm-res-cns`): CNS assign/OR distance subset. SHA-256 `d0eb12c028f2a75641463e5942489a2456cf26db0f41468d6590d42ae5807415`.
- `files/03_ornament.save` (`nm-pea-any`): no independently supported syntax profile. SHA-256 `1ffacb534a3336ed3f775c3867683fe23c7095453291c1e8ede0cb3c93833f62`.

Native error attribution (phase occurrences retained):

- No native errors recorded; warnings remain in the retained phase reports.

Observed source/consistency failures:

- files/02_distance.tbl:1: distance 45.613 A exceeds upper bound 5.000 A

Remaining evidence / next actions:

- Replace the shared inventory geometry with an independently qualified matched bundle; preserve original observations and bounds and archive this snapshot.
- Establish physical validity and explicit atom/sequence correspondence for the constructed supporting model; it currently serves only as an inventory control.
- Resolve the recorded execution prerequisite: pinned-target-capability-disposition.
- Validate producer dialect, dimensional axes/units, observations and assignment correspondence, including legitimate unassigned peaks.
- Complete applicable source/output dictionaries and semantic accounting (units, uncertainties, ambiguity, identities, multiplicity and justified normalizations); retain every native warning disposition.

Other packet-specific unchecked properties:

- physical chemistry and ensemble quality
- restraints other than direct upper distances and peak/assignment correspondence
- generated reference is an atom inventory; physical model validity has not been established
- files/02_distance.tbl:2: ambiguous-restraint averaging and geometry
