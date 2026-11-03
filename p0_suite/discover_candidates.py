#!/usr/bin/env python3
"""Inventory candidate native fixtures without asserting cross-file compatibility."""
import argparse, hashlib, json, pathlib

EXTENSIONS={'.pdb':('co-pdb',),'.cif':('co-cif',),'.nef':('nm-uni-nef',),
 '.str':('nm-shi','nm-uni-str'),'.prot':('nm-shi-xea','nm-aux-xea'),
 '.top':('nm-aux-amb',),'.prmtop':('nm-aux-amb',),'.parm7':('nm-aux-amb',),
 '.upl':('nm-res-cya',),'.tbl':('nm-res-cns','nm-res-xpl'),
 '.rst':('nm-res-amb',),'.peaks':('nm-pea-xea',),'.xpk':('nm-pea-vie',)}

def scan(repo):
 results=[]
 for folder in ('test_files','fixtures','analysis'):
  root=repo/folder
  if not root.is_dir():continue
  for p in root.rglob('*'):
   if not p.is_file() or p.suffix.lower() not in EXTENSIONS:continue
   # avoid generated packet duplicates in analysis
   if 'p0-packets' in p.parts:continue
   size=p.stat().st_size
   if size>100_000_000:continue
   codes=EXTENSIONS[p.suffix.lower()]
   if p.suffix.lower()=='.str':
    s=p.read_text(errors='replace')[:250000].lower()
    tags={'shifts':'_atom_chem_shift.' in s,'restraints':any(t in s for t in ('_gen_dist_constraint.','_torsion_angle_constraint.','_rdc_constraint.'))}
   elif p.suffix.lower()=='.nef':
    s=p.read_text(errors='replace')[:250000].lower()
    tags={'shifts':'_nef_chemical_shift.' in s,'restraints':any(t in s for t in ('_nef_distance_restraint.','_nef_dihedral_restraint.','_nef_rdc_restraint.'))}
   else:tags={}
   results.append({'path':str(p.relative_to(repo)),'size':size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
                   'possible_upload_codes':codes,'content_hints':tags,
                   'compatibility':'not_established'})
 return results

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--repo',required=True,type=pathlib.Path);ap.add_argument('--out',required=True,type=pathlib.Path)
 args=ap.parse_args(); result=scan(args.repo.resolve());args.out.parent.mkdir(parents=True,exist_ok=True)
 args.out.write_text(json.dumps(result,indent=2)+'\n');print(f'{len(result)} candidate files; inventory: {args.out}')
