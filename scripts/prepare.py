"""Public HF data, fixed seeded samples. No GPU work."""
import json, random, pathlib
from datasets import load_dataset
R=pathlib.Path(__file__).resolve().parents[1]/'results'
if (R/'samples.json').exists(): raise SystemExit('Existing samples retained')
r=random.Random(10203)
e=load_dataset('dair-ai/emotion','split')
g=load_dataset('openai/gsm8k','main',split='test')
a=load_dataset('allenai/ai2_arc','ARC-Easy',split='test')
def pick(ds,n,exclude=()):
 ids=[i for i in range(len(ds)) if i not in exclude]; r.shuffle(ids)
 return [dict(ds[i],id=i) for i in ids[:n]]
old=json.load(open(R/'prior_gsm_ids.json'))
math=pick(g,564,old)
train=pick(e['train'],2048)
val=pick(e['validation'],192)
emtest=pick(e['test'],600)
arc=pick(a,500)
d={'pilot':{'train':train[:1024],'emotion':val,'gsm':math[:64],'arc':arc[:100]},'confirm':{'train':train[1024:],'emotion':emtest,'gsm':math[64:],'arc':arc[100:]}}
# Remove exact-text overlap across pilot and confirmation, even across HF splits.
blocked={x['text'] for x in d['pilot']['train']+d['pilot']['emotion']+d['confirm']['emotion']}
used={x['id'] for x in d['pilot']['train']+d['confirm']['train']}
for j,x in enumerate(d['confirm']['train']):
 if x['text'] in blocked:
  for i,row in enumerate(e['train']):
   if i not in used and row['text'] not in blocked:
    d['confirm']['train'][j]=dict(row,id=i);used.add(i);break
 blocked.add(d['confirm']['train'][j]['text'])
for phase in d.values():
 for x in phase['gsm']: x['answer']=x['answer'].split('####')[-1].strip()
json.dump(d,open(R/'samples.json','w'),indent=2)
json.dump({'emotion':{k:v._fingerprint for k,v in e.items()},'gsm':g._fingerprint,'arc':a._fingerprint},open(R/'data_fingerprints.json','w'),indent=2)
print({p:{k:len(v) for k,v in x.items()} for p,x in d.items()})
