"""Local chat interface; deterministic analysis, no external LLM or telemetry upload."""
import argparse,json
from harness_profiler.core import load,compare,profile,recommendations

def heatmap(runs,variants):
    kinds=['model','tool','context','queue','policy','checkpoint','orchestrator','eval','other','unattributed']
    lines=['Phase | '+' | '.join(variants),'--- | '+' | '.join('---:' for _ in variants)]
    for k in kinds:
        cells=[]
        for v in variants:
            rs=[r for r in runs if r.variant==v];p=[profile(r) for r in rs]
            val=sum(x['unattributed_ms'] if k=='unattributed' else x['active_ms'].get(k,0) for x in p)/len(p) if p else None
            cells.append('n/a' if val is None else f'{val:.0f}ms '+('░' if val<100 else '▒' if val<500 else '▓' if val<1500 else '█'))
        lines.append(k+' | '+' | '.join(cells))
    return '\n'.join(lines)+'\nInclusive phase durations may overlap. Missing instrumentation is not proof of no work. Heat levels: <100 / <500 / <1500 / >=1500 ms.'

def answer(question,runs,b,c):
    q=question.lower();r=compare(runs,b,c)
    if any(x in q for x in ['heat','chart','time','latency','bottleneck']):
        keys={x.key for x in runs if x.variant==b}&{x.key for x in runs if x.variant==c};return f'Matched pairs: {len(keys)}\n'+heatmap([x for x in runs if x.key in keys],[b,c])
    if any(x in q for x in ['optimiz','suggest','recommend','bash','skill']):return '\n'.join(recommendations(r))
    if any(x in q for x in ['compare','cost','token','quality','gate','summary','success']):return json.dumps(r,indent=2)
    return 'Supported questions: compare variants, show timing heatmap, explain optimization hypotheses, show token/cost/quality metrics. This prototype uses deterministic intent routing, not free-form LLM reasoning.'
def main():
    p=argparse.ArgumentParser();p.add_argument('file');p.add_argument('--baseline',default='structured');p.add_argument('--candidate',default='bash');p.add_argument('--ask');a=p.parse_args();runs=load(a.file)
    if a.ask:print(answer(a.ask,runs,a.baseline,a.candidate));return
    print('Harness chat (local). Ask about cost, tokens, heatmap, recommendations. Type exit.')
    while True:
        try:q=input('> ')
        except (EOFError,KeyboardInterrupt):break
        if q.strip().lower()=='exit':break
        print(answer(q,runs,a.baseline,a.candidate))
