import unittest,tempfile,json
from pathlib import Path
from harness_benchmark.public_suite import tasks,public_manifest,materialize,verify
class Tests(unittest.TestCase):
    def test_manifest(self):
        m=public_manifest()
        self.assertEqual(len(m['tasks']),6)
        self.assertEqual(m,public_manifest())
        self.assertEqual(m['split'],'public-development')
        self.assertNotIn('rubric',m['tasks'][0])
    def test_gold(self):
        for t in tasks():
            self.assertTrue(verify(t,json.dumps({f:v for _,f,v in t.rubric}).encode())['all_pass'])
    def test_reject_partial_and_extra(self):
        t=tasks()[0]
        self.assertFalse(verify(t,b'{}')['all_pass'])
        d={f:v for _,f,v in t.rubric};d['extra']=1
        self.assertFalse(verify(t,json.dumps(d).encode())['all_pass'])
    def test_bool_not_number(self):
        t=tasks()[2]
        self.assertFalse(verify(t,b'{"allowed":0,"controlling_revision":2,"reason_code":"RESTRICTED_EXPORT"}')['all_pass'])
    def test_duplicate_and_oversize(self):
        t=tasks()[0]
        self.assertFalse(verify(t,b'{"order_id":"a","order_id":"PO-17"}')['all_pass'])
        self.assertFalse(verify(t,b'x'*65537)['all_pass'])
    def test_materialize(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'new';t=tasks()[0];m=materialize(t,p)
            self.assertEqual(m['artifact'],'result.json')
            self.assertEqual({f.name for f in p.iterdir()},set(t.files))
            with self.assertRaises(FileExistsError):materialize(t,p)
