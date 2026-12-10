import unittest
from harness_benchmark.runner import *
from harness_profiler.core import compare

class Tests(unittest.TestCase):
    def run_demo(self, variants=None):
        return experiment(demo_tasks(4), variants or {'structured': structured, 'batched': batched},
                          verify_sum, model='script', environment='fixture-v1', verifier='sum-v1', trials=3)

    def test_pairs(self):
        rows = self.run_demo()
        self.assertEqual(len(rows), 24)
        r = compare(rows, 'structured', 'batched')
        self.assertEqual(r['matched_pairs'], 12)
        self.assertEqual(r['gate'], 'screen_pass')
        self.assertIsNone(r['token_reduction'])
        self.assertGreater(r['baseline_metrics']['mean_tool_calls'], r['candidate_metrics']['mean_tool_calls'])

    def test_failure_retained(self):
        def fail(task):
            raise RuntimeError('fixture')
        rows = self.run_demo({'structured': structured, 'batched': fail})
        self.assertEqual(len(rows), 24)
        self.assertEqual(compare(rows, 'structured', 'batched')['gate'], 'blocked')

    def test_verifier_failure(self):
        rows = self.run_demo({'structured': structured, 'batched': lambda task: Outcome(-1)})
        self.assertEqual(compare(rows, 'structured', 'batched')['lost_successes'], 12)

    def test_order_reproducible(self):
        self.assertEqual([r.variant for r in self.run_demo()], [r.variant for r in self.run_demo()])

    def test_duplicate_tasks(self):
        with self.assertRaises(ValueError):
            experiment([Task('x', (1,)), Task('x', (2,))], {'a': structured, 'b': batched},
                       verify_sum, model='m', environment='e', verifier='v')
