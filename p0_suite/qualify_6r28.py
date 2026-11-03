#!/usr/bin/env python3
"""Qualify real 6R28 STAR and create a controlled, shift-only replacement.

Does not modify experimental inputs or silently certify coordinate compatibility.
Requires pynmrstar: uv run --with pynmrstar python p0_suite/qualify_6r28.py --repo .
"""
import argparse
import collections
import hashlib
import json
from pathlib import Path

BASE = 'analysis/matched-restraint-source-review'
ORIGINAL = f'{BASE}/6R28-original/6R28_nmr-data.str'
UPDATED = f'{BASE}/6R28-updated/6R28_nmr-data_updated.str'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def loops(entry, category):
    return {(sf.name, str(lp.category)): lp for sf in entry for lp in sf.loops if str(lp.category) == category}


def snapshot(lp):
    return [dict(zip(lp.tags, map(str, row))) for row in lp.data]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', type=Path, required=True)
    ap.add_argument('--out', type=Path, default=Path('analysis/p0-6r28-qualification'))
    args = ap.parse_args()
    repo = args.repo.resolve()
    out = (repo / args.out).resolve()
    import pynmrstar
    paths = [repo / ORIGINAL, repo / UPDATED]
    entries = [pynmrstar.Entry.from_file(str(p)) for p in paths]
    shifts = [loops(e, '_Atom_chem_shift') for e in entries]
    restraints = [loops(e, '_Gen_dist_constraint') for e in entries]
    assert len(shifts[0]) == len(shifts[1]) == 1, 'Expected one shift loop per file'
    assert shifts[0].keys() == shifts[1].keys(), 'Shift saveframes differ'
    assert restraints[0].keys() == restraints[1].keys(), 'Restraint saveframes differ'
    normalization = []
    for category, pair in [('shift', shifts), ('distance', restraints)]:
        for key in pair[0]:
            old, new = snapshot(pair[0][key]), snapshot(pair[1][key])
            assert len(old) == len(new), f'Row count changed: {key}'
            for row_index, (a, b) in enumerate(zip(old, new), 1):
                assert a.keys() == b.keys(), f'Tags changed: {key}'
                for tag in a:
                    if a[tag] != b[tag]:
                        assert (a[tag], b[tag]) == ('HCA', 'HA'), (key, row_index, tag, a[tag], b[tag])
                        assert tag in {'Atom_ID', 'Auth_atom_ID', 'Atom_ID_1', 'Auth_atom_ID_1', 'Atom_ID_2', 'Auth_atom_ID_2'}, (key, tag)
                        normalization.append({'category': category, 'saveframe': key[0], 'row': row_index, 'tag': tag, 'old': a[tag], 'new': b[tag]})
    count = collections.Counter(x['category'] for x in normalization)
    assert count == {'shift': 2, 'distance': 28}, f'Unexpected normalization differences: {count}'
    assert len({x['row'] for x in normalization if x['category'] == 'distance'}) == 14
    assert len({x['row'] for x in normalization if x['category'] == 'shift'}) == 1

    # Generate a distinct, shift-only NMR-STAR file using a deep copy of the
    # original entry. Preserve entity and atom identifiers; change one value.
    replacement = pynmrstar.Entry.from_file(str(paths[0]))
    shift_loop = next(iter(loops(replacement, '_Atom_chem_shift').values()))
    tags = list(shift_loop.tags)
    value_tag = next((t for t in ('Val', 'Value') if t in tags), None)
    assert value_tag is not None, f'No numerical shift tag: {tags}'
    idx = tags.index(value_tag)
    chosen = None
    for row_number, row in enumerate(shift_loop.data, 1):
        try:
            original_value = float(row[idx])
        except (TypeError, ValueError):
            continue
        if not (-1e6 < original_value < 1e6):
            continue
        new_value = round(original_value + 0.125, 6)
        row[idx] = str(new_value)
        chosen = {'tag': value_tag, 'old': original_value, 'new': new_value,
                  'row': row_number}
        break
    assert chosen is not None, 'No numeric chemical shift available'
    # Remove restraint saveframes, retaining structural metadata and shifts.
    replacement.frame_list[:] = [
        sf for sf in replacement.frame_list
        if not any(str(lp.category) == '_Gen_dist_constraint' for lp in sf.loops)
    ]
    out.mkdir(parents=True, exist_ok=True)
    target = out / '6R28_controlled_replacement_shifts.str'
    target.write_text(str(replacement))
    parsed = pynmrstar.Entry.from_file(str(target))
    assert len(loops(parsed, '_Atom_chem_shift')) == 1
    assert not loops(parsed, '_Gen_dist_constraint')
    result = {
        'status': 'star_normalization_verified_replacement_generated',
        'scientific_compatibility': 'not_established',
        'sources': [{'path': p.relative_to(repo).as_posix(), 'sha256': digest(p)} for p in paths],
        'normalization_changes': normalization,
        'replacement': {'path': str(target), 'sha256': digest(target), 'numerical_change': chosen,
                        'classification': 'controlled_synthetic_derived_from_experimental'},
        'case_guidance': {
            'B02': 'Use original unified STAR only with verified matching 6R28 coordinates',
            'D04': 'Original unified STAR is structurally suitable; server processing untested',
            'C01': 'Use original unified STAR plus controlled replacement shifts only with verified matching 6R28 coordinates',
        },
    }
    (out / 'qualification.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'status': result['status'], 'normalization_fields': dict(count), 'replacement': result['replacement'], 'report': str(out / 'qualification.json')}, indent=2))


if __name__ == '__main__':
    main()
