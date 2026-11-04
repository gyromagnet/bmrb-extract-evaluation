#!/usr/bin/env python3
"""P0 server evidence runner. One isolated session per case, no scientific pass claims."""
import argparse
import hashlib
import json
import re
import time
import traceback
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

from bmrb_extract_evaluation.browser_packet_selection import select_packet_paths
from bmrb_extract_evaluation.corpus_hosted import summarize_progress, tasks_terminal
from bmrb_extract_evaluation.browser_upload_evidence import (
    compile_upload_evidence,
    project_playwright_request,
)

SITES = {'bmrb-dev':'https://dev.extract.bmrb.io','bmrb':'https://extract.bmrb.io','pdbj':'https://bmrb-extract.pdbj.org'}
TARGETS = {'onedep':'dep-0','replace':'dep-1','bmrbdep':'dep-2'}
LABELS = {
 'co-cif':'PDBx/mmCIF format','co-pdb':'PDB format',
 'nm-shi':'NMR-STAR V3 or NEF','nm-shi-xea':'XEASY format, aka. prot',
 'nm-uni-nef':'NEF','nm-uni-str':'NMR-STAR V3',
 'nm-res-cya':'CYANA format','nm-res-cns':'CNS format',
 'nm-res-xpl':'XPLOR-NIH format','nm-res-amb':'AMBER format',
 'nm-aux-amb':'AMBER format','nm-aux-xea':'XEASY format, aka. prot',
 'nm-pea-xea':'XEASY format','nm-pea-vie':'NMRView format',
 'nm-pea-ari':'ARIA format','nm-pea-spa':'SPARKY format',
 'nm-pea-any':'any plain text format, auto format detection',
}
GROUPS={'co-':'Coordinates','nm-shi':'Assigned chemical shifts','nm-uni':'NMR unified data','nm-res':'NMR restraints','nm-aux':'Topology','nm-pea':'Spectral peak lists'}

def now(): return datetime.now(timezone.utc).isoformat()
def dump(path, obj): path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(obj,indent=2,default=str)+'\n')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def append_jsonl(path, record):
 with path.open('a',encoding='utf-8') as fp:
  fp.write(json.dumps(record,sort_keys=True)+chr(10))
def normalize(s):return ' '.join(s.replace('\xa0',' ').replace('•',' ').split()).lower()
def group_for(code):
 for prefix,g in GROUPS.items():
  if code.startswith(prefix):return g
 raise ValueError('Unrecognized upload code '+code)

def inventory_files(reply):
 body=reply.get('body', {})
 return body.get('files', []) if reply.get('status')==200 and isinstance(body,dict) else []

def inventory_item(reply, filename):
 items=[f for f in inventory_files(reply) if f.get('original_name')==filename]
 if len(items)!=1:
  raise RuntimeError(f'Expected exactly one server upload named {filename!r}; found {len(items)}')
 return items[0]

def wait_file_code(page, filename, code, seconds=8):
 deadline=time.monotonic()+seconds
 history=[]
 while time.monotonic()<deadline:
  inv=get_api(page,'/api/upload_files')
  try:
   item=inventory_item(inv,filename)
   observed=item.get('file_type')
  except RuntimeError:
   observed=None
  if not history or observed!=history[-1]['file_type']:
   history.append({'at':now(),'file_type':observed,'http_status':inv.get('status')})
  if observed==code:return history
  page.wait_for_timeout(300)
 raise RuntimeError(f'{filename}: expected persisted file_type {code!r}, observed {history!r}')

def select_format(page, row, code, filename, step):
 """Select by visible label, verify code through the authoritative upload inventory."""
 current=get_api(page,'/api/upload_files')
 if inventory_item(current,filename).get('file_type')==code:
  step('format_already_persisted',filename=filename,code=code)
  return
 if code not in LABELS:
  raise RuntimeError(
   f'{filename}: upload code {code!r} is not in the runner UI label map '
   'and the server did not select it. No substitute format was inferred.'
  )
 label=LABELS[code]
 select=row.locator('p-select')
 for attempt in range(3):
  step('format_selection_attempt',filename=filename,code=code,attempt=attempt+1)
  select.click(timeout=10000)
  overlay=page.locator('.p-select-overlay:visible, .p-select-panel:visible').first
  overlay.wait_for(state='visible',timeout=7000)
  options=overlay.locator('[role="option"]')
  matches=[];observed=[]
  for i in range(options.count()):
   opt=options.nth(i)
   name=opt.get_attribute('aria-label') or opt.inner_text(timeout=3000)
   observed.append({'label':name,'value':opt.get_attribute('value'),'data_value':opt.get_attribute('data-value')})
   if normalize(name)==normalize(label):matches.append(i)
  step('format_options',filename=filename,code=code,options=observed)
  if not matches:raise RuntimeError(f'{code}: label {label!r} not in dropdown; options={observed!r}')
  # Some labels occur in multiple format categories; the server code is authoritative.
  for index in matches:
   if not overlay.is_visible():
    select.click(timeout=8000)
    overlay.wait_for(state='visible',timeout=7000)
   overlay.locator('[role="option"]').nth(index).click(timeout=8000)
   try:
    history=wait_file_code(page,filename,code,seconds=5)
    step('format_persisted',filename=filename,code=code,history=history)
    return
   except RuntimeError as e:
    step('format_not_persisted',filename=filename,code=code,error=str(e))
 raise RuntimeError(f'{filename}: unable to persist expected file_type {code}')

def redact_url(url):
 parts=urlsplit(url)
 safe_query=urlencode([(k,'[redacted]' if k.lower() in ('token','access_token','session') else v) for k,v in parse_qsl(parts.query)])
 return urlunsplit((parts.scheme,parts.netloc,parts.path,safe_query,parts.fragment))

def snapshot(page, folder, label):
 """Capture DOM, visible controls, screenshot and actionability evidence."""
 safe=re.sub(r'[^A-Za-z0-9_-]','_',label)
 result={'at':now(),'url':redact_url(page.url)}
 try:
  result['title']=page.title()
  result['controls']=page.evaluate("""() => [...document.querySelectorAll('button, input, select, [role=radio], [role=button], p-checkbox, p-select')].map(e=>({tag:e.tagName,id:e.id,role:e.getAttribute('role'),text:(e.innerText||e.getAttribute('aria-label')||'').slice(0,200),value:e.type==='password'?'[redacted]':e.value,checked:e.checked,disabled:e.disabled,visible:!!(e.offsetWidth||e.offsetHeight||e.getClientRects().length)})).slice(0,150)""")
  result['body_text']=page.locator('body').inner_text(timeout=4000)[:18000]
 except Exception as exc:result['dom_error']=str(exc)
 try:
  html=page.content()
  # The page may include session tokens: redact these in saved HTML.
  html=re.sub(r'(?i)(token[=\\"\\\': ]+)[a-z0-9_-]{12,}',r'\1[redacted]',html)
  (folder/(safe+'.html')).write_text(html)
 except Exception as exc:result['html_error']=str(exc)
 try:page.screenshot(path=str(folder/(safe+'.png')),full_page=True,timeout=10000)
 except Exception as exc:result['screenshot_error']=str(exc)
 dump(folder/(safe+'.json'),result)
 return result

def capture_api(resp, folder, seq, errors):
 if '/api/' not in resp.url:return
 idx=seq[0];seq[0]+=1
 item={'at':now(),'method':resp.request.method,'url':redact_url(resp.url),'status':resp.status,'content_type':resp.headers.get('content-type','')}
 try:
  data=resp.body();item['size']=len(data)
  if len(data)<=30_000_000:
   extension='.json' if 'json' in item['content_type'] else '.bin'
   name=f'{idx:04d}{extension}';(folder/name).write_bytes(data);item['body_file']=name;item['sha256']=hashlib.sha256(data).hexdigest()
 except Exception as exc:item['capture_error']=str(exc);errors.append(str(exc))
 with (folder/'responses.jsonl').open('a') as f:f.write(json.dumps(item)+'\n')

def get_api(page,path):
 # Session and upload endpoints require a token query parameter. Read the
 # token from the active browser URL; never use another case's token.
 parts=urlsplit(page.url)
 token=dict(parse_qsl(parts.query)).get('token')
 if path.startswith(('/api/session','/api/upload_files','/api/progress')):
  if not token:
   return {'error':'No token in current browser URL; refusing unauthenticated request'}
  path=path+('\u0026' if '?' in path else '?')+urlencode({'token':token})
 try:
  return page.evaluate('''async path => {const r=await fetch(path,{credentials:'same-origin'});
   const t=await r.text();let body;try{body=JSON.parse(t)}catch{body=t.slice(0,10000)}
   return {status:r.status,body};}''',path)
 except Exception as exc:return {'error':str(exc)}

def server_conversion_done(body, tasks):
 """Require both terminal tasks and the server's explicit done flag."""
 return isinstance(body,dict) and body.get('done') is True and tasks_terminal(tasks)

def wait_for_terminal_ui(page, seconds=15):
 """Wait for the foreground working indicator to disappear."""
 deadline=time.monotonic()+seconds
 while time.monotonic()<deadline:
  try:
   if not page.get_by_text('Working…',exact=True).is_visible():return True
  except Exception:
   pass
  page.wait_for_timeout(500)
 return False

def upload_navigation_candidates(page):
 """Return visible exact-text navigation controls and their geometry for diagnostics."""
 candidates=page.evaluate("""() => [...document.querySelectorAll('a, button, [role="menuitem"], [role="link"], li, span, div')]
   .filter(e => (e.innerText || '').trim() === 'Upload files')
   .map(e => {const r=e.getBoundingClientRect();const st=getComputedStyle(e);
      return {tag:e.tagName,x:Math.round(r.x),y:Math.round(r.y),
       visible:r.width>0&&r.height>0&&st.visibility!=='hidden',disabled:e.disabled||e.getAttribute('aria-disabled'),
       href:e.getAttribute('href'),classes:e.className?.toString().slice(0,200)};})
   .slice(0,35)""")
 # The live URL contains the active session token; never persist raw href
 # or outerHTML in the action log.
 return [
  {k:(redact_url(value) if k=='href' and isinstance(value,str) else value)
   for k,value in item.items() if k!='outer'}
  for item in candidates
 ]

def maintenance_notice_present(text):
 """Detect an explicit site operator request not to submit conversions."""
 return 'refrain from doing so at this time' in text.lower()

def click_upload_navigation(page, step, folder, timeout_ms):
 """Respect the active frontend's consent-to-upload route.

 Some deployed frontends expose a 'Proceed to file upload' control that
 must be used after consent to create a token-bound session. Others
 expose only the sidebar link. Never bypass the consent guard or click
 through a 'Consent Required' dialog.
 """
 file_input=page.locator('input[type="file"]')
 if file_input.count():
  step('upload_view_already_present',url=redact_url(page.url))
  return
 proceed=page.get_by_role('button',name='Proceed to file upload',exact=True)
 if proceed.count() and proceed.is_visible():
  step('consent_proceed_control_detected')
  try:
   # A checked DOM checkbox is not proof the server issued a session token.
   # Wait for the normal consent->new_consent flow before navigating.
   page.wait_for_function(
    "() => Boolean(new URL(location.href).searchParams.get('token'))",
    timeout=timeout_ms,
   )
  except Exception as exc:
   snapshot(page,folder,'consent_session_not_created')
   raise RuntimeError(
    'Consent was checked but no token-bound session appeared; '
    'refusing to navigate or upload'
   ) from exc
  try:
   proceed.click(timeout=min(timeout_ms,10000))
   file_input.wait_for(state='attached',timeout=timeout_ms)
  except Exception as exc:
   snapshot(page,folder,'consent_proceed_stalled')
   raise RuntimeError(
    'Proceed to file upload did not reach the upload view; '
    'refusing sidebar/consent bypass'
   ) from exc
  step('upload_proceeded_via_consent_button',url=redact_url(page.url))
  return
 deadline=time.monotonic()+timeout_ms/1000
 last=[]
 while time.monotonic()<deadline:
  if file_input.count():return
  last=upload_navigation_candidates(page)
  step('upload_navigation_candidates',candidates=last,url=redact_url(page.url))
  # Exact text avoids matching the explanatory sentence containing 'Upload files'.
  loc=page.get_by_text('Upload files',exact=True)
  choices=[]
  for i in range(min(loc.count(),20)):
   e=loc.nth(i)
   try:
    b=e.bounding_box()
    if b and b['x']<320 and b['width']>0 and b['height']>0:
     choices.append((b['x'],i))
   except Exception:pass
  for _,idx in sorted(choices):
   e=loc.nth(idx)
   try:
    e.click(timeout=1500)
    step('upload_sidebar_clicked',index=idx,url=redact_url(page.url))
    try:
     file_input.wait_for(state='attached',timeout=4000)
     return
    except Exception:
     step('upload_sidebar_click_no_transition',url=redact_url(page.url))
   except Exception as exc:
    step('upload_sidebar_click_failed',index=idx,error=str(exc)[:800])
  page.wait_for_timeout(500)
 snapshot(page,folder,'consent_navigation_stalled')
 raise RuntimeError('Consent checked but Upload files sidebar did not navigate; candidates='+repr(last))

def enter_upload(page, target, timeout_ms, step, folder):
 """Accept consent, follow the active frontend navigation, and choose target."""
 step('navigation_start',url=redact_url(page.url))
 file_input=page.locator('input[type="file"]')
 if not file_input.count():
  consent=page.locator('input[type="checkbox"]').first
  consent.wait_for(state='attached',timeout=timeout_ms)
  if not consent.is_checked():
   try:consent.check(timeout=8000)
   except Exception:
    page.locator('p-checkbox').first.click(timeout=8000)
  if not consent.is_checked():raise RuntimeError('Consent checkbox was not checked')
  step('consent_checked',url=redact_url(page.url))
  snapshot(page,folder,'01_consented')
  click_upload_navigation(page,step,folder,timeout_ms)
 file_input.wait_for(state='attached',timeout=timeout_ms)
 snapshot(page,folder,'02_upload_page')
 selector=page.locator('#'+TARGETS[target])
 if selector.count():
  if selector.get_attribute('type')=='radio':selector.check(timeout=10000,force=True)
  else:selector.click(timeout=10000)
  step('target_selected',target=target,selector='#'+TARGETS[target])
 else:
  candidate=page.locator(f'label[for="{TARGETS[target]}"]')
  if candidate.count():
   candidate.click(timeout=10000);step('target_selected',target=target,selector='label[for]')
  else:
   step('target_selector_missing',target=target)
 snapshot(page,folder,'03_target_selected')

def run_case(browser,args,case,packet):
 folder=args.output/case;folder.mkdir(parents=True,exist_ok=True)
 context=browser.new_context(accept_downloads=True,record_har_path=str(folder/'network.har'),record_har_content='attach')
 context.tracing.start(screenshots=True,snapshots=True,sources=True)
 page=context.new_page();api_dir=folder/'api';api_dir.mkdir(exist_ok=True)
 def step(action,**payload):
  with (folder/'actions.jsonl').open('a') as fp:fp.write(json.dumps({'at':now(),'action':action,**payload},default=str)+'\n')
 page.on('console',lambda msg:step('console',level=msg.type,text=msg.text[:4000]))
 page.on('pageerror',lambda exc:step('pageerror',message=str(exc)[:5000]))
 page.on('requestfailed',lambda req:step('request_failed',method=req.method,url=redact_url(req.url),failure=req.failure))
 page.on('dialog',lambda dialog:(step('dialog',type=dialog.type,message=dialog.message),dialog.dismiss()))
 errors=[];seq=[0];downloads=[];observed_upload_requests=[];process_responses=[]
 def capture_upload_boundary(request):
  evidence=project_playwright_request(request)
  if evidence is not None:observed_upload_requests.append(evidence)
 page.on('request',capture_upload_boundary)
 def record_response(response):
  if urlsplit(response.url).path == '/api/process' and response.request.method == 'POST':
   process_responses.append(response.status)
  capture_api(response,api_dir,seq,errors)
 page.on('response',record_response)
 def on_download(d):
  target=folder/'downloads';target.mkdir(exist_ok=True)
  name=re.sub('[^A-Za-z0-9._-]','_',d.suggested_filename)
  dest=target/name
  if dest.exists():dest=target/(str(len(downloads))+'_'+name)
  try:d.save_as(dest);downloads.append({'name':dest.name,'sha256':digest(dest),'bytes':dest.stat().st_size})
  except Exception as exc:downloads.append({'name':name,'error':str(exc)})
 page.on('download',on_download)
 result={'case':case,'started_at':now(),'target':packet.get('target_depsys'),
         'workflow':packet.get('workflow'),'manifest_blockers':packet.get('blockers',[]),
         'files':[],'downloads':downloads,'status':'not_started'}
 try:
  if packet.get('build_errors') or not packet.get('files'):
   result.update(status='skipped_missing_inputs',build_errors=packet.get('build_errors',[]));return result
  for f in packet['files']:
   p=args.packets/case/f['path']
   if not p.is_file():raise FileNotFoundError(str(p))
   if digest(p)!=f['sha256']:raise RuntimeError('Hash mismatch '+str(p))
   result['files'].append({'path':f['path'],'upload_code':f['upload_code'],'sha256':f['sha256'],'bytes':p.stat().st_size})
  if packet.get('blockers') and not args.allow_blocked:
   result['status']='skipped_scientific_blockers';return result
  step('open_info')
  page.goto(SITES[args.site]+'/info',wait_until='domcontentloaded',timeout=60000)
  snapshot(page,folder,'00_initial')
  if (args.submit and maintenance_notice_present(
   page.locator('body').inner_text(timeout=10000)
  ) and not args.allow_maintenance):
   result['status']='skipped_service_maintenance'
   result['maintenance_notice']=True
   step('submission_skipped_maintenance_notice')
   return result
  target=packet['target_depsys']
  enter_upload(page,target,args.consent_timeout*1000,step,folder)
  result['consent_accepted']=True
  # The old runner sometimes left bmrbdep and replace sessions as onedep.
  # Require session target to match before uploading.
  observed=None
  for poll in range(15):
   result['session_before_upload']=get_api(page,'/api/session')
   observed=(result['session_before_upload'].get('body') or {}).get('target_depsys') if result['session_before_upload'].get('status')==200 else None
   step('session_poll',attempt=poll+1,http_status=result['session_before_upload'].get('status'),observed=observed,expected=target)
   if observed==target:break
   page.wait_for_timeout(600)
  if observed != target:
   raise RuntimeError(f'Session verification failed: requested {target}, observed {observed}, response={result["session_before_upload"]!r}. Do not upload.')
  if packet.get('workflow')=='replacement':
   result['workflow_warning']='Replacement semantics not established by target_depsys; needs UI-specific verification'
   if not args.allow_unverified_replacement:
    result['status']='skipped_unverified_replacement_workflow';return result
  paths=[str(args.packets/case/f['path']) for f in packet['files']]
  step('upload_started',files=[{'name':Path(f['path']).name,'code':f['upload_code']} for f in packet['files']])
  page.locator('input[type="file"]').set_input_files(paths)
  # Wait for actual server uploads, not merely local file-list DOM rows.
  page.wait_for_function('n=>document.querySelectorAll("table tbody tr").length>=n',arg=len(paths),timeout=90000)
  deadline=time.monotonic()+args.upload_timeout
  while time.monotonic()<deadline:
   inv=get_api(page,'/api/upload_files')
   result['server_upload_inventory']=inv
   body=inv.get('body',{})
   items=body.get('files',[]) if isinstance(body,dict) else []
   step('upload_inventory_poll',status=inv.get('status'),files=[{'name':i.get('original_name'),'code':i.get('file_type')} for i in items])
   if len(items)>=len(paths):break
   page.wait_for_timeout(750)
  else:raise TimeoutError('Server upload inventory never reached expected file count')
  # Associate rows with their file names instead of relying on arrival order.
  for f in packet['files']:
   name=Path(f['path']).name
   rows=page.locator('table tbody tr').filter(has_text=name)
   if rows.count()!=1:raise RuntimeError(f'Expected one row for {name}; found {rows.count()}')
   row=rows.first
   select_format(page,row,f['upload_code'],name,step)
   cb=row.locator('p-checkbox input[type="checkbox"]')
   if cb.count() and not cb.is_checked():row.locator('p-checkbox').click()
  page.screenshot(path=str(folder/'configured.png'),full_page=True)
  result['ui_rows']=page.locator('table tbody tr').all_inner_texts()
  result['server_upload_inventory_after_config']=get_api(page,'/api/upload_files')
  for f in packet['files']:
   name=Path(f['path']).name
   wait_file_code(page,name,f['upload_code'],seconds=10)
  step('all_upload_formats_persisted')
  snapshot(page,folder,'04_configured')
  button=page.get_by_role('button',name='Process selected files')
  result['process_enabled']=button.count()>0 and button.is_enabled()
  if not args.submit:result['status']='configured_not_submitted';return result
  step('process_control',enabled=result['process_enabled'])
  if not result['process_enabled']:
   result['status']='ui_rejected';result['visible_text']=page.locator('body').inner_text()[:30000];return result
  button.click(timeout=15000)
  step('process_clicked')
  result['status']='process_clicked'
  deadline=time.monotonic()+args.process_timeout
  previous=None
  progress_ui_captured=False
  terminal_seen_at=None
  result['progress_poll_count']=0
  while time.monotonic()<deadline:
   progress=get_api(page,'/api/progress')
   result['progress_poll_count']+=1
   result['progress_http_status']=progress.get('status')
   body=progress.get('body')
   tasks=body.get('tasks') if isinstance(body,dict) else None
   if isinstance(tasks,list) and tasks and all(isinstance(item,dict) for item in tasks):
    projected=[
     {'task':str(item.get('task') or ''),'status':str(item.get('status') or ''),
      'report_status':str(item.get('report_status') or '')}
     for item in tasks
    ]
    result['progress_tasks']=projected
    result['progress_task_summary']=summarize_progress(tasks)
    fingerprint=json.dumps(projected,sort_keys=True)
    if fingerprint!=previous:
     step('task_transition',tasks=projected)
     append_jsonl(folder/'task_states.jsonl',{'at':now(),'tasks':projected})
     previous=fingerprint
     if not progress_ui_captured:
      snapshot(page,folder,'05_processing_progress')
      progress_ui_captured=(folder/'05_processing_progress.png').is_file()
      result['progress_ui_checkpoint']=progress_ui_captured
    if tasks_terminal(tasks):
     result['terminal_tasks_observed']=True
     result['progress_done']=body.get('done') is True
     result['terminal_state']=result['progress_task_summary']['execution_status']
     if server_conversion_done(body,tasks):
      result['progress_terminal']=True
      break
     if terminal_seen_at is None:
      terminal_seen_at=time.monotonic()
      step('terminal_tasks_waiting_for_server_done')
     elif time.monotonic()-terminal_seen_at>=30:
      result['terminal_tasks_without_server_done']=True
      step('terminal_tasks_no_server_done_after_grace')
      break
   elif progress.get('error') or progress.get('status') not in (200,None):
    step('progress_poll_unavailable',http_status=progress.get('status'))
   page.wait_for_timeout(1500)
  else:result['timed_out_waiting_for_terminal_state']=True
  result['terminal_ui_settled']=(
   wait_for_terminal_ui(page) if result.get('progress_terminal') else False
  )
  step('terminal_ui_settle',settled=result['terminal_ui_settled'],
       server_done=result.get('progress_done'),
       tasks_terminal=result.get('terminal_tasks_observed'))
  if result.get('progress_terminal'):
   snapshot(page,folder,'06_terminal_ui')
  result['last_session']=get_api(page,'/api/session')
  result['final_url']=page.url
  result['visible_text']=page.locator('body').inner_text()[:50000]
  snapshot(page,folder,'after_processing')
  # Router links like /download?token=... navigate to the Download page,
  # not to a file. Only target actual downloadable links.
  for a in page.locator('a[download], a[href*="/api/download"]').all()[:30]:
   try:
    with page.expect_download(timeout=10000):a.click(timeout=7000)
   except Exception as exc:errors.append('download link: '+str(exc))
  result['status']='terminal_result_captured' if result.get('progress_terminal') and result.get('terminal_ui_settled') else 'submitted_pending_or_unknown'
 except Exception as exc:
  result['status']='automation_error';result['error']=str(exc);result['traceback']=traceback.format_exc()
  step('automation_error',error=str(exc))
  snapshot(page,folder,'failure')
  try:page.screenshot(path=str(folder/'error.png'),full_page=True)
  except Exception:pass
 finally:
  evidence=compile_upload_evidence(
   observed_upload_requests,
   result.get('server_upload_inventory_after_config') or {},
   result['files'],
  )
  result['process_response_count']=len(process_responses)
  result['process_http_status']=process_responses[-1] if len(process_responses)==1 else None
  result['finished_at']=now();result['capture_errors']=errors
  try:result['last_url']=page.url
  except Exception:pass
  try:context.tracing.stop(path=str(folder/'trace.zip'))
  except Exception as exc:
   with (folder/'trace_error.txt').open('w') as fp:fp.write(str(exc))
  context.close()
  har=folder/'network.har'
  if har.is_file():
   evidence['har_sha256']=digest(har)
  else:
   evidence['issues'].append('har_unavailable')
   evidence['status']='inconclusive'
  dump(folder/'browser_upload_evidence.json',evidence)
  result['browser_upload_evidence_status']=evidence['status']
  result['browser_upload_evidence_issues']=evidence['issues']
  dump(folder/'result.json',result)
 return result

def main():
 from playwright.sync_api import sync_playwright
 p=argparse.ArgumentParser()
 p.add_argument('--packets',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
 p.add_argument('--site',choices=SITES,default='bmrb-dev');p.add_argument('--cases',nargs='+')
 p.add_argument('--submit',action='store_true');p.add_argument('--allow-blocked',action='store_true');p.add_argument('--allow-unverified-replacement',action='store_true')
 p.add_argument('--allow-maintenance',action='store_true',help='Explicitly permit submission despite a site maintenance notice asking users to refrain')
 mode=p.add_mutually_exclusive_group()
 mode.add_argument('--headless',action='store_true',help='Run browser without a visible window')
 mode.add_argument('--headed',action='store_true',help='Show browser window (default)')
 p.add_argument('--consent-timeout',type=int,default=30)
 p.add_argument('--upload-timeout',type=int,default=120);p.add_argument('--process-timeout',type=int,default=240)
 args=p.parse_args();args.packets=args.packets.resolve();args.output=args.output.resolve()
 try:
  packet_paths=select_packet_paths(args.packets,args.cases)
 except ValueError as exc:
  p.error(str(exc))
 args.output.mkdir(parents=True,exist_ok=True)
 results=[]
 with sync_playwright() as pw:
  browser=pw.chromium.launch(headless=args.headless)
  try:
   for packet_path in packet_paths:
    case=packet_path.parent.name
    result=run_case(browser,args,case,json.loads(packet_path.read_text()))
    results.append(result);print(case,result['status'],flush=True)
  finally:browser.close()
 dump(args.output/'summary.json',results)
 archive=args.output.with_suffix('.zip')
 with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for path in sorted(args.output.rglob('*')):
   if path.is_file():z.write(path,path.relative_to(args.output.parent))
 print('Review archive:',archive)
 return int(any(r['status'] in ('automation_error','ui_rejected','skipped_service_maintenance') for r in results))
if __name__=='__main__':raise SystemExit(main())
