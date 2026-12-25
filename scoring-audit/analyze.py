"""Read-only scoring ablations on saved math generations."""
import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:
    os.environ[k]='2'
os.environ['TOKENIZERS_PARALLELISM']='false'
import argparse, json, re, hashlib, time, resource, csv
from pathlib import Path
from fractions import Fraction
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--pilot',action='store_true');args=p.parse_args()
t0=time.monotonic();root=Path(__file__).resolve().parents[1]
out=Path(__file__).parent/('pilot' if args.pilot else 'results');out.mkdir(exist_ok=True)
seeds=[11,22,33];tags=['base']+[f'{m}_s{s}' for m in ['full','lora'] for s in seeds]
ids=[x['id'] for x in json.loads((root/'results/samples.json').read_text())['confirm']['gsm']]
if args.pilot:ids=ids[:10]
num=r'[-+]?\d+(?:\.\d+)?(?:/\d+)?'
def extract(s):
    s=s.replace(',','')
    for branch,pattern in [('boxed',r'\\boxed\{([^{}]+)\}'),('marker',r'(?:final answer|answer)(?:\s+is)?\s*[:=]?\s*\$?('+num+')')]:
        matches=re.findall(pattern,s,re.I)
        if matches:
            ns=re.findall(num,matches[-1])
            if ns:return ns[-1],branch
    ns=re.findall(num,s)
    return (ns[-1],'fallback') if ns else (None,'missing')
def numeric(s):
    try:return Fraction(str(s).replace('$','').replace(',','').strip())
    except (ValueError,ZeroDivisionError):return None
rows={};hashes={};audit=[]
for tag in tags:
    path=root/'results'/f'confirm_{tag}_gsm.jsonl';hashes[path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
    raw=[json.loads(x) for x in path.read_text().splitlines()];byid={r['id']:r for r in raw}
    assert len(raw)==len(byid)==500
    rows[tag]=[byid[i] for i in ids]
    for r in rows[tag]:
        pred,branch=extract(r['text']);correct=pred is not None and numeric(pred)==numeric(r['answer'])
        assert pred==r['prediction'] and correct==r['correct']
        audit.append(dict(arm=tag,id=r['id'],branch=branch,capped=r['capped'],original=correct,
            uncapped=correct and not r['capped'],explicit=correct and branch in ['boxed','marker'],
            explicit_uncapped=correct and branch in ['boxed','marker'] and not r['capped'],
            prediction=pred,answer=r['answer'],output_tokens=r['output_tokens']))
(out/'row_scores.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in audit))
changed=[dict(a,text=rows[a['arm']][ids.index(a['id'])]['text']) for a in audit if a['original'] and (a['capped'] or a['branch']=='fallback')]
(out/'affected_outputs.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in changed))
policies=['original','uncapped','explicit','explicit_uncapped'];data={}
for policy in policies:
    data[policy]={m:np.array([[next(a[policy] for a in audit if a['arm']==f'{m}_s{s}' and a['id']==i) for i in ids] for s in seeds],float) for m in ['full','lora']}
B=100 if args.pilot else 10000;rng=np.random.default_rng(73219)
diffs={k:v['lora']-v['full'] for k,v in data.items()};draws={k:[] for k in policies};draws['cap_contribution']=[]
for _ in range(B):
    ss=rng.integers(0,3,3);ii=rng.integers(0,len(ids),len(ids))
    for k,d in diffs.items():draws[k].append(float(100*d[ss][:,ii].mean()))
    draws['cap_contribution'].append(draws['original'][-1]-draws['uncapped'][-1])
def stats(est,values):return dict(estimate_pp=float(est),ci95_pp=np.percentile(values,[2.5,97.5]).tolist())
summary={'unique_items':len(ids),'seed_pairs':3,'draws':B,'rng':73219,'policies':{},'source_sha256':hashes}
for k in policies:
    summary['policies'][k]=dict(stats(100*diffs[k].mean(),draws[k]),**{m+'_accuracy_pct':float(100*v.mean()) for m,v in data[k].items()})
summary['cap_contribution']=stats(100*(diffs['original']-diffs['uncapped']).mean(),draws['cap_contribution'])
summary['cap_contribution']['share_of_observed_gap']=float((diffs['original']-diffs['uncapped']).mean()/diffs['original'].mean()) if diffs['original'].mean() else None
summary['parser_counts']={tag:{b:sum(a['branch']==b for a in audit if a['arm']==tag) for b in ['boxed','marker','fallback','missing']} for tag in tags}
summary['capped_correct']={tag:sum(a['capped'] and a['original'] for a in audit if a['arm']==tag) for tag in tags}
base=np.array([r['correct'] for r in rows['base']],bool);cap=np.array([r['capped'] for r in rows['base']],bool)
summary['transitions']={}
for m in ['full','lora']:
    a=data['original'][m].astype(bool)
    summary['transitions'][m]={'lost_by_seed':((~a)&base).sum(1).tolist(),'repaired_by_seed':(a&(~base)).sum(1).tolist()}
summary['baseline_strata']={}
for name,mask in [('base_correct_uncapped',base&~cap),('base_correct_capped',base&cap),('base_wrong_uncapped',~base&~cap),('base_wrong_capped',~base&cap),('base_uncapped',~cap)]:
    inds=np.flatnonzero(mask);bs=[]
    if not len(inds):continue
    for _ in range(B):
        ss=rng.integers(0,3,3);ii=rng.choice(inds,len(inds),replace=True)
        bs.append(float(100*diffs['original'][ss][:,ii].mean()))
    draws[name]=bs
    summary['baseline_strata'][name]=dict(n=len(inds),**stats(100*diffs['original'][:,inds].mean(),bs),**{m+'_accuracy_pct':float(100*data['original'][m][:,inds].mean()) for m in ['full','lora']})
summary['elapsed_seconds']=time.monotonic()-t0;summary['peak_rss_mb']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024
(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');np.savez_compressed(out/'bootstrap_draws.npz',**draws)
print(json.dumps(summary,indent=2))
