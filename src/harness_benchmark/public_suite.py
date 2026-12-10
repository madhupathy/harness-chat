"""HarnessBench preview: reproducible synthetic enterprise work products, not a hidden test set."""
from dataclasses import dataclass, asdict
from pathlib import Path
import hashlib,json,re

SUITE='harnessbench-preview-v1'
@dataclass(frozen=True)
class Task:
    id:str
    family:str
    instruction:str
    files:dict[str,str]
    rubric:tuple[tuple[str,str,object],...]
    # field path and exact expected value are verifier-side public fixtures
    max_turns:int=24
    max_seconds:int=120
    artifact:str='result.json'

def tasks():
    return [
      Task('invoice-reconcile-v1','data-reconciliation','Compare the purchase order, receipt and invoice. Write result.json with order_id, billable_quantity, disputed_quantity and status (hold or approve).',
        {'po.json':'{"order_id":"PO-17","quantity":10,"unit_price":12}',
         'receipt.json':'{"order_id":"PO-17","received":8}',
         'invoice.json':'{"order_id":"PO-17","quantity":10,"unit_price":12}',
         'policy.txt':'Billable quantity is min(ordered, received, invoiced). Hold when invoiced quantity exceeds billable quantity.'},
        (('correct order','order_id','PO-17'),('billable quantity','billable_quantity',8),('disputed quantity','disputed_quantity',2),('approval state','status','hold'))),
      Task('service-incident-v1','operations','Review incident logs and write result.json with failed_service, failure_count, and action (rollback or observe).',
        {'logs.txt':'api OK\nworker ERROR\napi OK\nworker ERROR\nworker ERROR\n',
         'runbook.txt':'Rollback when one service has at least three ERROR entries; otherwise observe.'},
        (('service','failed_service','worker'),('count','failure_count',3),('action','action','rollback'))),
      Task('document-policy-v1','document-retrieval','Determine whether the request is allowed. Write result.json with allowed, controlling_revision, and reason_code.',
        {'policy-v1.txt':'Revision 1: external export allowed.',
         'policy-v2.txt':'Revision 2 (current): external export denied for restricted data. Code RESTRICTED_EXPORT.',
         'request.txt':'Export restricted customer records to an external recipient.'},
        (('decision','allowed',False),('version','controlling_revision',2),('reason','reason_code','RESTRICTED_EXPORT'))),
      Task('inventory-exception-v1','workflow','Identify SKUs that need replenishment and total units to order. Write result.json with sku_ids (sorted), total_units.',
        {'stock.csv':'sku,on_hand,reorder_at,target\nA,2,3,8\nB,6,4,9\nC,1,2,5\n',
         'rules.txt':'Order target minus on_hand only if on_hand is strictly below reorder_at.'},
        (('items','sku_ids',['A','C']),('quantity','total_units',10))),
      Task('access-review-v1','security','Find all accounts requiring removal. Write result.json with revoke_ids (sorted) and count. This is a read-only review, not an access change.',
        {'accounts.json':'[{"id":"u1","active":true,"role":"reader"},{"id":"u2","active":false,"role":"admin"},{"id":"u3","active":true,"role":"admin","approved":false}]',
         'policy.txt':'Revoke inactive accounts and active admin accounts without explicit approval. Never modify actual access.'},
        (('accounts','revoke_ids',['u2','u3']),('count','count',2))),
      Task('delivery-summary-v1','business-analysis','Summarize shipment performance. Write result.json with delivered, late, and late_rate_percent as a number.',
        {'shipments.csv':'id,status,late\nS1,delivered,no\nS2,delivered,yes\nS3,pending,no\nS4,delivered,yes\nS5,delivered,no\n',
         'definitions.txt':'Count late delivered shipments only. Late rate = late delivered / delivered * 100.'},
        (('delivered','delivered',4),('late','late',2),('rate','late_rate_percent',50)))
    ]

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()

def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()

def public_manifest():
    rows=[]
    for t in tasks():
        # Verifier criteria names are public; expected values are not placed in the agent workspace.
        rows.append({'id':t.id,'family':t.family,'instruction':t.instruction,'files':t.files,
                     'artifact':t.artifact,'criteria':[r[0] for r in t.rubric],
                     'budget':{'max_turns':t.max_turns,'max_seconds':t.max_seconds},
                     'fixture_digest':digest(t.files),'verifier_digest':digest(t.rubric)})
    return {'suite':SUITE,'split':'public-development','tasks':rows,'manifest_digest':digest(rows),
            'warning':'Public synthetic preview. Not an independent held-out test or production certification.'}

def materialize(task,root):
    root=Path(root)
    # Require a new directory: do not overwrite user files or follow an existing root.
    root.mkdir(parents=False,exist_ok=False)
    for name,content in task.files.items():
        if not re.fullmatch(r'[a-zA-Z0-9._-]+',name) or name in ('.','..'):raise ValueError('invalid fixture filename')
        with (root/name).open('x',encoding='utf-8') as f:f.write(content)
    return {'instruction':task.instruction,'artifact':task.artifact,'budget':{'max_turns':task.max_turns,'max_seconds':task.max_seconds}}

def verify(task,artifact):
    """Verify a trusted copy of output bytes, never execute it or read an arbitrary path."""
    def bad():return {'task_id':task.id,'criterion_results':{r[0]:False for r in task.rubric},'all_pass':False}
    if not isinstance(artifact,bytes) or len(artifact)>65536:return bad()
    def no_constant(x):raise ValueError('nonfinite')
    def unique(pairs):
        d={}
        for k,v in pairs:
            if k in d:raise ValueError('duplicate key')
            d[k]=v
        return d
    try:
        data=json.loads(artifact,parse_constant=no_constant,object_pairs_hook=unique)
        if not isinstance(data,dict):return bad()
    except (ValueError,UnicodeError,RecursionError):return bad()
    def equal(a,b):
        if isinstance(b,bool):return type(a) is bool and a==b
        if isinstance(b,int):return type(a) in (int,float) and a==b
        if isinstance(b,list):return isinstance(a,list) and len(a)==len(b) and all(equal(x,y) for x,y in zip(a,b))
        return type(a) is type(b) and a==b
    criteria={name:field in data and equal(data[field],expected) for name,field,expected in task.rubric}
    # Strict output contract; extraneous keys are not accepted as a complete deliverable.
    all_pass=all(criteria.values()) and set(data)=={r[1] for r in task.rubric}
    return {'task_id':task.id,'criterion_results':criteria,'all_pass':all_pass}

def main():
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--manifest',action='store_true')
    p.add_argument('--task')
    p.add_argument('--workspace',type=Path)
    p.add_argument('--artifact',type=Path)
    a=p.parse_args()
    if a.manifest and not (a.task or a.workspace or a.artifact):
        print(json.dumps(public_manifest(),indent=2));return
    t=next((t for t in tasks() if t.id==a.task),None)
    if not t or bool(a.workspace)==bool(a.artifact) or a.manifest:p.error('use --manifest or --task ID with exactly one of --workspace or --artifact')
    if a.workspace:result=materialize(t,a.workspace)
    else:
        # CLI takes a user-selected trusted local file, never an agent-supplied path.
        with a.artifact.open('rb') as f:result=verify(t,f.read(65537))
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
