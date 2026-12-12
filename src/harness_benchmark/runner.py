"""Paired experiment runner. Scripted demo is not a live LLM benchmark."""
from dataclasses import dataclass, field
from collections.abc import Callable, Mapping
import random
import time
import uuid
from harness_profiler.core import Run, Span

@dataclass(frozen=True)
class Task:
    key: str
    payload: tuple[int, ...]

@dataclass(frozen=True)
class Outcome:
    value: int
    spans: tuple[Span, ...] = ()
    input_tokens: int | None = None
    output_tokens: int | None = None
    cost_usd: float | None = None
    policy_violations: int = 0
    model_call_coverage: str = 'unknown'
    tool_call_coverage: str = 'unknown'

Execute = Callable[[Task], Outcome]
Verify = Callable[[Task, Outcome], bool]

def experiment(tasks: list[Task], variants: Mapping[str, Execute], verify: Verify,
               *, model: str, environment: str, verifier: str, trials: int = 3,
               seed: int = 42) -> list[Run]:
    """Randomize order within each matched trial. The caller owns environment resets.

    A failed execution or verifier becomes a failed observation, not a dropped sample.
    Unreported usage stays unknown. This is a sequential, in-process runner, not isolation.
    """
    if not tasks or len(variants) < 2 or type(trials) is not int or trials < 1:
        raise ValueError('need tasks, two variants and positive trials')
    if len({t.key for t in tasks}) != len(tasks):
        raise ValueError('duplicate task identity')
    if not all(isinstance(x, str) and x for x in [model, environment, verifier, *variants, *(t.key for t in tasks)]):
        raise ValueError('invalid identity')
    rng = random.Random(seed)
    rows = []
    for task in tasks:
        for trial in range(trials):
            order = list(variants)
            rng.shuffle(order)
            for variant in order:
                start = time.monotonic_ns()
                result = None
                try:
                    result = variants[variant](task)
                    if not isinstance(result, Outcome):
                        raise TypeError('executor must return Outcome')
                except Exception:
                    result = None
                wall = (time.monotonic_ns() - start) / 1e6
                accepted = False
                if result is not None:
                    try:
                        accepted = verify(task, result) is True
                    except Exception:
                        pass
                rows.append(Run(uuid.uuid4().hex, task.key, trial, model, variant,
                                environment, verifier, wall, accepted,
                                result.policy_violations if result else 0,
                                input_tokens=result.input_tokens if result else None,
                                output_tokens=result.output_tokens if result else None,
                                cost_usd=result.cost_usd if result else None,
                                spans=list(result.spans) if result else [],
                                model_call_coverage=result.model_call_coverage if result else 'unknown',
                                tool_call_coverage=result.tool_call_coverage if result else 'unknown'))
    return rows


def demo_tasks(n: int = 12) -> list[Task]:
    return [Task(f'sum-fixture-v1-{i}', tuple(range(i + 1))) for i in range(1, n + 1)]


def structured(task: Task) -> Outcome:
    start = time.monotonic_ns()
    spans = []
    total = 0
    for value in task.payload:
        a = (time.monotonic_ns() - start) / 1e6
        total += value
        spans.append(Span('tool', a, (time.monotonic_ns() - start) / 1e6, 'scripted-add'))
    return Outcome(total, tuple(spans), model_call_coverage='complete', tool_call_coverage='complete')


def batched(task: Task) -> Outcome:
    start = time.monotonic_ns()
    total = sum(task.payload)
    return Outcome(total, (Span('tool', 0, (time.monotonic_ns() - start) / 1e6, 'scripted-batch'),),
                   model_call_coverage='complete', tool_call_coverage='complete')


def verify_sum(task: Task, outcome: Outcome) -> bool:
    return outcome.value == sum(task.payload)
