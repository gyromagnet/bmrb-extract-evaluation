# Pre-review packet reconciliation (2026-11-10)

This report reconciles the November 5 acquisition snapshot against later downloaded
PDBj packet directories. **Downloaded means artifacts were retrieved, not scientific
acceptance.** All scientific review verdicts remain `not_reviewed`.

## Newly recognized downloaded routes

| Exact `upload_code` | Downloaded case | Result caveat |
| --- | --- | --- |
| `nm-res-amb`, `nm-aux-amb` | `6nom-study-amber` | Conversion completed; detailed report Warning; scientific review pending |
| `nm-res-gro`, `nm-aux-gro` | `6nom-study-gromacs-atom-map` | Retains [moleculetype]/[atoms] rather than rejected full [defaults] topology; scientific review pending |
| `nm-res-ros` | `6nom-study-rosetta` | Study-backed derived restraints; scientific review pending |
| `nm-pea-ari` | `6nom-aria-spectrum-derivative` | Measured peak positions/volumes, derived ARIA XML; assignment metadata remains in original |
| `nm-pea-ccp` | `6nom-native-ccpn` | Native CCPN peak data from matched 6NOM/BMRB 30561 set |
| `nm-pea-bar` | `8ep5-native-bare-peaks` | Native header-table input replacing incorrectly classified SPARKY specimen |
| `nm-aux-pdb` | `6nom-study-pdb-topology` | Separate PDB topology route; verify correspondence during scientific review |
| `nm-pea-pip` | `8sg2-native-nmrpipe-peaks` | Artifacts downloaded but detailed NMR report **Error** (Unparsed data). Keep as diagnostic, not clean positive control |

Historical blocked attempts remain listed under the **failed** column in
`format_coverage.csv`. Their entries are not erased when a successor is found.
The acquisition matrix now reflects these downloaded cases. The 35-row
`format_coverage.csv` is a targeted subset and **not** the entire 57-route
frontend acquisition obligation; avoid confusing the denominators.

## Assigned-shift blocker cluster

The following five route types have no downloaded positive example in the
review corpus, despite multiple real-source or traceable derivatives:

| Code | Cases examined | Known diagnostic |
| --- | --- | --- |
| `nm-shi-ari` | `nm-shi-ari`; `6nom-aria-shifts` | `convert_nmr_data` failed; detailed NMR report unavailable |
| `nm-shi-npi` | `ubiquitin-dynamo`; `ubiquitin-nmrpipe-shifts`; `6nom-nmrpipe-shifts` | Two conversion failures without report; shift-only case reported missing mandatory `_Atom_chem_shift` |
| `nm-shi-vie` | `nm-shi-vie`; `6nom-nmrview-shifts` | `convert_nmr_data` failed without detailed report |
| `nm-shi-pip` | `nm-shi-pip`; `6nom-pipp-shifts` | Shift-only input reported missing mandatory `_Atom_chem_shift`; combined 6NOM case failed without report |
| `nm-shi-xea` | `cyana-xeasy-shifts`; `6svc-xeasy-shifts`; `6svc-xeasy-shifts-onedep`; `6nom-xeasy-shifts` | `convert_nmr_data` failed without detailed report in multiple workflows |

These diagnoses identify **stage and observed symptoms**, not yet precise
parser defects. The upstream public frontend advertises all five codes; code
enumeration does not by itself prove that a deployed converter implements them.

## Next targeted investigation (no hosted submission required)

1. Identify the implementation dispatch for each `nm-shi-*` code at the
   `utils_nmr 5.4.5` deployed version, distinguishing parser entry points
   from merely advertised frontend options.
2. Compare bytes and grammar of the original and 6NOM-derived inputs with
   the corresponding parser's own accepted fixture, including required
   companion/topology and target-deposition workflow.
3. Test exact parser entry points offline, recording exception type and stack
   separately from the hosted `convert_nmr_data` status.
4. Repair only reproducible syntax, metadata or workflow errors without
   changing experimental values or inventing assignments.
5. Reconsider remote trials only after a candidate demonstrates offline
   acceptance. Preserve existing hosted evidence and authorization gates.

The existing `blocked-triage.csv` records all 27 cases and proposed
dispositions. No original inputs or failure artifacts were modified here.
