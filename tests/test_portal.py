import unittest, json, io, os
from dataclasses import asdict
from unittest.mock import patch
from harness_chat.portal import analyze, demo, application, parse_runs
class Tests(unittest.TestCase):
    def test_demo(self):
        x=analyze({'dataset':'demo','question':'optimize'})
        self.assertEqual(x['comparison']['matched_pairs'],12)
        self.assertEqual(x['action'],'recommend')
        self.assertIn('Synthetic',x['origin'])
        self.assertTrue(all(h['status']=='hypothesis_not_tested' for h in x['hypotheses']))
    def test_baseline_only(self):
        s='\n'.join(json.dumps(asdict(r)) for r in demo() if r.variant=='structured')
        x=analyze({'dataset':'upload','jsonl':s},True)
        self.assertIsNone(x['comparison'])
        self.assertEqual(x['summary']['runs'],12)
    def test_upload_denied(self):
        with self.assertRaises(ValueError):analyze({'dataset':'upload','jsonl':'{}'})
    def test_invalid_variant(self):
        with self.assertRaises(ValueError):analyze({'dataset':'demo','baseline':'unknown'})
    def test_parse_duplicate(self):
        r=json.dumps(asdict(demo()[0]))
        with self.assertRaises(ValueError):parse_runs(r+'\n'+r)
    def test_raw_span_name_discarded(self):
        d=asdict(demo()[0]);d['spans'][0]['name']='PRIVATE_MARKER'
        self.assertNotIn('PRIVATE_MARKER',str(parse_runs(json.dumps(d))))
    def test_http(self):
        raw=json.dumps({'dataset':'demo'}).encode();seen=[]
        body=application({'PATH_INFO':'/api/analyze','REQUEST_METHOD':'POST','CONTENT_TYPE':'application/json','CONTENT_LENGTH':str(len(raw)),'wsgi.input':io.BytesIO(raw)},lambda status,headers:seen.append((status,dict(headers))))
        self.assertEqual(seen[0][0],'200 OK');self.assertIn('no-store',seen[0][1]['Cache-Control'])
        self.assertEqual(json.loads(b''.join(body))['comparison']['matched_pairs'],12)
    def test_assets(self):
        seen=[];body=application({'PATH_INFO':'/','REQUEST_METHOD':'GET'},lambda s,h:seen.append(s))
        self.assertEqual(seen,['200 OK']);self.assertIn(b'Harness',b''.join(body))
    def test_limit(self):
        seen=[];application({'PATH_INFO':'/api/analyze','REQUEST_METHOD':'POST','CONTENT_TYPE':'application/json','CONTENT_LENGTH':'9999999','wsgi.input':io.BytesIO()},lambda s,h:seen.append(s))
        self.assertEqual(seen,['413 Payload Too Large'])
