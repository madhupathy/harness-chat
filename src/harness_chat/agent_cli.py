"""Conversational analysis agent. No network unless explicitly enabled."""
import argparse
import json
import os
from harness_profiler.core import load
from .analysis import Analyst, AnalysisRequest
from .selector import OpenAISelector


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('file')
    p.add_argument('--baseline', required=True)
    p.add_argument('--candidate', required=True)
    p.add_argument('--action', choices=['compare','heatmap','recommend','timeline'])
    p.add_argument('--run-id')
    p.add_argument('--ask')
    p.add_argument('--llm', action='store_true', help='Opt in to sending questions and variant labels to a configured model')
    a = p.parse_args()
    session = Analyst(load(a.file), a.baseline, a.candidate)
    if a.action:
        print(json.dumps(session.analyze(AnalysisRequest(a.action, a.baseline, a.candidate, a.run_id)), indent=2, allow_nan=False))
        return
    if not a.llm:
        p.error('use --action for local analysis or --llm for model-routed questions')
    if not os.getenv('HARNESS_MODEL_URL') or not os.getenv('HARNESS_MODEL_NAME'):
        p.error('configure HARNESS_MODEL_URL and HARNESS_MODEL_NAME; optionally HARNESS_MODEL_API_KEY')
    selector = OpenAISelector(os.environ['HARNESS_MODEL_URL'], os.environ['HARNESS_MODEL_NAME'], os.getenv('HARNESS_MODEL_API_KEY'))
    if a.ask:
        print(json.dumps(session.ask(a.ask, selector), indent=2, allow_nan=False))
        return
    print('Model-routed analysis: questions and variant labels are sent to the configured provider. Type exit.')
    while True:
        try:
            q = input('> ')
        except (EOFError, KeyboardInterrupt):
            return
        if q.strip().lower() == 'exit':
            return
        try:
            print(json.dumps(session.ask(q, selector), indent=2, allow_nan=False))
        except Exception as exc:
            print('Analysis failed:', type(exc).__name__)
