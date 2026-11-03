#!/usr/bin/env python3
"""Summarize captured conversion outputs without equating HTTP success to science."""
import argparse
import csv
import hashlib
import json
import zipfile
from pathlib import Path

CATEGORIES = ('upload','format_interpretation','atom_identity','residue_numbering','restraint_semantics','shift_preservation','coordinate_preservation','replacement_semantics','output_schema','cross_file_consistency')

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def build(root):
 summary=[]
 for folder in sorted(root.iterdir()):
  if not folder.is_dir() or not (folder/'result.json').exists():continue
  r=json.loads((folder/'result.json').read_text())
  outputs=[]
  for p in sorted((folder/'downloads').rglob('*')) if (folder/'downloads').exists() else []:
   if p.is_file():outputs.append({'path':str(p.relative_to(folder)),'sha256':digest(p),'bytes':p.stat().st_size})
  status=r.get('status','unknown')
  row={'case':r.get('case',folder.name),'browser_status':status,
       'server_state':r.get('terminal_state') or r.get('last_session',{}).get('body',{}).get('status','unknown'),
       'download_count':len(outputs),'input_count':len(r.get('files',[])),
       'scientific_verdict':'not_reviewed',
       'blockers':' | '.join(r.get('manifest_blockers',[])),
       'error':r.get('error','')}
  summary.append(row)
  review={'case':row['case'],'browser_status':status,'server_state':row['server_state'],
          'inputs':r.get('files',[]),'outputs':outputs,'scientific_verdict':'not_reviewed',
          'checks':{name:{'status':'not_reviewed','notes':'','evidence_paths':[]} for name in CATEGORIES},
          'questions':[], 'reviewer':'','reviewed_at':''}
  path=folder/'scientific_review_template.json'
  if not path.exists():path.write_text(json.dumps(review,indent=2)+'\n')
 with (root/'scientific_review_index.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=['case','browser_status','server_state','download_count','input_count','scientific_verdict','blockers','error'])
  w.writeheader();w.writerows(summary)
 (root/'scientific_review_summary.json').write_text(json.dumps({'cases':summary,'scientific_pass_count':0,
   'note':'No scientific pass is inferred from browser or server status.'},indent=2)+'\n')
 return summary

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);args=p.parse_args()
 rows=build(args.output)
 archive=args.output.with_suffix('.zip')
 with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for file in sorted(args.output.rglob('*')):
   if file.is_file():z.write(file,file.relative_to(args.output.parent))
 print(json.dumps({'cases':len(rows),'downloaded_outputs':sum(r['download_count'] for r in rows),
                   'scientific_pass_count':0,'index':str(args.output/'scientific_review_index.csv'),'archive':str(archive)},indent=2))
