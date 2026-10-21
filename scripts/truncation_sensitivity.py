"""Post-hoc sensitivity: every capped response is incorrect. Never replaces primary scores."""
import pathlib,json,numpy as np
R=pathlib.Path(__file__).resolve().parents[1];O=R/'results'
source='summary.json' if (O/'summary.json').exists() else 'descriptive_summary.json'
summary=json.loads((O/source).read_text());seeds=summary['seeds_included'];rng=np.random.default_rng(10204)
def rows(tag):return [json.loads(x) for x in (O/f'confirm_{tag}_gsm.jsonl').read_text().splitlines()]
base=np.array([x['correct'] and not x['capped'] for x in rows('base')],float)
D={m:np.array([[x['correct'] and not x['capped'] for x in rows(f'{m}_s{s}')] for s in seeds],float) for m in ['full','lora']}
boots=[]
for _ in range(10000):
 ss=rng.integers(0,len(seeds),len(seeds));ii=rng.integers(0,len(base),len(base));boots.append(100*(D['lora']-D['full'])[ss][:,ii].mean())
out={'scope':'Post-hoc exploratory sensitivity; primary numeric-parser metric and registered hypotheses unchanged','rule':'Every capped response incorrect, including numeric matches','seeds':seeds,'base_accuracy':100*base.mean(),'arms':{m:{'accuracy':float(100*v.mean()),'change':float(100*(v-base).mean())} for m,v in D.items()},'extra_full_loss':{'estimate':float(100*(D['lora']-D['full']).mean()),'ci':list(np.percentile(boots,[2.5,97.5]))},'capped_matches':{tag:sum(x['correct'] and x['capped'] for x in rows(tag)) for tag in ['base']+[f'{m}_s{s}' for m in D for s in seeds]},'bootstrap':{'draws':10000,'RNG':10204,'method':'paired seeds then item indices shared across selected seeds'}}
(O/'truncation_sensitivity.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
