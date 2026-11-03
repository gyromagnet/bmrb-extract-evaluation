"""Pure logic tests; no live server or Playwright browser required."""
import unittest
from run import normalize, inventory_files, inventory_item, redact_url, group_for, LABELS, TARGETS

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
 def test_workflows(self):
  self.assertEqual(set(TARGETS),{'onedep','replace','bmrbdep'})

if __name__=='__main__':unittest.main()
