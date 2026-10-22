"""Generate the three-seed write-up from the unchanged registered analysis output."""
import pathlib,json,re,datetime,time,numpy as np
R=pathlib.Path(__file__).resolve().parents[1];O=R/'results';s=json.loads((O/'summary.json').read_text());z=json.loads((O/'truncation_sensitivity.json').read_text())
assert s['seeds_included']==[11,22,33] and s['analysis_scope']=='Registered complete confirmation'
def stat(x):return f"{x['estimate']:+.2f} [{x['ci'][0]:+.2f}, {x['ci'][1]:+.2f}]"
def a(m,t):return s['arms'][m][t]['accuracy']['estimate']
def change(m,t):return s['arms'][m][t]['change']
h1,h2,h3=s['H1'],s['H2'],s['H3'];sens=z['extra_full_loss'];margin=s['margin_pp'];cu=json.loads((O/'compute102d.json').read_text())
t=json.loads((O/'timing.json').read_text());now=time.time();start=datetime.datetime.fromisoformat(t['start_ist']).timestamp();logs=(O/'recovery_archive/colab102d_run102d.log').read_text()+'\n'+(O/'colab102d_run102d.log').read_text();train=sum(json.loads((O/f'confirm_{m}_s33_training.json').read_text())['seconds'] for m in ['full','lora'])/60
# Evaluation durations are cumulative per task; take each final SCORE's preceding EVAL duration.
evalmins=0
for m in ['full','lora']:
 for task in ['gsm','arc','emotion']:
  matches=re.findall(r'EVAL '+m+r'_s33 '+task+r' \d+/\d+ seconds=([\d.]+)',logs)
  if matches:evalmins+=float(matches[-1])/60
# Include the archived interrupted LoRA attempt in stage accounting.
train+=json.loads((O/'recovery_archive/confirm_lora_s33_training.json').read_text())['seconds']/60
oldlog=(O/'recovery_archive/colab102d_run102d.log').read_text()
oldmatches=re.findall(r'EVAL lora_s33 gsm \d+/\d+ seconds=([\d.]+)',oldlog)
if oldmatches:evalmins+=float(oldmatches[-1])/60
actual=(now-start)/60
writeup=(now-cu['stopped_epoch'])/60
setup=max(0,actual-train-evalmins-writeup)
t.update(end_ist=datetime.datetime.fromtimestamp(now,datetime.timezone(datetime.timedelta(hours=5,minutes=30))).isoformat(),actual_minutes=actual,per_stage_minutes={'setup':setup,'GPU run':train,'eval':evalmins,'writeup':writeup},GPU='NVIDIA L4',CU_used_estimate=cu['CU_used_estimate'],stage_method='Training JSON seconds and task cumulative EVAL logs for new seed only; residual setup includes downloads, provisioning, orchestration and unallocated restart downtime; final writeup after session stop; drafting during the GPU run overlaps those stages')
(O/'timing.json').write_text(json.dumps(t,indent=2))
timing=f"Timing: estimated 150 minutes vs actual {actual:.1f} minutes; NVIDIA L4; {cu['CU_used_estimate']:.3f} CU (conservative allocation-time estimate)."
tokens={k:sum(s['tokens'][tag][task][k] for tag in s['tokens'] for task in s['tokens'][tag]) for k in ['input_tokens','output_tokens','scored_output_tokens']}
rows=[]
for m in ['base','full','lora']:
 cols=[m]
 for task in ['gsm','arc','emotion']:
  cols.append(f"{s['base'][task]['accuracy']:.2f}%" if m=='base' else f"{a(m,task):.2f}%; {stat(change(m,task))} pp")
 rows.append('| '+' | '.join(cols)+' |')
auditrows=[]
for m in ['base','full','lora']:
 tags=['base'] if m=='base' else [f'{m}_s{s}' for s in [11,22,33]]
 n=sum(s['format'][tag]['n'] for tag in tags)
 cap=sum(s['format'][tag]['capped'] for tag in tags)
 mean_tokens=sum(s['format'][tag]['mean_output_tokens']*s['format'][tag]['n'] for tag in tags)/n
 auditrows.append(f'| {m} | {cap}/{n} ({100*cap/n:.2f}%) | '+ ' | '.join(str(sum(s['format'][tag][k] for tag in tags)) for k in ['no_number','empty','letter_only'])+f' | {mean_tokens:.1f} |')
audit_table='\n'.join(auditrows)
text=f'''# The three-seed answer: full fine-tuning versus LoRA

**Verdict: {s['verdict']} under the joint decision rule registered for the two-seed run.** All three paired seeds are complete. This completes the registered two-seed run (same items, same rule); it is not an independent replication.

**Headline: {h1['estimate']:+.2f} percentage points of extra math loss from full FT versus LoRA** (95% paired bootstrap CI {h1['ci'][0]:+.2f} to {h1['ci'][1]:+.2f}). Positive favors LoRA.

| Method | GSM8K accuracy; change [95% CI] | ARC-Easy accuracy; change [95% CI] | Emotion accuracy; gain [95% CI] |
|---|---|---|---|
'''+ '\n'.join(rows)+f'''

![Main results table](figures/table.png)

Adapted scores average three seeds over the SAME 500 math, 400 ARC and 600 emotion test items. There are 500 unique math questions, not 1,500 independent questions. Changes are percentage points from the shared baseline.

## Registered decisions

| Test | Estimate [95% CI], pp | Required region | Verdict |
|---|---|---|---|
| H1: extra full-FT math loss | {stat(h1)} | above 3.125 | {h1['verdict']} |
| H2: common valid-format math gap | {stat(h2)} | above 3.125 | {h2['verdict']} |
| H3: full minus LoRA emotion gain | {stat(h3)} | within [-3,+3] | {h3['verdict']} |
| Original 20-pp math prediction | {stat(s['original_20pp_H1'])} | above 20 | {s['original_20pp_H1']['verdict']} |

The overall rule requires all H1/H2/H3 to be PROVEN; any DISPROVEN makes it DISPROVEN; otherwise INCONCLUSIVE. These labels apply to this fixed operational hypothesis, not to all claims about LoRA. H2 common valid-format counts by seed: {s['valid_math_per_seed']}. This subset is selected by post-training behavior and can select easier questions.

## Two-sentence plain-English takeaway

Full fine-tuning and LoRA both improved emotion classification and both lost math accuracy in this recipe. The completed three-seed test does not support the original dramatic forgetting story, and the size of the measured math gap depends on how capped answers are scored.

## Math response audit

| Method | Capped responses | No number | Empty | Letter only | Mean output tokens |
|---|---:|---:|---:|---:|---:|
{audit_table}

Every recorded format failure was a cap hit. Unlike in the first experiment of this series, no adapted math response collapsed to a classification letter. This checks observable response behavior; it does not prove a particular internal knowledge mechanism.

## Capped-response sensitivity, kept separate

Marking every capped math answer incorrect gives full FT {z['arms']['full']['accuracy']:.2f}% and LoRA {z['arms']['lora']['accuracy']:.2f}%, with extra full-FT loss {stat(sens)} pp. Baseline becomes {z['base_accuracy']:.2f}%. The primary registered parser remains unchanged; this exploratory sensitivity never replaces its verdict. Capped numeric matches: {json.dumps(z['capped_matches'])}.

![Task accuracies](figures/accuracy.png)

![Registered math gaps](figures/forgetting_gap.png)

![Seed variability and response failures](figures/seed_and_format.png)

## Method, provenance and limits

Pinned Qwen/Qwen3-1.7B revision 70d244cc86ccca08cf5af4e1e306ecf908b1ad5e, public HF dair-ai/emotion, openai/gsm8k and allenai/ai2_arc. Reused unchanged baseline and seeds 11/22 from the two-seed run; freshly trained both seed-33 arms here, archiving the earlier full-FT seed 33. No new items were selected after inspecting confirmation. The registered items were fresh relative to the pilot and my two earlier experiments in this series. Source worker, parser, sample split, analysis and sensitivity scripts were copied from the two-seed run unchanged at the time (later edits only renamed paths and session labels). Their hashes and reused prediction hashes are saved in results/provenance/.

Same 1,024 training texts, 128 steps, effective batch eight, 192-token training limit and Adafactor. Full FT LR 1e-5, FP32 trainable base weights; all-linear LoRA LR 2e-4, rank 16, alpha 32, zero dropout, FP32 trainable adapters over FP32 base. Both bf16 autocast, no quantization. Target-only pilot selection on Qwen3-0.6B determined rates and the 3.125-pp margin before the original confirmation. Greedy GSM8K generation, thinking off, batch 24, 384-token cap; numeric parser prioritizes boxed answers, explicit answer markers, then the last number, comparing exact rational values. ARC/emotion use restricted label logits, not free responses.

CIs: 10,000 paired seed resamples then shared item draws across selected seeds, separately per task, RNG 10203. Sensitivity uses RNG 10204. Three training seeds give limited information about rare training failures; bootstrap intervals are nominal and not multiplicity-adjusted. This single model, single task and short recipe cannot establish a universal method ranking or erased internal knowledge. Pilot LR transfer, conditional H2 selection, restricted label scoring, capped responses and fallback numeric parsing remain limitations. That first experiment used a different model, task and precision recipe, so this is not a one-factor causal correction of it.

Evaluation totals across included baseline and six adapted arms: {tokens['input_tokens']:,} input tokens, {tokens['output_tokens']:,} generated math tokens and {tokens['scored_output_tokens']:,} label-scoring positions. Training counts are in each training metadata JSON. New seed-33 training: full FT {json.loads((O/'confirm_full_s33_training.json').read_text())['seconds']/60:.2f} minutes; LoRA {json.loads((O/'confirm_lora_s33_training.json').read_text())['seconds']/60:.2f} minutes.

## Timing and compute

{timing}

Stage minutes are saved in results/timing.json. Setup includes the unallocated gap between VM termination and my local recovery; that wall time is excluded from CU accounting. Only this three-seed run's allocations are charged here; the two-seed run previously reported 5.813 CU. Its pilot and previous training costs are excluded from this completion's allocation estimate. Shared-account balance changes are not attributed wholesale. Both arms ran detached with checkpoints and incremental predictions; snapshots were downloaded throughout. The first VM terminated before LoRA evaluation was durable; its incomplete LoRA predictions are archived. The unchanged LoRA training was reconstructed and its full evaluation regenerated on a replacement. Training-loss and prediction replay checks are in results/recovery_replay102d.json. The replacement fullft-lora-recovery was stopped after all results were saved. See figures/colab_run.txt, results/compute102d.json, results/environment102d.json and results/usage_checks_102d.log.

Reproduce locally: `python scripts/validate.py`, `python scripts/analyze.py`, `python scripts/truncation_sensitivity.py`, `python scripts/publish_three_seed.py`. The older orchestration scripts target the earlier GPU session and are kept for provenance only; scripts/monitor_three_seed.py and scripts/manage_three_seed.py are the ones used for this run.

Source: [LoRA vs Full Fine-tuning: An Illusion of Equivalence](https://www.microsoft.com/en-us/research/publication/lora-vs-full-fine-tuning-an-illusion-of-equivalence/).
'''
(R/'writeup.md').write_text(text)
p=R/'README.md';readme=p.read_text();readme=re.sub(r'Timing: estimated 150 minutes[^\n]*',timing,readme)
if '\n## Completed result\n' in readme:readme=readme.split('\n## Completed result\n')[0]
p.write_text(readme+f"\n## Completed result\n\nAll three pairs complete. Overall {s['verdict']}; H1 {stat(h1)} pp ({h1['verdict']}); H2 {stat(h2)} pp ({h2['verdict']}); H3 {stat(h3)} pp ({h3['verdict']}). Capped-as-wrong gap {stat(sens)} pp, exploratory. See writeup.md for the full report.\n\n{timing}\n")
(O/'completion102d.json').write_text(json.dumps({'complete':True,'seeds':[11,22,33],'registered_verdict':s['verdict'],'tokens':tokens,'headline':h1,'timing':t},indent=2))
print(text[:500])
