"""Stateless, read-only benchmark portal. Local uploads opt-in; no execution or provider calls."""
import json, os, math
from pathlib import Path
from harness_profiler.core import Run, Span, profile, summarize
from .analysis import Analyst, AnalysisRequest, PHASES

MAX_BYTES=1_048_576
MAX_RUNS=1000
MAX_SPANS=128
ASSETS=Path(__file__).with_name('web')
SOURCES={
 'freehand':'https://arxiv.org/abs/2612.02442',
 'meta-harness':'https://arxiv.org/abs/2603.28052',
 'evolution':'https://huggingface.co/spaces/joelniklaus/harness-optimization',
 'mgh':'https://alexzhang13.github.io/blog/2026/mgh/',
 'lab':'https://www.harvey.ai/blog/introducing-harveys-legal-agent-benchmark'
}
def reject_constant(x): raise ValueError('nonfinite JSON value')

def decode(text):
    return json.loads(text,parse_constant=reject_constant)

def parse_runs(text):
    if not isinstance(text,str) or len(text.encode('utf-8'))>MAX_BYTES:raise ValueError('trace exceeds limit')
    lines=[x for x in text.splitlines() if x.strip()]
    if not 1<=len(lines)<=MAX_RUNS:raise ValueError('invalid record count')
    rows=[];ids=set()
    for line in lines:
        d=decode(line)
        if not isinstance(d,dict):raise ValueError('expected record')
        for k in ('run_id','task','model','variant','environment','verifier'):
            if not isinstance(d.get(k),str) or not 1<=len(d[k])<=128:raise ValueError('invalid opaque identity')
        spans=d.get('spans',[])
        if not isinstance(spans,list) or len(spans)>MAX_SPANS:raise ValueError('span limit exceeded')
        # Never retain arbitrary span names or payloads.
        d['spans']=[Span(s['kind'],s['start_ms'],s['end_ms'],s['kind']) for s in spans
                    if isinstance(s,dict) and set(s)<= {'kind','start_ms','end_ms','name'}]
        if len(d['spans'])!=len(spans):raise ValueError('unexpected span fields')
        r=Run(**d)
        if r.run_id in ids:raise ValueError('duplicate run ID')
        ids.add(r.run_id);rows.append(r)
    return rows

def demo():
    """Fixed synthetic traces, not measured model benchmark results."""
    rows=[]
    for i in range(12):
        for variant in ('structured','minimal'):
            b=variant=='structured'
            durations=[('model', 500 if b else 420),('tool',180 if b else 90),('context',75 if b else 30),('checkpoint',45 if b else 20)]
            spans=[];t=0
            for k,v in durations:
                spans.append(Span(k,t,t+v+i,k));t+=v+i
            rows.append(Run(f'demo-{i}-{variant}',f'task-{i}',0,'synthetic-model',variant,'fixture-v1','fixture-verifier',t+10,True,0,1200 if b else 700,200,0,.014 if b else .009,spans,model_call_coverage='complete',tool_call_coverage='complete'))
    return rows

def heatmap(rows,variants):
    cells=[]
    for v in variants:
        ps=[profile(r) for r in rows if r.variant==v]
        for k in PHASES:
            vals=[p['unattributed_ms'] for p in ps] if k=='unattributed' else [p['active_ms'][k] for p in ps if k in p['active_ms']]
            cells.append(dict(variant=v,phase=k,mean_observed_ms=sum(vals)/len(vals) if vals else None,observed_runs=len(vals),matched_runs=len(ps)))
    return dict(type='heatmap',data=cells,warning='Inclusive durations can overlap. Unknown coverage is not zero.')

def experiments(rows,baseline,chart):
    base=[x for x in chart['data'] if x['variant']==baseline and x['mean_observed_ms'] is not None and x['phase']!='unattributed']
    ranked=sorted(base,key=lambda x:x['mean_observed_ms'],reverse=True)
    dominant=ranked[0] if ranked else None
    specs={
      'model':('minimal-prompt','Reduce task-prescriptive instructions while preserving policy','freehand'),
      'tool':('shell-ablation','Compare scoped tools with sandboxed shell or typed code mode','freehand'),
      'context':('memory-ablation','Compare fixed compaction with bounded model-directed working memory','freehand'),
      'orchestrator':('decomposition','Compare fixed workflow with budgeted model-directed decomposition','mgh'),
      'checkpoint':('checkpoint-batching','Measure fewer redundant writes; preserve durable action boundaries','meta-harness'),
      'queue':('queue-analysis','Measure queue wait and bounded concurrency; preserve isolation','meta-harness'),
      'eval':('verification-overhead','Measure verification separately; do not weaken independent checks','lab'),
      'policy':('policy-latency','Profile policy evaluation without bypassing any rule','lab'),
      'other':('instrumentation','Improve attribution before making causal claims','meta-harness')
    }
    ordered=[x['phase'] for x in ranked if x['phase'] in specs]
    ordered=list(dict.fromkeys(ordered+['model','tool','context','orchestrator']))
    out=[]
    for k in ordered[:5]:
        id,title,source=specs[k]
        observation=next((x for x in ranked if x['phase']==k),None)
        out.append(dict(id=id,title=title,source=SOURCES[source],phase=k,
            evidence=observation, status='hypothesis_not_tested',
            protocol='Change one mechanism; pin model, task, verifier and environment; repeat paired trials on development tasks; evaluate held-out tasks independently.',
            guardrail='Keep authorization, isolation, hard resource limits, durable audit history and independent verification. No automatic promotion.'))
    return out,dominant

def analyze(data,allow_upload=False):
    if not isinstance(data,dict):raise ValueError('expected object')
    if data.get('dataset')=='demo':rows=demo();origin='Synthetic demonstration — not measured performance'
    elif data.get('dataset')=='upload' and allow_upload:rows=parse_runs(data.get('jsonl'));origin='User-supplied records — verifier and provenance are caller-attested'
    else:raise ValueError('uploads disabled or invalid dataset')
    variants=sorted({r.variant for r in rows})
    b=data.get('baseline') or ('structured' if 'structured' in variants else variants[0])
    c=data.get('candidate')
    if c is None and data.get('auto_candidate',True):c=next((v for v in variants if v!=b),None)
    if not isinstance(b,str) or b not in variants or (c is not None and (not isinstance(c,str) or c not in variants or c==b)):raise ValueError('invalid variants')
    q=data.get('question','')
    if not isinstance(q,str) or len(q)>2000:raise ValueError('question exceeds limit')
    action=data.get('action','auto')
    if action not in ('auto','compare','heatmap','recommend','benchmark'):raise ValueError('invalid analysis action')
    if action=='auto':
        lower=q.lower()
        action='benchmark' if any(x in lower for x in ('benchmark','experiment','test plan')) else 'recommend' if any(x in lower for x in ('optim','suggest','freehand','bash','skill','improve','memory')) else 'heatmap' if any(x in lower for x in ('heat','slow','latency','time','bottleneck')) else 'compare'
    base_rows=[r for r in rows if r.variant==b]
    comparison=None
    if c:
        a=Analyst(rows,b,c)
        result=a.analyze(AnalysisRequest('heatmap',b,c))
        comparison=result['comparison'];chart=result['chart'];ids=result['evidence_run_ids']
        keys={r.key for r in base_rows}&{r.key for r in rows if r.variant==c}
        base_rows=[r for r in base_rows if r.key in keys]
    else:
        chart=heatmap(base_rows,[b]);ids=sorted(r.run_id for r in base_rows)
    hypotheses,dominant=experiments(base_rows,b,chart)
    summary=summarize(base_rows)
    # No speculative savings: report measured differences only for matched candidates.
    answer='Baseline diagnostic only. A matched candidate is required to measure improvement.' if not c else 'Matched comparison: '+str(comparison['matched_pairs'])+' pairs. Gate: '+comparison['gate']+'. This is a descriptive screen, not release approval.'
    if comparison and comparison['call_coverage_warnings']:
        kinds = ' and '.join(comparison['call_coverage_warnings'])
        answer += f' Cannot compare total {kinds} calls: coverage is incomplete or unknown.'
    if not comparison and summary['runs']:
        kinds = ' and '.join(k for k in summary['call_coverage'] if summary[f'mean_{k}_calls'] is None)
        if kinds:
            answer += f' Total {kinds} call counts are unavailable.'
    if dominant:answer+=' Largest observed baseline phase: '+dominant['phase']+'. Inclusive timings and coverage do not establish causality.'
    if action in ('recommend','benchmark'):answer+=' Candidate experiments below are research-informed hypotheses, not executed optimizations.'
    return dict(origin=origin,action=action,answer=answer,variants=variants,baseline=b,candidate=c,summary=summary,comparison=comparison,chart=chart,hypotheses=hypotheses,evidence_run_ids=ids,
      limitations=['No live agent execution','No automatic code edits','No statistical non-inferiority claim','No unverified cost estimate'])

def response(start,status,body,typ):
    start(status,[('Content-Type',typ),('Content-Length',str(len(body))),('Cache-Control','no-store'),('X-Content-Type-Options','nosniff'),('Referrer-Policy','no-referrer'),('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'")])
    return [body]

def application(environ,start_response):
    path=environ.get('PATH_INFO','');method=environ.get('REQUEST_METHOD')
    def send(status,obj):return response(start_response,status,json.dumps(obj,allow_nan=False).encode(),'application/json; charset=utf-8')
    allow_upload=os.getenv('HARNESS_ALLOW_UPLOADS','0')=='1'
    if method=='GET' and path=='/health':return send('200 OK',{'status':'ok'})
    if method=='GET' and path=='/api/config':return send('200 OK',{'uploads_enabled':allow_upload})
    if method=='GET' and path in ('/','/app.js','/style.css'):
        name={'/':'index.html','/app.js':'app.js','/style.css':'style.css'}[path]
        typ={'/':'text/html','/app.js':'text/javascript','/style.css':'text/css'}[path]
        return response(start_response,'200 OK',(ASSETS/name).read_bytes(),typ+'; charset=utf-8')
    if method=='POST' and path=='/api/analyze':
        if environ.get('CONTENT_TYPE','').split(';')[0]!='application/json':return send('415 Unsupported Media Type',{'error':'JSON required'})
        try:
            size=int(environ.get('CONTENT_LENGTH','0'))
            if not 0<size<=2*MAX_BYTES:return send('413 Payload Too Large',{'error':'request size limit'})
            raw=environ['wsgi.input'].read(size)
            if len(raw)!=size:raise ValueError('incomplete request')
            return send('200 OK',analyze(decode(raw),allow_upload))
        except (ValueError,TypeError,KeyError,OverflowError,UnicodeError,RecursionError):
            return send('400 Bad Request',{'error':'Invalid input, unsupported dataset or disabled upload. Use normalized JSONL and valid variants.'})
    return send('404 Not Found',{'error':'not found'})

def main():
    from wsgiref.simple_server import make_server
    # Development only: loopback binding. Railway uses gunicorn, not this server.
    with make_server('127.0.0.1',int(os.getenv('PORT','8000')),application) as server:
        print('Harness Lab local portal: http://127.0.0.1:'+str(server.server_port));server.serve_forever()
if __name__=='__main__':main()
