"""Run an end-to-end, scripted harness experiment. This is not a real LLM or Bash benchmark."""
import argparse
import json
from pathlib import Path
import random
import tempfile
import uuid
from harness_profiler.core import compare, save
from harness_runtime.runtime import Action, Turn, Tool, Registry, Budget, Checkpoint
from harness_runtime.packaging import AgentPackage, CapabilityRef
from harness_runtime.telemetry import execute_profiled, RunIdentity, Verdict
from .runner import Task, demo_tasks


class ScriptedPolicy:
    """Same deterministic policy for both variants; no synthetic token counts."""
    def __init__(self, count):
        self.count = count

    def complete(self, messages, tools):
        outputs = [m['content'] for m in messages if m['role'] == 'tool']
        names = {t['name'] for t in tools}
        if 'read_all' in names:
            if not outputs:
                return Turn(actions=[Action('read_all', {})])
            return Turn(str(sum(json.loads(outputs[0]))))
        if 'read_value' not in names:
            raise RuntimeError('unknown fixture tool configuration')
        if len(outputs) < self.count:
            return Turn(actions=[Action('read_value', {'index': len(outputs)})])
        return Turn(str(sum(int(v) for v in outputs)))


def fixture_tools(task: Task):
    def read_value(args):
        if set(args) != {'index'} or type(args['index']) is not int or not 0 <= args['index'] < len(task.payload):
            raise ValueError('invalid fixture index')
        return str(task.payload[args['index']])

    def read_all(args):
        if args:
            raise ValueError('read_all accepts no arguments')
        return json.dumps(task.payload)

    return Registry([
        Tool('read_value','Read one fixture value',{'type':'object','properties':{'index':{'type':'integer'}},'required':['index'],'additionalProperties':False},read_value,False,'1.0'),
        Tool('read_all','Read all fixture values in one call',{'type':'object','properties':{},'additionalProperties':False},read_all,False,'1.0'),
    ])


def run_runtime_suite(tasks: list[Task], *, trials: int = 3, seed: int = 42):
    if not tasks or type(trials) is not int or trials < 1 or len({t.key for t in tasks}) != len(tasks):
        raise ValueError('need unique tasks and positive trials')
    if any(len(t.payload) > 24 or not all(type(x) is int for x in t.payload) for t in tasks):
        raise ValueError('fixture exceeds scripted bounds')
    rng = random.Random(seed)
    rows = []
    for task in tasks:
        for trial in range(trials):
            variants = ['structured', 'batched']
            rng.shuffle(variants)
            for variant in variants:
                capability = 'read_value' if variant == 'structured' else 'read_all'
                package = AgentPackage('sum-fixture',variant+'-v1','scripted-policy-v1',
                                       (CapabilityRef(capability,'1.0'),),Budget(turns=32,tool_calls=32))
                harness = package.build(ScriptedPolicy(len(task.payload)),fixture_tools(task),model_identity='scripted-policy-v1')
                identity = RunIdentity(uuid.uuid4().hex,task.key,trial,variant,'runtime-fixture-v1','exact-sum-v1')
                with tempfile.TemporaryDirectory() as d:
                    execution = execute_profiled(harness, f'Sum all {len(task.payload)} fixture values.',
                                                 Checkpoint(Path(d)/'checkpoint.json'),identity,
                                                 lambda result: Verdict(result == str(sum(task.payload)),0))
                    rows.append(execution.record)
    return rows


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', default='runtime-runs.jsonl')
    p.add_argument('--trials', type=int, default=3)
    p.add_argument('--seed', type=int, default=42)
    a = p.parse_args()
    output = Path(a.output)
    if output.exists():
        p.error('output already exists; choose a new path')
    rows = run_runtime_suite(demo_tasks(),trials=a.trials,seed=a.seed)
    save(output, rows)
    print(json.dumps(compare(rows,'structured','batched'),indent=2))


if __name__ == '__main__':
    main()
