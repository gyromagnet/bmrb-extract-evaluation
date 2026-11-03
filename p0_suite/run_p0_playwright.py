#!/usr/bin/env python3
"""Submit independently isolated P0 browser sessions; preserve raw evidence.

Requires `uv run --with playwright python -m playwright install chromium`.
Run from repo root. Explicit --submit required for actual conversion.
"""
import argparse, hashlib, json, re, shutil, time, traceback, zipfile
from datetime import datetime, timezone
from pathlib import Path
from playwright.sync_api import sync_playwright

SITES={'bmrb':'https://extract.bmrb.io','bmrb-dev':'https://dev.extract.bmrb.io','pdbj':'https://bmrb-extract.pdbj.org'}
TARGETS={'onedep':'dep-0','replace':'dep-1','bmrbdep':'dep-2'}
# UI labels observed in the companion upload-only audit; verify at runtime.
TYPES={
'co-cif':('Coordinates','PDBx/mmCIF format'),'co-pdb':('Coordinates','PDB format'),
'nm-shi':('Assigned chemical shifts','NMR-STAR V3 or NEF'),
'nm-shi-xea':('Assigned chemical shifts','XEASY format, aka. prot'),
'nm-uni-nef':('NMR unified data','NEF'),'nm-uni-str':('NMR unified data','NMR-STAR V3'),
'nm-res-cya':('NMR restraints','CYANA format'),'nm-res-cns':('NMR restraints','CNS format'),
'nm-res-xpl':('NMR restraints','XPLOR-NIH format'),'nm-res-amb':('NMR restraints','AMBER format'),
'nm-aux-amb':('Topology','AMBER format'),'nm-aux-xea':('Topology','XEASY format, aka. prot'),
'nm-pea-xea':('Spectral peak lists','XEASY format'),'nm-pea-vie':('Spectral peak lists','NMRView format'),
'nm-pea-ari':('Spectral peak lists','ARIA format'),'nm-pea-spa':('Spectral peak lists','SPARKY format'),
}
def save_json(p,obj):p.write_text(json.dumps(obj,indent=2,default=str)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def capture_response(resp, dest, counter):
 if not ('/api/' in resp.url):return
 item={'url':resp.url,'status':resp.status,'method':resp.request.method,'headers':dict(resp.headers)}
 try:
  body=resp.body();item['bytes']=len(body)
  if len(body)<=25_000_000:
   ext='.json' if 'json' in resp.headers.get('content-type','') else '.bin'
   name=f'{counter[0]:04d}{ext}';(dest/name).write_bytes(body);item['body_file']=name
 except Exception as e:item['capture_error']=str(e)
 counter[0]+=1
 with (dest/'responses.jsonl').open('a') as f:f.write(json.dumps(item)+'\n')
def select_format(page,index,code):
 if code not in TYPES:raise ValueError(f'Unknown upload code {code}; update TYPES after inspecting live menu')
 group,label=TYPES[code]; row=page.locator('table tbody tr').nth(index)
 select=row.locator('p-select');expected=f'{group} - {label}'
 if expected in ' '.join(select.inner_text().split()):return
 select.click(); overlay=page.locator('.p-select-overlay:visible, .p-select-panel:visible').first
 overlay.wait_for(timeout=10000)
 opts=overlay.locator('.p-select-option, [role="option"]')
 matching=[i for i in range(opts.count()) if opts.nth(i).inner_text().strip().lstrip('• ').strip()==label]
 if not matching:raise RuntimeError(f'Missing UI format label {code}: {label}')
 for i in matching:
  if not overlay.is_visible():select.click()
  opts=overlay.locator('.p-select-option, [role="option"]')
  opts.nth(i).click()
  page.wait_for_timeout(200)
  if expected in ' '.join(select.inner_text().split()):return
 raise RuntimeError(f'Ambiguous format {code}; selected {select.inner_text()}')
def run_case(browser,site,case,packet,folder,args):
 context=browser.new_context(accept_downloads=True,record_har_path=str(folder/'network.har'),record_har_content='attach')
 page=context.new_page();responses=folder/'api';responses.mkdir();counter=[0];downloads=[]
 page.on('response',lambda r:capture_response(r,responses,counter))
 def on_download(d):
  path=folder/'downloads';path.mkdir(exist_ok=True)
  try:
   target=path/re.sub(r'[^a-zA-Z0-9._-]','_',d.suggested_filename)
   d.save_as(target);downloads.append(str(target.relative_to(folder)))
  except Exception as e:downloads.append({'error':str(e),'suggested_filename':d.suggested_filename})
 page.on('download',on_download)
 result={'case':case,'site':site,'started_at':datetime.now(timezone.utc).isoformat(),'files':[],'status':'not_started','downloads':downloads,'warnings':packet.get('blockers',[])}
 try:
  base=SITES[site];page.goto(base+'/info',wait_until='domcontentloaded',timeout=60000)
  print(f'[{case}] Read/accept terms and click Proceed to file upload in headed browser.',flush=True)
  page.get_by_text('What deposition system will you be using',exact=False).wait_for(timeout=args.consent_timeout*1000)
  target=packet['target_depsys'];control=page.locator('#'+TARGETS[target]);
  if control.count() and control.is_visible():control.click()
  else:page.locator('label[for="'+TARGETS[target]+'"]') .click()
  files=[]
  for f in packet['files']:
   p=args.packets/case/f['path']
   if not p.is_file():raise FileNotFoundError(p)
   if sha(p)!=f['sha256']:raise RuntimeError('SHA-256 mismatch: '+str(p))
   files.append(p);result['files'].append({'name':p.name,'sha256':f['sha256'],'upload_code':f['upload_code'],'size':p.stat().st_size})
  page.locator('input[type="file"]').set_input_files([str(p) for p in files])
  page.wait_for_function('n=>document.querySelectorAll("table tbody tr").length===n',arg=len(files),timeout=90000)
  for i,f in enumerate(packet['files']):
   select_format(page,i,f['upload_code'])
   row=page.locator('table tbody tr').nth(i)
   cb=row.locator('p-checkbox input[type="checkbox"]')
   if cb.count() and not cb.is_checked():row.locator('p-checkbox').click()
  page.screenshot(path=str(folder/'configured.png'),full_page=True)
  result['upload_url']=page.url;result['ui_rows']=page.locator('table tbody tr').all_inner_texts()
  button=page.get_by_role('button',name='Process selected files')
  result['process_enabled']=button.is_enabled() if button.count() else False
  if not args.submit:result['status']='configured_not_submitted'
  elif packet.get('blockers') and not args.allow_blocked:
   result['status']='blocked_by_packet_manifest'
  elif not result['process_enabled']:result['status']='ui_rejected'
  else:
   button.click();result['status']='submitted';page.wait_for_timeout(args.wait_seconds*1000)
   page.screenshot(path=str(folder/'after_processing.png'),full_page=True)
   result['final_url']=page.url;result['visible_text']=page.locator('body').inner_text()[:40000]
   # Save HTML for reproducible review. API payloads and downloaded outputs captured separately.
   (folder/'after_processing.html').write_text(page.content())
   result['status']='submitted_result_captured' # NOT a scientific success assertion
  page.screenshot(path=str(folder/'final.png'),full_page=True)
 except Exception as e:
  result['status']='error';result['error']=str(e);result['traceback']=traceback.format_exc()
  try:page.screenshot(path=str(folder/'error.png'),full_page=True)
  except Exception:pass
 finally:
  result['finished_at']=datetime.now(timezone.utc).isoformat();save_json(folder/'result.json',result);context.close()
 return result

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--packets',type=Path,default=Path('analysis/p0-packets-v6'));ap.add_argument('--output',type=Path,default=Path('analysis/p0-browser-review'));ap.add_argument('--site',choices=list(SITES),default='bmrb-dev');ap.add_argument('--cases',nargs='*');ap.add_argument('--submit',action='store_true');ap.add_argument('--allow-blocked',action='store_true',help='Submit provisionally staged cases with unresolved scientific blockers');ap.add_argument('--headless',action='store_true');ap.add_argument('--wait-seconds',type=int,default=60);ap.add_argument('--consent-timeout',type=int,default=240);args=ap.parse_args()
 args.packets=args.packets.resolve();args.output=args.output.resolve();args.output.mkdir(parents=True,exist_ok=True)
 report=[]
 with sync_playwright() as pw:
  browser=pw.chromium.launch(headless=args.headless)
  try:
   for path in sorted(args.packets.glob('*/packet.json')):
    case=path.parent.name
    if args.cases and case not in args.cases:continue
    packet=json.loads(path.read_text());folder=args.output/case;folder.mkdir(exist_ok=True)
    if packet.get('build_errors') or not packet.get('files'):
     item={'case':case,'status':'skipped_incomplete','errors':packet.get('build_errors',[])};save_json(folder/'result.json',item)
    else:item=run_case(browser,args.site,case,packet,folder,args)
    report.append(item);print(case,item['status'],flush=True)
  finally:browser.close()
 save_json(args.output/'summary.json',report)
 archive=args.output.with_suffix('.zip')
 with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for p in sorted(args.output.rglob('*')):
   if p.is_file():z.write(p,p.relative_to(args.output.parent))
 print('Review archive:',archive)
 return int(any(r['status'] in ('error','ui_rejected','skipped_incomplete') for r in report))
if __name__=='__main__':raise SystemExit(main())
