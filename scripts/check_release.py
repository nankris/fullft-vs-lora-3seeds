"""Check the complete experimental artifact before publication; never fill missing scores."""
import json,pathlib,hashlib,subprocess,re
R=pathlib.Path(__file__).resolve().parents[1];O=R/'results'
S=json.loads((O/'samples.json').read_text())['confirm'];C=json.loads((O/'confirm_config.json').read_text())
tags=['base']+[f'{m}_s{s}' for m in ['full','lora'] for s in [11,22,33]]
for tag in tags:
 assert (O/f'confirm_{tag}_DONE.json').exists(),tag
 for task in ['gsm','arc','emotion']:
  p=O/f'confirm_{tag}_{task}.jsonl';rr=[json.loads(x) for x in p.read_text().splitlines()]
  assert len(rr)==len(S[task]),p
  assert [x['id'] for x in rr]==[x['id'] for x in S[task]],p
  for x in rr:
   assert x['input_tokens']>0 and x['output_tokens']>=0
   if task!='gsm':assert x['correct']==(x['prediction']==x['answer']) and x['scored_output_tokens']==1
 if tag!='base':
  d=json.loads((O/f'confirm_{tag}_training.json').read_text());method,seed=tag.split('_s')
  assert d['steps']==128 and d['seed']==int(seed) and d['method']==method and d['lr']==C[method+'_lr']
for p in ['README.md','writeup.md','blog.md']:
 assert (R/p).exists() and (R/p).stat().st_size>1000,p
blog=(R/'blog.md').read_text();assert 1200<=len(blog.split())<=1700
assert '\u2014' not in blog and 'Code: <repo link placeholder>' in blog
for p in ['accuracy.png','forgetting_gap.png','seed_and_format.png','table.png','diagram.png','diagram.excalidraw','colab_run.txt']:
 assert (R/'figures'/p).exists(),p
A=json.loads((O/'compute_accounting.json').read_text());assert A['allocated_CU_estimate']<6
for p in ['pilot_environment.json','confirm_environment.json','recovery_environment.json']:
 assert (O/p).exists(),p
manifest={str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for pattern in ['*.json','*.jsonl','*.csv'] for p in sorted(O.glob(pattern)) if p.name!='release_manifest.json'}
manifest['registration_commit']=subprocess.check_output(['git','log','-1','--format=%H','--grep=Seal pilot-selected'],cwd=R,text=True).strip()
(O/'release_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('PASS: 7 complete models, 10,500 predictions, 6 matched training recipes, publication artifacts and CU limit')
