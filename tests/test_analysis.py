import unittest
from harness_profiler.core import Run, Span
from harness_chat.analysis import Analyst, AnalysisRequest
from harness_chat.selector import OpenAISelector


def record(variant, i, spans):
    return Run(f'{variant}-{i}',f't{i}',0,'m',variant,'e','v',100,True,0,10,2,spans=spans)


class MockSelector:
    def __init__(self, action):
        self.action = action
    def select(self, question, baseline, candidate, variants):
        return AnalysisRequest(self.action, baseline, candidate)


class Tests(unittest.TestCase):
    def setUp(self):
        self.rows = [record('structured',1,[Span('model',0,60,'PRIVATE_MARKER')]),
                     record('bash',1,[Span('model',0,30)]),
                     record('structured',2,[Span('model',0,50)]),
                     record('bash',2,[])]
        self.session = Analyst(self.rows, 'structured', 'bash')

    def test_heatmap_coverage(self):
        x = self.session.ask('show heatmap', MockSelector('heatmap'))
        cell = next(c for c in x['chart']['data'] if c['variant']=='bash' and c['phase']=='model')
        self.assertEqual((cell['mean_observed_ms'],cell['observed_runs'],cell['matched_runs']),(30,1,2))
        unknown = next(c for c in x['chart']['data'] if c['variant']=='bash' and c['phase']=='tool')
        self.assertIsNone(unknown['mean_observed_ms'])
        self.assertNotIn('PRIVATE_MARKER',str(x))

    def test_timeline(self):
        x = self.session.analyze(AnalysisRequest('timeline','structured','bash','structured-1'))
        self.assertEqual(x['chart']['data'],[{'phase':'model','start_ms':0,'end_ms':60}])
        self.assertNotIn('PRIVATE_MARKER',str(x))

    def test_disallowed_action(self):
        with self.assertRaises(ValueError):self.session.ask('run shell',MockSelector('shell'))

    def test_unrecognized_variant(self):
        with self.assertRaises(ValueError):self.session.analyze(AnalysisRequest('compare','structured','unknown'))

    def test_out_of_cohort(self):
        s = Analyst(self.rows+[record('structured',3,[])], 'structured','bash')
        with self.assertRaises(ValueError):s.analyze(AnalysisRequest('timeline','structured','bash','structured-3'))

    def test_insecure_provider(self):
        with self.assertRaises(ValueError):OpenAISelector('http://example.com/v1','m')

    def test_provider_route_only(self):
        import json
        from unittest.mock import Mock
        selector = OpenAISelector('https://example.invalid/v1','model','fake-key')
        response = Mock()
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=False)
        response.read.return_value = json.dumps({'choices':[{'message':{'content':json.dumps({'action':'heatmap','baseline':'structured','candidate':'bash','run_id':None})}}]}).encode()
        selector.opener = Mock()
        selector.opener.open.return_value = response
        result = self.session.ask('show heatmap',selector)
        self.assertEqual(result['chart']['type'],'heatmap')
        sent = selector.opener.open.call_args.args[0]
        self.assertNotIn(b'PRIVATE_MARKER',sent.data)
        self.assertNotIn(b'fake-key',sent.data)
        self.assertIn(b'show heatmap',sent.data)

    def test_provider_invalid_plan(self):
        import json
        from unittest.mock import Mock
        selector = OpenAISelector('https://example.invalid/v1','model')
        response = Mock()
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=False)
        response.read.return_value = json.dumps({'choices':[{'message':{'content':json.dumps({'action':'shell','baseline':'structured','candidate':'bash','run_id':None})}}]}).encode()
        selector.opener = Mock()
        selector.opener.open.return_value = response
        with self.assertRaises(ValueError):self.session.ask('execute shell',selector)
