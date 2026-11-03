#!/usr/bin/env python3
"""Rank local source files for P0 A03/A04/A07/D02; never asserts compatibility."""
import argparse, collections, json
from pathlib import Path

p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,default=Path('.'));p.add_argument('--inventory',default='analysis/p0-candidates.json');p.add_argument('--limit',type=int,default=35);a=p.parse_args()
root=a.repo.resolve(); rows=json.loads((root/a.inventory).read_text()); rows=[r for r in rows if (root/r['path']).is_file()]
by_path={r['path']:r for r in rows}

def show(title, selected):
 print('\n### '+title)
 for score,r,neighbors in sorted(selected,key=lambda x:(-x[0],x[1]['path']))[:a.limit]:
  print(f"score={score:3} {r['path']}")
  for n in neighbors[:8]: print('   +',n)

def adjacent(r, exts):
 path=Path(r['path']); parent=path.parent
 return [x['path'] for x in rows if x['path']!=r['path'] and Path(x['path']).suffix.lower() in exts and (Path(x['path']).parent==parent or (path.parts[:3]==Path(x['path']).parts[:3] and path.parts[0]=='test_files'))][:30]

for title,ext,near in [('A04 XEASY .prot with peak lists','.prot',{'.peaks','.xpk'}),('A07 AMBER topology with coordinate/restraint files','.prmtop',{'.cif','.pdb','.rst','.tbl','.inpcrd','.crd'}),('D02 standalone XEASY .prot','.prot',set())]:
 matches=[]
 for r in rows:
  if Path(r['path']).suffix.lower()!=ext:continue
  n=adjacent(r,near) if near else []
  score=10*len(n)+(5 if r['path'].startswith('test_files/scraped/') else 0)-(20 if 'synthetic' in r['path'] else 0)
  matches.append((score,r,n))
 show(title,matches)

print('\n### A03 matched accession candidates')
for prefix in ('test_files/matched/2l9r/','test_files/matched/2mtx/'):
 print(prefix)
 for r in rows:
  if r['path'].startswith(prefix): print('  ',r['path'])
print('\nNote: file co-location is a lead, not evidence of atom or molecular compatibility.')
