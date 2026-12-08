"""Typed, read-only analysis and chart payloads. The model never computes metrics."""
from dataclasses import dataclass
from typing import Protocol
from harness_profiler.core import Run, compare, profile, recommendations

ACTIONS = ('compare', 'heatmap', 'recommend', 'timeline')
PHASES = ('model','tool','context','queue','policy','checkpoint','orchestrator','eval','other','unattributed')


@dataclass(frozen=True)
class AnalysisRequest:
    action: str
    baseline: str
    candidate: str
    run_id: str | None = None


class Selector(Protocol):
    def select(self, question: str, baseline: str, candidate: str, variants: tuple[str, ...]) -> AnalysisRequest: ...


class Analyst:
    def __init__(self, runs: list[Run], baseline: str, candidate: str):
        self.runs = tuple(runs)
        self.variants = tuple(sorted({r.variant for r in runs}))
        self.baseline = baseline
        self.candidate = candidate
        if len({r.run_id for r in runs}) != len(runs):
            raise ValueError('duplicate run identity')
        self._validate(AnalysisRequest('compare', baseline, candidate))

    def _validate(self, request):
        if not isinstance(request, AnalysisRequest) or request.action not in ACTIONS:
            raise ValueError('unknown analysis action')
        if request.baseline == request.candidate or request.baseline not in self.variants or request.candidate not in self.variants:
            raise ValueError('choose two existing distinct variants')
        if request.action == 'timeline' and (not isinstance(request.run_id, str) or not request.run_id):
            raise ValueError('timeline needs an existing opaque run ID')
        if request.action != 'timeline' and request.run_id is not None:
            raise ValueError('unexpected run ID')

    def analyze(self, request: AnalysisRequest):
        self._validate(request)
        result = compare(self.runs, request.baseline, request.candidate)
        keys = ({r.key for r in self.runs if r.variant == request.baseline} &
                {r.key for r in self.runs if r.variant == request.candidate})
        selected = [r for r in self.runs if r.key in keys and r.variant in (request.baseline, request.candidate)]
        # Only opaque run IDs identify supporting evidence. Raw task names and payloads are not exposed.
        evidence = sorted(r.run_id for r in selected)
        payload = {'schema_version': 1, 'action': request.action, 'comparison': result,
                   'evidence_run_ids': evidence}
        if request.action == 'recommend':
            payload['hypotheses'] = recommendations(result)
        elif request.action == 'heatmap':
            cells = []
            for variant in (request.baseline, request.candidate):
                profiles = [profile(r) for r in selected if r.variant == variant]
                for phase in PHASES:
                    values = [p['unattributed_ms'] for p in profiles] if phase == 'unattributed' else [p['active_ms'][phase] for p in profiles if phase in p['active_ms']]
                    cells.append({'variant': variant, 'phase': phase,
                                  'mean_observed_ms': sum(values)/len(values) if values else None,
                                  'observed_runs': len(values), 'matched_runs': len(profiles)})
            payload['chart'] = {'type': 'heatmap', 'x': 'variant', 'y': 'phase', 'value': 'mean_observed_ms', 'unit': 'ms', 'data': cells,
                                'warning': 'Inclusive phase durations may overlap. Means use observed spans only; missing coverage is not zero.'}
        elif request.action == 'timeline':
            run = next((r for r in selected if r.run_id == request.run_id), None)
            if run is None:
                raise ValueError('run not found in matched cohort')
            payload['chart'] = {'type': 'timeline', 'unit': 'ms', 'run_id': run.run_id,
                                'wall_ms': run.wall_ms,
                                'data': [{'phase': s.kind, 'start_ms': s.start_ms, 'end_ms': s.end_ms} for s in run.spans]}
        self.baseline, self.candidate = request.baseline, request.candidate
        return payload

    def ask(self, question: str, selector: Selector):
        if not isinstance(question, str) or not question.strip() or len(question) > 8000:
            raise ValueError('question must be nonempty and bounded')
        request = selector.select(question, self.baseline, self.candidate, self.variants)
        return self.analyze(request)
