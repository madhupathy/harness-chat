import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from dataclasses import asdict
from pathlib import Path
from unittest.mock import patch

from harness_chat.portal import application
from harness_profiler.core import Run, Span, compare, load, recommendations, save


def run(variant, model_count=0, tool_count=0, **coverage):
    spans = [Span(kind, i, i + 1) for kind, count in
             [('model', model_count), ('tool', tool_count)] for i in range(count)]
    return Run(variant, 'fixture', 0, 'm', variant, 'env', 'verifier', 100,
               True, 0, spans=spans, **coverage)


class CallCoverageTests(unittest.TestCase):
    def test_legacy_unknown_and_explicit_zero_remain_distinct(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'trace.jsonl'
            a, b = run('a'), run('b', model_call_coverage='complete')
            legacy = asdict(a)
            del legacy['model_call_coverage'], legacy['tool_call_coverage']
            path.write_text(json.dumps(legacy) + '\n' + json.dumps(asdict(b)) + '\n')
            a, b = load(path)
            result = compare([a, b], 'a', 'b', min_pairs=1)
        before, after = result['baseline_metrics'], result['candidate_metrics']
        self.assertEqual(before['mean_observed_model_calls'], 0)
        self.assertIsNone(before['mean_model_calls'])
        self.assertEqual(before['call_coverage']['model']['unknown'], 1)
        self.assertEqual(after['mean_model_calls'], 0)
        self.assertEqual(result['gate'], 'screen_pass')

    def test_partial_model_does_not_hide_complete_tool_counts(self):
        a = run('a', 4, 4, model_call_coverage='complete', tool_call_coverage='complete')
        b = run('b', 1, 2, model_call_coverage='partial', tool_call_coverage='complete')
        result = compare([a, b], 'a', 'b', min_pairs=1)
        self.assertEqual(set(result['call_coverage_warnings']), {'model'})
        self.assertEqual(result['candidate_metrics']['mean_observed_model_calls'], 1)
        self.assertIsNone(result['candidate_metrics']['mean_model_calls'])
        self.assertEqual(result['candidate_metrics']['call_coverage']['model']['partial'], 1)
        self.assertEqual(result['baseline_metrics']['mean_tool_calls'], 4)
        self.assertEqual(result['candidate_metrics']['mean_tool_calls'], 2)
        recs = ' '.join(recommendations(result))
        self.assertNotIn('repeated planning', recs)
        self.assertIn('batch compatible', recs)

    def test_invalid_declaration(self):
        with self.assertRaisesRegex(ValueError, 'invalid call coverage'):
            run('a', model_call_coverage=['complete'])

    def test_cli_and_portal_do_not_report_partial_as_total(self):
        rows = [run('a', 4, model_call_coverage='complete'),
                run('b', 1, model_call_coverage='partial')]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'trace.jsonl'
            save(path, rows)
            cli = subprocess.check_output(
                [sys.executable, '-c', 'from harness_profiler.cli import main; main()',
                 str(path), '--baseline', 'a', '--candidate', 'b', '--profiles'],
                text=True)
            raw = json.dumps({'dataset': 'upload', 'jsonl': path.read_text()}).encode()
        cli = json.loads(cli)
        self.assertEqual(cli['profiles'][1]['model_calls'], 1)
        self.assertIsNone(cli['candidate_metrics']['mean_model_calls'])
        seen = []
        env = {'PATH_INFO': '/api/analyze', 'REQUEST_METHOD': 'POST',
               'CONTENT_TYPE': 'application/json', 'CONTENT_LENGTH': str(len(raw)),
               'wsgi.input': io.BytesIO(raw)}
        with patch.dict(os.environ, {'HARNESS_ALLOW_UPLOADS': '1'}):
            body = application(env, lambda status, headers: seen.append(status))
        self.assertEqual(seen, ['200 OK'])
        portal = json.loads(b''.join(body))
        self.assertIn('coverage is incomplete or unknown', portal['answer'])
        self.assertEqual(portal['comparison']['call_coverage_warnings'],
                         cli['call_coverage_warnings'])
