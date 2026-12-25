"""Provenance of credited capped answers on saved math generations (no generation)."""
import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:
    os.environ[k]='2'
os.environ['TOKENIZERS_PARALLELISM']='false'
import json, re, time, resource
from fractions import Fraction
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1];out=Path(__file__).parent/'results';out.mkdir(exist_ok=True)
t0=time.monotonic()
seeds=[11,22,33];tags=['base']+[f'{m}_s{s}' for m in ['full','lora'] for s in seeds]
ids=[x['id'] for x in json.loads((root/'results/samples.json').read_text())['confirm']['gsm']]
num=r'[-+]?\d+(?:\.\d+)?(?:/\d+)?'
def extract(s):
    s=s.replace(',','')
    for branch,pattern in [('boxed',r'\\boxed\{([^{}]+)\}'),('marker',r'(?:final answer|answer)(?:\s+is)?\s*[:=]?\s*\$?('+num+')')]:
        m=re.findall(pattern,s,re.I)
        if m:
            ns=re.findall(num,m[-1])
            if ns:return ns[-1],branch
    ns=re.findall(num,s)
    return (ns[-1],'fallback') if ns else (None,'missing')
def val(s):
    try:return Fraction(str(s).replace('$','').replace(',','').strip())
    except (ValueError,ZeroDivisionError):return None
def count_gold(text,gold):
    g=val(gold);return sum(val(t)==g for t in re.findall(num,text.replace(',','')))
rows={}
for tag in tags:
    raw={json.loads(l)['id']:json.loads(l) for l in (root/'results'/f'confirm_{tag}_gsm.jsonl').read_text().splitlines()}
    rows[tag]=[raw[i] for i in ids]
detail=[];ev={}
for tag in tags:
    ev[tag]=[]
    for r in rows[tag]:
        pred,br=extract(r['text']);ok=pred is not None and val(pred)==val(r['answer'])
        assert ok==r['correct']
        evid=ok and (br in('boxed','marker') or count_gold(r['text'],r['answer'])>=2)
        ev[tag].append(evid)
        if ok and r['capped']:
            detail.append(dict(arm=tag,id=r['id'],branch=br,gold=r['answer'],gold_count=count_gold(r['text'],r['answer']),evidenced=bool(evid),tail=r['text'][-160:]))
(out/'credited_capped.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in detail))
def summ(arms):
    d=[x for x in detail if x['arm'] in arms]
    return dict(n=len(d),by_branch={b:sum(x['branch']==b for x in d) for b in['boxed','marker','fallback']},evidenced=sum(x['evidenced'] for x in d),last_number_only=sum(not x['evidenced'] for x in d))
res=dict(base=summ(['base']),full=summ([f'full_s{s}' for s in seeds]),lora=summ([f'lora_s{s}' for s in seeds]))
adapted=[x for x in detail if x['arm']!='base'];E=sum(x['evidenced'] for x in adapted)/len(adapted)
res['adapted_evidenced_share']=E;res['rule_threshold']=0.75;res['rule_outcome']='E>=75%' if E>=0.75 else 'E<75%'
# placebo
pl=[];
for tag in tags[1:]:
    for r in rows[tag]:
        pred,br=extract(r['text'])
        if r['correct'] and not r['capped'] and br=='fallback':
            t=r['text'][:len(r['text'])//2];p2,_=extract(t);pl.append(p2 is not None and val(p2)==val(r['answer']))
res['placebo_half_truncation']=dict(n=len(pl),still_correct=int(sum(pl)),rate=float(np.mean(pl)))
# policies
def arr(policy,m):
    out_=[]
    for s in seeds:
        tag=f'{m}_s{s}';v=[]
        for r,e in zip(rows[tag],ev[tag]):
            if policy=='original':v.append(r['correct'])
            elif policy=='uncapped':v.append(r['correct'] and not r['capped'])
            else:v.append(r['correct'] and (not r['capped'] or e))
        out_.append(v)
    return np.array(out_,float)
D={p:arr(p,'lora')-arr(p,'full') for p in['original','uncapped','evidenced_only']}
rng=np.random.default_rng(73219);B=10000;dr={k:[] for k in['evidenced_only','last_number_only_credit']}
for _ in range(B):
    ss=rng.integers(0,3,3);ii=rng.integers(0,len(ids),len(ids))
    f=lambda k:100*D[k][ss][:,ii].mean()
    dr['evidenced_only'].append(f('evidenced_only'));dr['last_number_only_credit'].append(f('original')-f('evidenced_only'))
ci=lambda v:np.percentile(v,[2.5,97.5]).tolist()
res['evidenced_only_gap']=dict(estimate_pp=float(100*D['evidenced_only'].mean()),ci95_pp=ci(dr['evidenced_only']),full_pct=float(100*arr('evidenced_only','full').mean()),lora_pct=float(100*arr('evidenced_only','lora').mean()))
res['last_number_only_credit_contribution']=dict(estimate_pp=float(100*(D['original']-D['evidenced_only']).mean()),ci95_pp=ci(dr['last_number_only_credit']))
res['original_gap_pp']=float(100*D['original'].mean());res['capped_as_wrong_gap_pp']=float(100*D['uncapped'].mean())
res['draws']=B;res['rng']=73219;res['elapsed_seconds']=time.monotonic()-t0;res['peak_rss_mb']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024
(out/'summary.json').write_text(json.dumps(res,indent=2)+'\n');np.savez_compressed(out/'bootstrap_draws.npz',**{k:np.array(v) for k,v in dr.items()})
print(json.dumps(res,indent=2))
