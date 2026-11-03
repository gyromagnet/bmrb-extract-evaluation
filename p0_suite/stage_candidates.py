#!/usr/bin/env python3
"""Stage missing companions as *provisional*, never claim scientific matching."""
import argparse, hashlib, json
from pathlib import Path

CANDIDATES = {
 'A04': ('nm-aux-xea','assignments.prot','test_files/synthetic/positive/topology/xeasy/assignments.prot', '2d7c262e6b357c47753232136a79a5c82c9b0b12d45ca6f625e3f36baa53a9c5'),
 'A07': ('nm-aux-amb','minimal.prmtop','test_files/synthetic/positive/topology/amber/minimal.prmtop','30ce0219e6c2e85b92d09a43786023b5c4a5efa7733912a216ee5ceb5527688c'),
}
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--repo',type=Path,required=True);ap.add_argument('--specs',type=Path,default=Path('p0_suite/cases'));ap.add_argument('--apply',action='store_true');args=ap.parse_args()
 root=args.repo.resolve(); specs=args.specs if args.specs.is_absolute() else root/args.specs
 report=[]
 for case,(code,name,source,sha) in CANDIDATES.items():
  src=root/source; specfile=specs/case/'packet.json'
  r={'case':case,'source':source,'expected_sha256':sha,'status':'blocked'}
  if not src.is_file() or not specfile.is_file():r['reason']='source/spec missing';report.append(r);continue
  actual=hashlib.sha256(src.read_bytes()).hexdigest()
  if actual!=sha:r['reason']='source hash mismatch';r['actual_sha256']=actual;report.append(r);continue
  spec=json.loads(specfile.read_text())
  # Original builder expects a source_packet manifest and original_sha256.
  # Rather than fabricate one, create a small source packet with its own manifest.
  origin=Path('analysis/p0-provisional-sources')/case
  dest=root/origin/'files'/name
  entry={'name':name,'upload_code':code,'source_packet':str(origin),'source_name':name,'source_upload_code':code,'original_sha256':sha,'evidence_class':'controlled-synthetic-provisional','scientific_compatibility':'unverified'}
  if not any(f.get('upload_code')==code for f in spec['files']):spec['files'].append(entry)
  spec.setdefault('blockers',[])
  warning='Provisional companion only: atom/coordinate/assignment compatibility unverified'
  if warning not in spec['blockers']:spec['blockers'].append(warning)
  if args.apply:
   dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(src.read_bytes())
   (root/origin/'packet.json').write_text(json.dumps({'files':[{'name':name,'upload_code':code,'path':'files/'+name,'sha256':sha}]},indent=2)+'\n')
   specfile.write_text(json.dumps(spec,indent=2)+'\n')
  r['status']='provisional_staged' if args.apply else 'provisional_available';r['warning']=warning;report.append(r)
 print(json.dumps(report,indent=2))
if __name__=='__main__':main()
