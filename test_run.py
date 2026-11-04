"""Pure logic tests; no live server or Playwright browser required."""
import unittest
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from run import normalize, inventory_files, inventory_item, redact_url, group_for, get_api, select_format, append_jsonl, upload_navigation_candidates, server_conversion_done, wait_for_terminal_ui, click_upload_navigation, maintenance_notice_present, LABELS, TARGETS

class RunnerTests(unittest.TestCase):
 def test_inventory(self):
  response={'status':200,'body':{'files':[{'original_name':'a.str','file_type':'nm-shi'}]}}
  self.assertEqual(inventory_item(response,'a.str')['file_type'],'nm-shi')
  self.assertEqual(inventory_files({'status':400,'body':{'files':[1]}}),[])
  with self.assertRaisesRegex(RuntimeError,'exactly one'):
   inventory_item(response,'nope')
 def test_labels(self):
  for code in LABELS:self.assertTrue(group_for(code))
  self.assertEqual(normalize('PDBx/mmCIF   format'),'pdbx/mmcif format')
 def test_token_redaction(self):
  url='https://host/api/session?token=abc123&x=1'
  result=redact_url(url)
  self.assertIn('redacted',result)
  self.assertNotIn('abc123',result)
 def test_progress_poll_uses_current_browser_session_token(self):
  class Page:
   url='https://example.org/info?token=private-session'
   def evaluate(self,script,path):
    return {'status':200,'body':{'tasks':[]},'requested_path':path}
  reply=get_api(Page(),'/api/progress')
  self.assertEqual(reply['status'],200)
  self.assertEqual(reply['requested_path'],'/api/progress?token=private-session')

 def test_progress_poll_without_token_is_rejected(self):
  class Page:
   url='https://example.org/info'
   def evaluate(self,script,path):
    self.fail('Unauthenticated fetch must not run')
  self.assertIn('refusing unauthenticated request',get_api(Page(),'/api/progress')['error'])

 def test_task_jsonl_is_parseable(self):
  with TemporaryDirectory() as directory:
   path=Path(directory)/'task_states.jsonl'
   for state in ('pending','failed'):
    append_jsonl(path,{'task':'convert_nmr_data','status':state})
   self.assertEqual(
    [json.loads(line)['status'] for line in path.read_text().splitlines()],
    ['pending','failed'],
   )

 def test_unknown_upload_code_already_persisted(self):
  class Row:
   def locator(self,selector):
    raise AssertionError('A selector is unnecessary when code is already persisted')
  with patch('run.get_api',return_value={
   'status':200,'body':{'files':[{
    'ordinal':1,'original_name':'bad.xml','file_type':'nm-pea-any',
   }]}
  }):
   actions=[]
   select_format(object(),Row(),'nm-pea-any','bad.xml',lambda action,**kwargs:actions.append(action))
   self.assertIn('format_already_persisted',actions)

 def test_unknown_upload_code_is_not_guessed(self):
  with patch('run.get_api',return_value={
   'status':200,'body':{'files':[{
    'ordinal':1,'original_name':'bad.xml','file_type':None,
   }]}
  }):
   with self.assertRaisesRegex(RuntimeError,'No substitute format'):
    select_format(object(),object(),'nm-pea-unk','bad.xml',lambda *args,**kwargs:None)

 def test_generic_peak_auto_detect_label_is_scoped_and_verified(self):
  self.assertEqual(group_for('nm-pea-any'),'Spectral peak lists')
  label='any plain text format, auto format detection'
  self.assertEqual(normalize(LABELS['nm-pea-any']),label)
  events=[]
  class Option:
   def get_attribute(self,attribute):
    return None
   def inner_text(self,timeout=None):
    return '  • '+label
   def click(self,timeout=None):
    events.append('selected')
  class Options:
   def count(self):return 1
   def nth(self,index):return Option()
  class Overlay:
   first=None
   def wait_for(self,**kwargs):pass
   def locator(self,selector):
    return Options()
   def is_visible(self):return True
  overlay=Overlay()
  overlay.first=overlay
  class Select:
   def click(self,**kwargs):events.append('opened')
  class Row:
   def locator(self,selector):return Select()
  class Page:
   def locator(self,selector):return overlay
  with patch('run.get_api',return_value={
   'status':200,'body':{'files':[{
    'ordinal':1,'original_name':'bad.xml','file_type':None,
   }]}
  }),patch('run.wait_file_code',return_value=[
    {'file_type':'nm-pea-any','http_status':200}
  ]) as verified:
   select_format(Page(),Row(),'nm-pea-any','bad.xml',lambda action,**kwargs:events.append(action))
  self.assertIn('selected',events)
  self.assertIn('format_persisted',events)
  verified.assert_called_once()

 def test_navigation_diagnostics_redact_session_token(self):
  class Page:
   def evaluate(self,script):
    return [{'tag':'A','outer':'<a href="/upload?token=private">Upload files</a>',
             'href':'/upload?token=private&keep=yes','x':49,'y':164,
             'visible':True}]
  items=upload_navigation_candidates(Page())
  self.assertEqual(len(items),1)
  self.assertNotIn('private',json.dumps(items))
  self.assertNotIn('outer',items[0])
  self.assertEqual(items[0]['href'],'/upload?token=%5Bredacted%5D&keep=yes')

 def test_server_done_requires_both_terminal_tasks_and_explicit_done(self):
  terminal=[{'task':'convert_nmr_data','status':'completed','report_status':'Error'}]
  pending=[{'task':'convert_nmr_data','status':'processing'}]
  self.assertFalse(server_conversion_done({'done':False},terminal))
  self.assertFalse(server_conversion_done({},terminal))
  self.assertFalse(server_conversion_done({'done':True},pending))
  self.assertTrue(server_conversion_done({'done':True},terminal))

 def test_terminal_ui_waits_until_working_disappears(self):
  class Indicator:
   def __init__(self):self.calls=0
   def is_visible(self):
    self.calls+=1
    return self.calls<2
  indicator=Indicator()
  class Page:
   def get_by_text(self,text,exact=False):
    self.assert_text=text
    if text!='Working…' or not exact:raise AssertionError('Wrong UI indicator')
    return indicator
   def wait_for_timeout(self,ms):
    if ms!=500:raise AssertionError('Wrong UI wait')
  self.assertTrue(wait_for_terminal_ui(Page(),seconds=1))

 def test_older_frontend_proceeds_via_consent_button(self):
  class FileInput:
   def count(self):return 0
   def wait_for(self,**kwargs):
    if kwargs.get('state')!='attached':
     raise AssertionError('Upload input wait must require attachment')
  class Proceed:
   def count(self):return 1
   def is_visible(self):return True
   def click(self,**kwargs):calls.append('proceed_clicked')
  class Page:
   url='https://dev.extract.bmrb.io/info'
   def locator(self,selector):
    if selector!='input[type="file"]':raise AssertionError('unexpected selector')
    return FileInput()
   def get_by_role(self,role,name,exact=False):
    if (role,name,exact)!=('button','Proceed to file upload',True):
     raise AssertionError('unexpected control')
    return Proceed()
   def wait_for_function(self,script,timeout):
    if 'token' not in script:raise AssertionError('Must wait for token')
    calls.append('token_waited')
  calls=[]
  events=[]
  with TemporaryDirectory() as directory:
   click_upload_navigation(Page(),lambda name,**kwargs:events.append(name),
                           Path(directory),1000)
  self.assertEqual(calls,['token_waited','proceed_clicked'])
  self.assertIn('upload_proceeded_via_consent_button',events)
  self.assertNotIn('upload_sidebar_clicked',events)

 def test_missing_session_refuses_to_click_proceed(self):
  class FileInput:
   def count(self):return 0
  class Proceed:
   def count(self):return 1
   def is_visible(self):return True
   def click(self,**kwargs):raise AssertionError('Do not click without token')
  class Page:
   url='https://dev.extract.bmrb.io/info'
   def locator(self,selector):return FileInput()
   def get_by_role(self,role,name,exact=False):return Proceed()
   def wait_for_function(self,script,timeout):
    raise TimeoutError('session token not issued')
  with TemporaryDirectory() as directory,patch('run.snapshot') as snapshot:
   with self.assertRaisesRegex(RuntimeError,'no token-bound session'):
    click_upload_navigation(Page(),lambda *args,**kwargs:None,
                            Path(directory),1000)
   snapshot.assert_called_once()

 def test_sidebar_fallback_when_no_proceed_control(self):
  class FileInput:
   attached=False
   def count(self):return int(self.attached)
   def wait_for(self,**kwargs):self.attached=True
  file_input=FileInput()
  class Proceed:
   def count(self):return 0
  class Link:
   def bounding_box(self):
    return {'x':49,'width':90,'height':26}
   def click(self,**kwargs):file_input.attached=True
  class Links:
   def count(self):return 1
   def nth(self,index):return Link()
  class Page:
   url='https://bmrb-extract.pdbj.org/info'
   def locator(self,selector):return file_input
   def get_by_role(self,role,name,exact=False):return Proceed()
   def get_by_text(self,text,exact=False):return Links()
  events=[]
  with TemporaryDirectory() as directory,patch('run.upload_navigation_candidates',return_value=[]):
   click_upload_navigation(Page(),lambda name,**kwargs:events.append(name),
                           Path(directory),2000)
  self.assertTrue(file_input.attached)
  self.assertIn('upload_sidebar_clicked',events)
  self.assertNotIn('upload_proceeded_via_consent_button',events)

 def test_maintenance_notice_is_a_submission_guard(self):
  notice='This service is under maintenance. Please refrain from doing so at this time.'
  self.assertTrue(maintenance_notice_present(notice))
  self.assertFalse(maintenance_notice_present('Welcome to the production service.'))

 def test_workflows(self):
  self.assertEqual(set(TARGETS),{'onedep','replace','bmrbdep'})

if __name__=='__main__':unittest.main()
