#!/usr/bin/env python3
"""Stage a SHA-pinned XEASY chemical-shift fixture in the P0 D02 specification."""
import argparse
import hashlib
import json
from pathlib import Path

SOURCE = 'test_files/scraped/topology/xeasy/TUDOR_4DNOESY_assignedall.proofread.prot'
SHA256 = '1878617904a713a3cb9c32ef5f70cd92038a02f717b3d327f5ab4c818b5a3cab'

def stage(repo: Path, suite: Path) -> dict:
    src = repo / SOURCE
    if not src.is_file():
        raise FileNotFoundError(src)
    digest = hashlib.sha256(src.read_bytes()).hexdigest()
    if digest != SHA256:
        raise ValueError(f'Source SHA-256 mismatch: expected {SHA256}, got {digest}')
    spec_path = suite / 'cases/D02/packet.json'
    spec = json.loads(spec_path.read_text())
    if spec.get('p0_case') != 'D02':
        raise ValueError('Target specification is not D02')
    if not any(x['upload_code'] == 'nm-shi-xea' for x in spec['required_files']):
        raise ValueError('D02 does not require nm-shi-xea')
    fixture = {
        'name': src.name,
        'upload_code': 'nm-shi-xea',
        'local_source': SOURCE,
        'original_sha256': SHA256,
        'evidence_class': 'scraped-external',
    }
    files = [f for f in spec['files'] if f.get('upload_code') != 'nm-shi-xea']
    spec['files'] = files + [fixture]
    spec['blockers'] = ['BMRBdep nm-shi-xea reader acceptance and output semantics not yet validated']
    spec.setdefault('validation', {})['source_hashes'] = 'verified_at_staging'
    spec['validation']['server'] = 'not_attempted'
    spec['notes'] = '454 parsed, unique XEASY assignment indices; independent reader validation pending.'
    spec_path.write_text(json.dumps(spec, indent=2) + '\n')
    return {'case': 'D02', 'staged': True, 'sha256': digest, 'source': SOURCE,
            'remaining_blockers': spec['blockers']}

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--repo', type=Path, required=True)
    p.add_argument('--suite', type=Path, default=Path('p0_suite'))
    args = p.parse_args()
    suite = args.suite if args.suite.is_absolute() else args.repo / args.suite
    print(json.dumps(stage(args.repo.resolve(), suite), indent=2))

if __name__ == '__main__':
    main()
