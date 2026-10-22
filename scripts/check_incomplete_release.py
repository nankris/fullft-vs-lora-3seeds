"""Validate the incomplete release without pretending missing runs are observations."""
import pathlib,json,subprocess,hashlib
from PIL import Image
R=pathlib.Path(__file__).resolve().parents[1];O=R/'results';C=json.loads((O/'completion_status.json').read_text());S=json.loads((O/'samples.json').read_text())['confirm'];summary=json.loads((O/'descriptive_summary.json').read_text())
assert C['verdict']==summary['verdict']=='INCONCLUSIVE'
assert len(C['complete_paired_seeds'])<3
trunc=json.loads((O/'truncation_sensitivity.json').read_text());assert trunc['seeds']==C['complete_paired_seeds']
assert 'Post-hoc' in trunc['scope']
assert summary['seeds_included']==C['complete_paired_seeds']
n=0
for tag in ['base']+[f'{m}_s{s}' for m in ['full','lora'] for s in C['complete_paired_seeds']]:
 assert (O/f'confirm_{tag}_DONE.json').exists()
 for task in ['gsm','arc','emotion']:
  rows=[json.loads(line) for line in (O/f'confirm_{tag}_{task}.jsonl').read_text().splitlines()]
  assert [x['id'] for x in rows]==[x['id'] for x in S[task]]
  assert len({x['id'] for x in rows})==len(rows)
  for x in rows:
   assert x['input_tokens']>0 and x['output_tokens']>=0
   if task!='gsm':assert x['correct']==(x['prediction']==x['answer']) and x['scored_output_tokens']==1
  n+=len(rows)
assert not (O/'summary.json').exists(),'Incomplete analysis must not masquerade as complete confirmation'
for key in ['H1','H2','H3','original_20pp_H1']:assert summary[key]['verdict']=='INCONCLUSIVE'
for name in ['README.md','writeup.md','blog.md']:assert (R/name).stat().st_size>1000
blog=(R/'blog.md').read_text();assert 1200<=len(blog.split())<=1700,len(blog.split());assert '\u2014' not in blog
assert 'Code: <repo link placeholder>' in blog
assert 'capped response as wrong' in blog and '19 capped LoRA' in blog
assert 'exploratory' in blog.lower() and 'INCONCLUSIVE' in blog and 'two completed' in blog.lower()
for name in ['accuracy.png','forgetting_gap.png','seed_and_format.png','pilot_learning_rates.png','table.png','diagram.png']:
 with Image.open(R/'figures'/name) as im:
  assert im.width>=800 and im.height>=300
  if name!='diagram.png':assert im.info.get('dpi',(0,0))[0]>=149
hardware=(R/'figures/colab_run.txt').read_text();assert 'NVIDIA L4' in hardware and 'TRAIN' in hardware and 'EVAL' in hardware
acct=json.loads((O/'compute_accounting.json').read_text());assert acct['allocated_CU_estimate']<6
assert '[fullft-lora]' not in subprocess.check_output(['colab','sessions'],text=True)
t=json.loads((O/'timing.json').read_text());assert abs(sum(t['stage_minutes'].values())-t['actual_minutes'])<.01
assert min(t['stage_minutes'].values())>=0
print(f'PASS: {n} included predictions, {len(C["complete_paired_seeds"])} complete pairs, incomplete registered verdict, publication files, budget and stopped session')
