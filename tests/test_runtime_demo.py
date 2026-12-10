import unittest
from harness_benchmark.runner import demo_tasks, Task
from harness_benchmark.runtime_demo import run_runtime_suite
from harness_profiler.core import compare


class Tests(unittest.TestCase):
    def test_end_to_end(self):
        rows=run_runtime_suite(demo_tasks(4),trials=3)
        self.assertEqual(len(rows),24)
        r=compare(rows,'structured','batched')
        self.assertEqual(r['matched_pairs'],12)
        self.assertEqual(r['gate'],'screen_pass')
        self.assertEqual(r['baseline_metrics']['success_rate'],1.0)
        self.assertEqual(r['candidate_metrics']['success_rate'],1.0)
        self.assertEqual(r['candidate_metrics']['mean_model_calls'],2.0)
        self.assertEqual(r['candidate_metrics']['mean_tool_calls'],1.0)
        self.assertGreater(r['baseline_metrics']['mean_model_calls'],2.0)
        self.assertIsNone(r['token_reduction'])
        self.assertIsNone(r['cost_reduction'])
        self.assertTrue(all(s.name in {'complete','tool','verification','persist','budget','authorize'} for row in rows for s in row.spans))

    def test_fixture_bounds(self):
        with self.assertRaises(ValueError):run_runtime_suite([Task('too-large',tuple(range(25)))])

    def test_unique_identity(self):
        rows=run_runtime_suite(demo_tasks(2),trials=1)
        self.assertEqual(len({r.run_id for r in rows}),4)
        self.assertEqual(len({r.model for r in rows}),1)
