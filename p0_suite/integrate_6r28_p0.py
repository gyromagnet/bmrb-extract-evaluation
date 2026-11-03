#!/usr/bin/env python3
"""Qualify and stage 6R28 P0 B02/C01/D04 sources without altering originals.

Run: uv run --with pynmrstar --with gemmi python p0_suite/integrate_6r28_p0.py --repo "$PWD"
Then: uv run --with pynmrstar --with gemmi python p0_suite/make_suite.py --repo "$PWD" --out analysis/p0-packets-v3
"""
import argparse
import hashlib
import json
from pathlib import Path

BASE = Path('analysis/matched-restraint-source-review/6R28-original')
STAR = BASE / '6R28_nmr-data.str'
CIF = BASE / '6R28.cif'
REPLACEMENT = Path('analysis/p0-6r28-qualification/6R28_controlled_replacement_shifts.str')
QUALIFICATION = Path('analysis/p0-6r28-qualification/qualification.json')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def loops(entry, category):
    return [lp for sf in entry for lp in sf.loops if str(lp.category) == category]


def shifts(entry):
    matches = loops(entry, '_Atom_chem_shift')
    if len(matches) != 1:
        raise ValueError(f'expected one chemical shift loop; found {len(matches)}')
    lp = matches[0]
    tags = list(lp.tags)
    if 'Val' not in tags:
        raise ValueError(f'missing _Atom_chem_shift.Val: {tags}')
    return tags, [tuple(map(str, row)) for row in lp.data]


def verify(repo):
    import gemmi
    import pynmrstar
    paths = [repo / p for p in (STAR, CIF, REPLACEMENT, QUALIFICATION)]
    missing = [str(p) for p in paths if not p.is_file()]
    if missing:
        raise FileNotFoundError('missing sources; run qualify_6r28.py first: ' + ', '.join(missing))
    star, cif, replacement, report_path = paths
    report = json.loads(report_path.read_text())
    if report.get('status') != 'star_normalization_verified_replacement_generated':
        raise ValueError('normalization qualification did not succeed')
    if report['replacement']['sha256'] != sha(replacement):
        raise ValueError('replacement SHA-256 does not match qualification report')
    source_hashes = {s['path']: s['sha256'] for s in report['sources']}
    if source_hashes.get(STAR.as_posix()) != sha(star):
        raise ValueError('original unified STAR changed since qualification')
    original_entry = pynmrstar.Entry.from_file(str(star))
    replacement_entry = pynmrstar.Entry.from_file(str(replacement))
    if sum(len(lp.data) for lp in loops(original_entry, '_Gen_dist_constraint')) != 701:
        raise ValueError('original 6R28 distance-restraint count is not 701')
    if loops(replacement_entry, '_Gen_dist_constraint'):
        raise ValueError('replacement STAR still contains distance restraints')
    tags_a, rows_a = shifts(original_entry)
    tags_b, rows_b = shifts(replacement_entry)
    if tags_a != tags_b or len(rows_a) != len(rows_b) or len(rows_a) != 112:
        raise ValueError('shift schema/count mismatch')
    differences = [(i, tags_a[j], a, b) for i, (ra, rb) in enumerate(zip(rows_a, rows_b), 1)
                   for j, (a, b) in enumerate(zip(ra, rb)) if a != b]
    if len(differences) != 1 or differences[0][1] != 'Val':
        raise ValueError(f'replacement must modify exactly one numerical shift: {differences[:5]}')
    change = differences[0]
    if abs(float(change[3]) - float(change[2]) - 0.125) > 1e-6:
        raise ValueError('replacement numerical delta differs from 0.125 ppm')
    structure = gemmi.make_structure_from_block(gemmi.cif.read_file(str(cif)).sole_block())
    models = list(structure)
    if not models:
        raise ValueError('6R28 CIF has no coordinate models')
    # Validate sequence against STAR entity sequence, using residue number and component name.
    sequence_loops = loops(original_entry, '_Entity_poly_seq')
    if len(sequence_loops) != 1:
        raise ValueError('expected exactly one STAR entity polymer sequence')
    seq_loop = sequence_loops[0]
    seq_tags = list(seq_loop.tags)
    if 'Num' not in seq_tags or 'Mon_ID' not in seq_tags:
        raise ValueError(f'unsupported STAR sequence tags: {seq_tags}')
    expected = {(int(r[seq_tags.index('Num')]), str(r[seq_tags.index('Mon_ID')]).upper())
                for r in seq_loop.data}
    observed = {(res.seqid.num, res.name.upper()) for chain in models[0] for res in chain
                if res.entity_type == gemmi.EntityType.Polymer or res.name.upper() in {x[1] for x in expected}}
    if not expected or not expected.issubset(observed):
        raise ValueError(f'coordinate/STAR residue sequence mismatch: expected={sorted(expected)}, observed={sorted(observed)}')
    return {'star_sha256': sha(star), 'cif_sha256': sha(cif), 'replacement_sha256': sha(replacement),
            'star_shift_rows': len(rows_a), 'distance_restraint_rows': 701,
            'replacement_change': {'row': change[0], 'field': '_Atom_chem_shift.Val',
                                   'old': change[2], 'new': change[3]},
            'sequence_residues': len(expected), 'coordinate_models': len(models),
            'qualification': 'structural_and_sequence_checks_passed',
            'limitations': ['restraint atom references not yet mapped to coordinate atoms',
                            'server conversion and replacement semantics not yet tested']}


def integrate(repo, suite, evidence):
    for case in ('B02', 'C01', 'D04'):
        path = suite / 'cases' / case / 'packet.json'
        if not path.is_file():
            raise FileNotFoundError(path)
        spec = json.loads(path.read_text())
        files = []
        if case != 'D04':
            files.append({'name': '6R28.cif', 'upload_code': 'co-cif', 'local_source': CIF.as_posix(),
                          'evidence_class': 'experimental_original', 'expected_sha256': evidence['cif_sha256']})
        files.append({'name': '6R28_nmr-data.str', 'upload_code': 'nm-uni-str', 'local_source': STAR.as_posix(),
                      'evidence_class': 'experimental_original', 'expected_sha256': evidence['star_sha256']})
        if case == 'C01':
            files.append({'name': '6R28_controlled_replacement_shifts.str', 'upload_code': 'nm-shi',
                          'local_source': REPLACEMENT.as_posix(),
                          'evidence_class': 'controlled_synthetic_derived_from_experimental',
                          'expected_sha256': evidence['replacement_sha256']})
        spec['files'] = files
        spec['blockers'] = [
            'Server-side conversion and output semantics not yet validated',
            'Restraint atom references have not yet been cross-checked against coordinate atom inventory',
        ] if case != 'D04' else ['Server-side conversion and output semantics not yet validated']
        spec['source_qualification'] = evidence
        spec['notes'] = '6R28 matched coordinate/unified STAR sources; C01 replacement is controlled synthetic.'
        path.write_text(json.dumps(spec, indent=2) + '\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', type=Path, required=True)
    ap.add_argument('--suite', type=Path, default=Path('p0_suite'))
    ap.add_argument('--check-only', action='store_true')
    args = ap.parse_args()
    repo = args.repo.resolve()
    evidence = verify(repo)
    if not args.check_only:
        integrate(repo, (repo / args.suite).resolve(), evidence)
    print(json.dumps({'status': 'qualified_and_staged' if not args.check_only else 'qualified',
                      'cases': ['B02', 'C01', 'D04'], 'evidence': evidence}, indent=2))


if __name__ == '__main__':
    main()
