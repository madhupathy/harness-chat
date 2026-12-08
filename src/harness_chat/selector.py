"""Opt-in model routing. Only the question and approved variant labels leave this process."""
import json
import urllib.parse
import urllib.request
import math
from .analysis import ACTIONS, AnalysisRequest


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class OpenAISelector:
    def __init__(self, base_url: str, model: str, api_key: str | None = None, timeout: float = 20):
        u = urllib.parse.urlsplit(base_url)
        if not u.hostname or (u.scheme != 'https' and not (u.scheme == 'http' and u.hostname in {'localhost','127.0.0.1','::1'})):
            raise ValueError('HTTPS or local loopback required')
        if u.username or u.password or u.query or u.fragment or not model or not math.isfinite(timeout) or timeout <= 0:
            raise ValueError('invalid provider configuration')
        self.url = base_url.rstrip('/') + '/chat/completions'
        self.model, self.api_key, self.timeout = model, api_key, timeout
        self.opener = urllib.request.build_opener(_NoRedirect())

    def select(self, question, baseline, candidate, variants):
        instruction = ('Choose one read-only analysis action. Return only a JSON object with action, baseline, candidate, run_id. '
                       'Allowed actions: compare, heatmap, recommend, timeline. Use current variants unless user explicitly changes them. '
                       'Use a null run_id unless timeline is requested with an explicit opaque run ID. Do not execute any commands or answer the question.')
        data = {'question': question, 'current_baseline': baseline, 'current_candidate': candidate, 'allowed_variants': variants}
        request = {'model': self.model, 'messages': [{'role':'system','content':instruction},
                    {'role':'user','content':json.dumps(data)}], 'response_format': {'type':'json_object'}}
        headers = {'Content-Type':'application/json'}
        if self.api_key:
            headers['Authorization'] = 'Bearer ' + self.api_key
        req = urllib.request.Request(self.url, data=json.dumps(request).encode(), headers=headers)
        with self.opener.open(req, timeout=self.timeout) as resp:
            raw = resp.read(1_000_001)
        if len(raw) > 1_000_000:
            raise ValueError('oversized model response')
        message = json.loads(raw)['choices'][0]['message']['content']
        plan = json.loads(message)
        if not isinstance(plan, dict) or set(plan) != {'action','baseline','candidate','run_id'}:
            raise ValueError('invalid analysis plan')
        if not all(isinstance(plan[k], str) for k in ('action','baseline','candidate')):
            raise ValueError('invalid analysis fields')
        if plan['action'] not in ACTIONS or plan['baseline'] not in variants or plan['candidate'] not in variants:
            raise ValueError('unrecognized analysis action or variant')
        return AnalysisRequest(**plan)
