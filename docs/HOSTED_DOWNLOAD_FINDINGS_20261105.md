# Hosted download and scientific findings, 2026-11-05

The positive-control restriction was an omitted approval step in the harness.
Conversion and validation success do not persist approval; the frontend summary
page performs that separate operation. See [the protocol contract](HTTP_PROTOCOL_PARITY.md).

The operator authorized approval and official download of the two existing
positive-control sessions only if their reports had no issues to acknowledge.
Both were unexpired, consented, completed, unapproved sessions with NMR status
OK, empty errors/warnings, and no coordinate metrics. Both downloaded successfully
through the implemented POST-approve / confirm-session / GET-download sequence.
Their sessions are now locked against further uploads.

Evidence is retained under:
`analysis/paired-hosted/positive-shifts-01/attempts/dd5e78c8-7101-48a2-a7a4-f95c7d12d496/approved-retrieval-20261105/`.
Earlier evidence remains unchanged. This directory contains per-host manifests,
original ZIPs, extracted STAR/PDF/JSON files, version snapshots, raw STAR diff,
and `scientific-comparison.json`. No new positive-control submissions were made
to PDBj or development. A scan of all 12 new evidence files found neither session
credential. Generated/private evidence stays outside Git.

| Deployment | Conversion | NMR-STAR SHA-256 |
| --- | --- | --- |
| PDBj production | 8000222 | `758885046faad5ab04cfee7587e3f69d99f3f6fa3810d1e26d62a97d55336de7` |
| BMRB development | 8900013 | `45d6733eb16d60f25c8a3c91244fad224aeec8380fad03feb6df18b2fe734601` |

## Scientific assessment

The verified original input SHA-256 is
`9642ce58f4712ca507caf519d953d881aa388378e67ee881de56752ff92f7b60`.
Existing `corpus_shift_preservation.shift_rows` and `compare_shifts` parse all six
source and output rows, retaining source locations. Both outputs preserve atom
assignments and chemical-shift values (ALA HA 4.210; HB1/HB2/HB3 1.390; GLY HA2
3.850 and HA3 3.920), uncertainties, and ambiguity codes.

However, every source `_Atom_chem_shift.Entity_ID` is `1` and every output value
is `.`. Source rows are at lines 20–25; output rows are at lines 97–102 in both
files. Strict source preservation is therefore `unaccounted` (six rows in,
six out, zero complete fact matches). This is an observed identifier loss in
these exact shift-only conversions; whether a missing coordinate model explains
or justifies it requires backend investigation. Validation OK does not establish
complete scientific preservation.

The two complete output texts match after replacing only their exact conversion
IDs (including data-block names), `_Entry.Signed_by` hostnames, and
`_Entry.Signature` conversion-bound signatures. Their raw diff is retained.
No scientific identifiers were normalized. Thus the two deployments agree on
this output, including the Entity_ID loss. The standalone strict shift comparator
cannot directly qualify output-to-output parity because it deliberately rejects
additional output columns as uncompared; that inconclusive result is also
retained, rather than weakened.

## Remaining scope

The original A01 execution divergence still needs backend logs or a reproducible
local deployment. Component-version equality cannot resolve it. Official corpus
coverage, coordinate/restraint/peak preservation, and broad three-deployment
qualification remain open. Production control results are recorded separately
under `analysis/paired-hosted/production-*-20261105`; they must not be mixed with
the historical development observations.

## BMRB production controls

Fresh, explicitly selected production controls ran without approving their
results. Shift-only conversion 8900010 completed its model step but failed NMR
conversion, with no validation report. A01 conversion 8900011 failed coordinate
conversion and aborted NMR conversion. Both remain classified
`ConversionNotCompleted`; no approval POST or official download was attempted.
Their attempt directories retain input hashes, endpoint version snapshots,
conversion/task outcomes, output metadata, and redacted HTTP sequences. These
results establish workflow divergence, not its cause. Backend logs or an
identical local deployment are needed to separate code, data, and configuration.
