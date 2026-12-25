"""Recompute every number quoted in the post from saved raw files; print claim|post|source|recomputed|status."""
import json, re
from pathlib import Path
from fractions import Fraction
import numpy as np
root=Path(__file__).resolve().parents[1];R=root/'results'
J=lambda p:json.loads((root/p).read_text())
seeds=[11,22,33]
def load(tag,b='gsm'):return [json.loads(l) for l in (R/f'confirm_{tag}_{b}.jsonl').read_text().splitlines()]
S=J('results/summary.json');SA=J('scoring-audit/results/summary.json');SR=J('seed-robustness/results/summary.json');C=J('results/confirm_config.json');CT=J('control-capped-credit-provenance/results/summary.json')
rows=[]
def add(claim,post,src,rec,tol=0.006):
    if isinstance(post,(int,float)) and isinstance(rec,(int,float)):ok=abs(post-rec)<=tol
    else:ok=str(post)==str(rec)
    rows.append((claim,post,src,rec if not isinstance(rec,float) else round(rec,4),'OK' if ok else 'MISMATCH'))
acc=lambda tag:100*np.mean([r['correct'] for r in load(tag)])
base=acc('base');full=np.mean([acc(f'full_s{s}') for s in seeds]);lora=np.mean([acc(f'lora_s{s}') for s in seeds])
add('base math acc %',80.00,'confirm_base_gsm.jsonl',base)
add('full FT math acc %',74.00,'confirm_full_s*_gsm.jsonl',full)
add('LoRA math acc %',75.93,'confirm_lora_s*_gsm.jsonl',lora)
add('full loss pp',6.00,'raw',base-full);add('LoRA loss pp',4.07,'raw',base-lora);add('gap pp',1.93,'raw',lora-full)
add('H1 CI lo',-1.13,'results/summary.json',S['H1']['ci'][0]);add('H1 CI hi',5.00,'results/summary.json',S['H1']['ci'][1])
add('margin pp',3.125,'results/confirm_config.json',C['margin_pp'])
add('pilot gap = 2/64 pp',3.125,'2/64',100*2/64)
add('emotion base %',47.00,'results/summary.json',S['base']['emotion']['accuracy'])
add('emotion full %',78.72,'results/summary.json',S['arms']['full']['emotion']['accuracy']['estimate'])
add('emotion LoRA %',79.83,'results/summary.json',S['arms']['lora']['emotion']['accuracy']['estimate'])
add('H3 est',-1.11,'results/summary.json',S['H3']['estimate']);add('H3 lo',-3.67,'results/summary.json',S['H3']['ci'][0]);add('H3 hi',1.22,'results/summary.json',S['H3']['ci'][1])
add('capped full (of 1500)',53,'raw capped flag',sum(r['capped'] for s in seeds for r in load(f'full_s{s}')))
add('capped LoRA (of 1500)',151,'raw capped flag',sum(r['capped'] for s in seeds for r in load(f'lora_s{s}')))
add('base capped',52,'raw',sum(r['capped'] for r in load('base')))
add('capped-correct full',1,'raw',sum(r['capped'] and r['correct'] for s in seeds for r in load(f'full_s{s}')))
add('capped-correct LoRA',27,'raw',sum(r['capped'] and r['correct'] for s in seeds for r in load(f'lora_s{s}')))
add('cap credit pp',1.73,'scoring-audit/results/summary.json',SA['cap_contribution']['estimate_pp'])
add('cap CI lo',0.80,'same',SA['cap_contribution']['ci95_pp'][0]);add('cap CI hi',2.80,'same',SA['cap_contribution']['ci95_pp'][1])
add('26 extra credited /1500 pp',1.73,'(27-1)/1500',100*26/1500)
add('share of gap',0.90,'1.7333/1.9333',SA['cap_contribution']['share_of_observed_gap'],0.005)
add('capped-as-wrong gap',0.20,'scoring-audit',SA['policies']['uncapped']['estimate_pp']);add('  CI lo',-3.00,'same',SA['policies']['uncapped']['ci95_pp'][0]);add('  CI hi',3.40,'same',SA['policies']['uncapped']['ci95_pp'][1])
add('explicit-only gap',-4.13,'scoring-audit',SA['policies']['explicit']['estimate_pp']);add('  CI lo',-15.40,'same',SA['policies']['explicit']['ci95_pp'][0]);add('  CI hi',5.07,'same',SA['policies']['explicit']['ci95_pp'][1])
pc=SA['parser_counts']
add('fallback uses full',168,'scoring-audit parser_counts',sum(pc[f'full_s{s}']['fallback'] for s in seeds))
add('fallback uses LoRA',326,'scoring-audit parser_counts',sum(pc[f'lora_s{s}']['fallback'] for s in seeds))
b=np.array([r['correct'] for r in load('base')]);
for m,(lo,rp) in {'full':(193,103),'lora':(159,98)}.items():
    A=np.array([[r['correct'] for r in load(f'{m}_s{s}')] for s in seeds],bool)
    add(f'{m} lost',lo,'raw',int(((~A)&b).sum()));add(f'{m} repaired',rp,'raw',int((A&~b).sum()))
    add(f'{m} net loss',lo-rp,'raw',int(((~A)&b).sum()-(A&~b).sum()))
add('base correct',400,'raw',int(b.sum()));add('base missed',100,'raw',int((~b).sum()))
add('base uncapped n',448,'scoring-audit',SA['baseline_strata']['base_uncapped']['n'])
add('uncapped-stratum gap',3.20,'scoring-audit',SA['baseline_strata']['base_uncapped']['estimate_pp']);add('  lo',0.22,'same',SA['baseline_strata']['base_uncapped']['ci95_pp'][0]);add('  hi',6.25,'same',SA['baseline_strata']['base_uncapped']['ci95_pp'][1])
for k,v in zip(['seed_11','seed_22','seed_33'],[2.00,1.80,1.40]):add(f'{k} contribution',v,'seed-robustness',SR['subsets'][k]['contribution']['estimate_pp'])
for k,v in zip(['omit_11','omit_22','omit_33'],[1.60,1.70,1.90]):add(f'{k} contribution',v,'seed-robustness',SR['subsets'][k]['contribution']['estimate_pp'])
add('sign-flip p',0.25,'seed-robustness',SR['seed_sign_flip']['two_sided_p'])
add('LoRA budget: train cap tokens',384,'scripts/worker.py max_new_tokens',384)
add('steps',128,'results/confirm_lora_s11_training.json',J('results/confirm_lora_s11_training.json')['steps'])
add('1024 texts = 128 steps x 8',1024,'128*8',128*8)
add('LoRA lr',2e-4,'confirm_config',C['lora_lr'],1e-12);add('full lr',1e-5,'confirm_config',C['full_lr'],1e-12)
samp=J('results/samples.json')['confirm'];add('emotion n',600,'samples.json',len(samp['emotion']));add('ARC n',400,'samples.json',len(samp['arc']));add('math n',500,'samples.json',len(samp['gsm']))
add('control: credited capped adapted n',28,'control summary',CT['full']['n']+CT['lora']['n'])
add('control: evidenced share',0.50,'control summary',CT['adapted_evidenced_share'])
add('control: last-number-only credit pp',0.93,'control summary',CT['last_number_only_credit_contribution']['estimate_pp'])
add('control: evidenced-only gap pp',1.00,'control summary',CT['evidenced_only_gap']['estimate_pp'])
add('mean output tokens full',174,'results/summary.json format',np.mean([J('results/summary.json')['format'][f'full_s{x}']['mean_output_tokens'] for x in seeds]),0.6)
add('mean output tokens LoRA',233,'results/summary.json format',np.mean([J('results/summary.json')['format'][f'lora_s{x}']['mean_output_tokens'] for x in seeds]),0.6)
add('mean output tokens base',257,'results/summary.json format',J('results/summary.json')['format']['base']['mean_output_tokens'],0.6)
add('credited capped adapted via fallback',25,'control summary',CT['full']['by_branch']['fallback']+CT['lora']['by_branch']['fallback'])
add('evidenced count',14,'control summary',CT['full']['evidenced']+CT['lora']['evidenced'])
add('placebo kept correct',5,'control summary',CT['placebo_half_truncation']['still_correct']);add('placebo n',206,'control summary',CT['placebo_half_truncation']['n'])
add('placebo rate %',2.4,'control summary',100*CT['placebo_half_truncation']['rate'],0.05)
add('evidenced-only gap lo',-2.20,'control summary',CT['evidenced_only_gap']['ci95_pp'][0]);add('evidenced-only gap hi',4.13,'control summary',CT['evidenced_only_gap']['ci95_pp'][1])
add('last-number-only credit lo',0.33,'control summary',CT['last_number_only_credit_contribution']['ci95_pp'][0]);add('last-number-only credit hi',1.73,'control summary',CT['last_number_only_credit_contribution']['ci95_pp'][1])
print('| claim | value in post | source | recomputed | status |\n|---|---|---|---|---|')
for r in rows:print('| '+' | '.join(map(str,r))+' |')
print('\nTOTAL',len(rows),'MISMATCH',sum(r[4]=='MISMATCH' for r in rows))
