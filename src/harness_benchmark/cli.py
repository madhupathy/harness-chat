import argparse
import json
from harness_profiler.core import compare, save
from .runner import experiment, demo_tasks, structured, batched, verify_sum


def main():
    p = argparse.ArgumentParser(description='Scripted batching demo; not a model or Bash benchmark')
    p.add_argument('--output', default='scripted-runs.jsonl')
    p.add_argument('--trials', type=int, default=3)
    p.add_argument('--seed', type=int, default=42)
    a = p.parse_args()
    rows = experiment(demo_tasks(), {'structured': structured, 'batched': batched},
                      verify_sum, model='scripted-no-llm', environment='python-in-process-v1',
                      verifier='sum-v1', trials=a.trials, seed=a.seed)
    save(a.output, rows)
    print(json.dumps(compare(rows, 'structured', 'batched'), indent=2))
