#!/usr/bin/env python3
"""Build traceable P0 packets; never confuse available files with validated cases."""
import argparse
import hashlib
import json
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_file(repo, entry):
    origin = repo / entry['source_packet']
    manifest = origin / 'packet.json'
    if not manifest.is_file():
        raise ValueError(f'missing source manifest: {manifest}')
    original = json.loads(manifest.read_text())
    matches = [f for f in original['files'] if f['name'] == entry['source_name'] and f['upload_code'] == entry['source_upload_code']]
    if len(matches) != 1:
        raise ValueError('source manifest has no unique matching file')
    f = matches[0]
    candidates = [origin / f['path']]
    src = f.get('source', '')
    if src and not src.startswith('generated:'):
        candidates += [repo / 'test_files' / src, repo / src, repo / 'fixtures' / src]
    path = next((p for p in candidates if p.is_file()), None)
    if path is None:
        raise ValueError('native source file missing')
    if sha(path) != f['sha256']:
        raise ValueError('source SHA-256 mismatch')
    return path, f


def convert_cif_to_pdb(source, target):
    try:
        import gemmi
    except ImportError as exc:
        raise ValueError('gemmi unavailable: run with uv run --with gemmi') from exc
    st = gemmi.make_structure_from_block(gemmi.cif.read_file(str(source)).sole_block())
    st.setup_entities()
    st.write_pdb(str(target))
    # Check model, chain, residue, and atom identities after a real roundtrip.
    parsed = gemmi.read_structure(str(target))
    def inventory(structure):
        return [(mi, chain.name, res.seqid.num, res.seqid.icode, res.name, atom.name, atom.altloc)
                for mi, model in enumerate(structure) for chain in model
                for res in chain for atom in res]
    if not inventory(st) or inventory(st) != inventory(parsed):
        target.unlink(missing_ok=True)
        raise ValueError('CIF→PDB identity roundtrip failed (possibly unsupported identifiers)')
    return 'derived_gemmi_cif_to_pdb_identity_roundtrip'


def inspect_nef(path):
    s = path.read_text(errors='replace').lower()
    return {'shift_loop_present': '_nef_chemical_shift.' in s,
            'distance_restraint_loop_present': '_nef_distance_restraint.' in s,
            'dihedral_restraint_loop_present': '_nef_dihedral_restraint.' in s,
            'rdc_restraint_loop_present': '_nef_rdc_restraint.' in s}


def build(repo, out):
    report = []
    for manifest in sorted((ROOT / 'cases').glob('*/packet.json')):
        spec = json.loads(manifest.read_text())
        case = spec['p0_case']
        dest = out / case
        if dest.exists():
            shutil.rmtree(dest)
        (dest / 'files').mkdir(parents=True)
        files, errors, observations = [], [], {}
        for i, f in enumerate(spec['files']):
            try:
                if 'source_packet' in f:
                    src, original = source_file(repo, f)
                elif 'local_source' in f:
                    src = repo / f['local_source']
                    if not src.is_file():
                        raise ValueError('declared local file does not exist')
                    original = {}
                else:
                    raise ValueError('unresolved file slot: no source assigned')
                target = dest / 'files' / f'{i:02d}_{pathlib.Path(f["name"]).name}'
                if f.get('requires_conversion'):
                    if src.suffix.lower() != '.cif' or target.suffix.lower() != '.pdb':
                        raise ValueError('unsupported conversion request')
                    provenance = convert_cif_to_pdb(src, target)
                else:
                    shutil.copyfile(src, target)
                    provenance = 'source_sha256_verified' if original else 'local_source'
                row = {**f, 'path': str(target.relative_to(dest)), 'sha256': sha(target),
                       'size': target.stat().st_size, 'provenance': provenance}
                files.append(row)
                if f['upload_code'] == 'nm-uni-nef':
                    observations['nef_content'] = inspect_nef(target)
            except (ValueError, OSError) as exc:
                errors.append(f'{f["name"]}: {exc}')
        # Blockers are requirements, not merely missing bytes; do not clear automatically.
        blockers = spec.get('blockers', [])
        expected = spec.get('required_files', [])
        available_codes = [f['upload_code'] for f in files]
        missing = [f for f in expected if available_codes.count(f['upload_code']) < f.get('minimum', 1)]
        for slot in missing:
            errors.append(f"missing required input: {slot['upload_code']} ({slot['role']})")
        if spec.get('accession_required') and not spec.get('verified_bmrb_accession'):
            errors.append('missing verified matching BMRB accession')
        if case in ('B01', 'B03'):
            nef = observations.get('nef_content', {})
            if not nef.get('shift_loop_present') or not any(v for k,v in nef.items() if 'restraint' in k):
                errors.append('NEF requires independently verified shifts and restraints')
        status = 'incomplete' if errors or blockers else 'ready_for_scientific_review'
        (dest / 'packet.json').write_text(json.dumps({**spec, 'files': files, 'build_status': status,
                                                       'build_errors': errors, 'content_observations': observations}, indent=2)+'\n')
        report.append({'case': case, 'status': status, 'copied': len(files),
                       'expected': sum(f.get('minimum', 1) for f in expected),
                       'errors': errors, 'blockers': blockers, 'observations': observations})
    out.mkdir(parents=True, exist_ok=True)
    (out / 'build_report.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))
    return int(any(x['status'] == 'incomplete' for x in report))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--repo', type=pathlib.Path, required=True)
    p.add_argument('--out', type=pathlib.Path, required=True)
    args = p.parse_args()
    sys.exit(build(args.repo.resolve(), args.out.resolve()))
