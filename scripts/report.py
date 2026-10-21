"""Render final numerical report from validated, complete confirmatory predictions."""
import json,pathlib,datetime,time
R=pathlib.Path(__file__).resolve().parents[1];O=R/'results'
s=json.load(open(O/'summary.json'));c=json.load(open(O/'confirm_config.json'));tim=json.load(open(O/'timing.json'));acct=json.load(open(O/'compute_accounting.json'))
def st(x):return 'undefined (no common valid-format items)' if x['estimate'] is None else f"{x['estimate']:+.2f} [{x['ci'][0]:+.2f}, {x['ci'][1]:+.2f}]"
def ac(m,t):return f"{s['base'][t]['accuracy']:.2f}%" if m=='base' else f"{s['arms'][m][t]['accuracy']['estimate']:.2f}%; Δ {st(s['arms'][m][t]['change'])}"
lines=['| Method | GSM8K | ARC-Easy | Emotion |','|---|---|---|---|']
for m in ['base','full','lora']:lines.append('| '+m+' | '+' | '.join(ac(m,t) for t in ['gsm','arc','emotion'])+' |')
table='\n'.join(lines)

format_lines=['| Model | Responses | Format failure | No number | Empty | Capped | Letter only | Mean output tokens |','|---|---:|---:|---:|---:|---:|---:|---:|']
for method in ['base','full','lora']:
 tags=['base'] if method=='base' else [f'{method}_s{x}' for x in [11,22,33]]
 n=sum(s['format'][tag]['n'] for tag in tags)
 vals=[sum(s['format'][tag][k] for tag in tags) for k in ['format_failure','no_number','empty','capped','letter_only']]
 format_lines.append('| '+method+' | '+str(n)+' | '+' | '.join(f'{v}/{n} ({100*v/n:.2f}%)' for v in vals)+' | '+f"{sum(s['format'][tag]['mean_output_tokens']*s['format'][tag]['n'] for tag in tags)/n:.1f}"+' |')
format_table='\n'.join(format_lines)

if s['H1']['verdict']=='PROVEN':takeaway1='Full fine-tuning lost more math accuracy than LoRA by more than the registered margin in this recipe.'
elif s['H1']['verdict']=='DISPROVEN':takeaway1='This recipe did not support the registered prediction that full fine-tuning would lose substantially more math accuracy than LoRA.'
else:takeaway1='This test could not resolve whether full fine-tuning loses more math accuracy than LoRA by the registered amount.'
takeaway2=f"The measured gap was {s['H1']['estimate']:+.2f} points, while the format-controlled test was {s['H2']['verdict'].lower()} and target-gain equivalence was {s['H3']['verdict'].lower()}."
headline=(f"Full fine-tuning lost {s['H1']['estimate']:.2f} more GSM8K percentage points than LoRA" if s['H1']['estimate']>=0 else f"Full fine-tuning retained {-s['H1']['estimate']:.2f} more GSM8K percentage points than LoRA")
usage=acct['allocated_CU_estimate'];timing=f"Timing: estimated 210 min vs actual {tim['actual_minutes']:.1f} min; NVIDIA L4; {usage:.3f} CU across all allocations (time-based estimate)."
resource_rows=['| Method | Trainable parameters | Mean training min | Peak allocated GB |','|---|---:|---:|---:|']
for method in ['full','lora']:
 runs=[json.load(open(O/f'confirm_{method}_s{x}_training.json')) for x in [11,22,33]]
 resource_rows.append(f"| {method} | {runs[0]['trainable']:,} | {sum(x['seconds'] for x in runs)/180:.2f} | {max(x['peak_gb'] for x in runs):.2f} |")
resources='\n'.join(resource_rows)
token_totals={k:sum(d[k] for tag in s['tokens'].values() for d in tag.values()) for k in ['input_tokens','output_tokens','scored_output_tokens']}
text=f'''# Full fine-tuning versus LoRA after emotion adaptation

**Verdict: {s['verdict']}.**

**Headline: {headline}.** The signed extra-loss estimate is {s['H1']['estimate']:+.2f} pp; negative favors full FT. Its paired 95% bootstrap CI is [{s['H1']['ci'][0]:+.2f}, {s['H1']['ci'][1]:+.2f}] pp.

{table}

Changes are percentage points from the same unadapted model. Adapted accuracies average three paired training seeds; intervals resample both paired seeds and shared benchmark items.

![Results table](figures/table.png)

## Registered hypotheses

- H1: extra full-FT math loss exceeds the pilot-selected {s['margin_pp']:.4f} pp margin: {st(s['H1'])} pp; **{s['H1']['verdict']}**.
- H2: same comparison on common valid-format items: {st(s['H2'])} pp; **{s['H2']['verdict']}**. Included items per paired seed: {s['valid_math_per_seed']} of 500.
- H3: full-FT minus LoRA emotion gain falls within +/-3 pp: {st(s['H3'])} pp; **{s['H3']['verdict']}**.

Hari's original H1 was at least 20 pp. The pilot gap was {c['pilot_gap_pp']:.4f} pp; the separately committed mapping yielded {c['margin_pp']:.4f} pp for confirmation. This is a narrower hypothesis if the margin is below 20, not evidence for the original magnitude. Configuration and pilot scores are in results/confirm_config.json. The original 20-point H1 verdict is {s['original_20pp_H1']['verdict']}, using the same confidence interval against 20 pp.

## Math response audit

{format_table}

Failure categories overlap. Adapted counts pool three runs of the same 500 items, not 1,500 distinct questions.

## Two-sentence takeaway

{takeaway1} {takeaway2}

## What ran

Pilot: Qwen/Qwen3-0.6B, 1,024 emotion training examples, 192 emotion validation items, 64 fresh GSM8K items and 100 ARC-Easy items. Full FT swept 1e-5/5e-5; rank-16 all-linear LoRA swept 5e-5/2e-4. Each method selected the learning rate with highest target validation accuracy; ties selected the smaller rate. Confirmation used Qwen/Qwen3-1.7B on disjoint text and item samples, 1,024 new emotion training examples, 500 GSM8K test items excluding #102/#102b, 400 ARC-Easy and 600 emotion test items. Three training seeds: 11, 22, 33. Selected LRs: full FT {c['full_lr']:g}, LoRA {c['lora_lr']:g}. All arms used 128 steps, effective batch 8, Adafactor, response-only loss, sequence length 192. Training left-truncated the prompt to reserve answer tokens; evaluation did not truncate inputs. Emotion accuracy uses the sampled natural class mix, not a balanced-class metric. FP32 stored weights/optimizer updates, bf16 autocast, no quantization. LoRA rank 16, alpha 32, dropout 0, all-linear. Model revisions and software versions are saved in results/*_environment.json.

Math generation used greedy decoding with thinking disabled and a 384-token cap. The parser prioritizes boxed values, explicit answer markers, then the last number and compares exact rational values. Raw responses, token counts, cap flags and no-number/letter-only/empty flags are saved per item. Format failure includes capped outputs even when a number is parseable; H2 uses the intersection of valid-format outputs in both arms for each seed. ARC/emotion choose the largest restricted next-token label logit. These are classification scores, not unconstrained answer quality.

Bootstrap: 10,000 paired two-level draws, RNG 10203, resampling 3 paired seed slots then one shared item draw across selected seeds, separately by benchmark. H1/H2 require the entire 95% CI above the margin to be PROVEN, below to be DISPROVEN; overlap means INCONCLUSIVE. H3 requires its entire CI inside [-3,3] for PROVEN, wholly outside for DISPROVEN. Overall PROVEN requires all three; any DISPROVEN gives overall DISPROVEN; otherwise INCONCLUSIVE. These labels apply to this registered recipe, not universal model behavior.

## Caveats

Three seeds estimate training variability poorly. The small pilot can select a noisy learning rate or margin, and changing model size between pilot and confirmation can weaken transfer. This is one narrow dataset, short training budget and adapter rank. Last-number fallback can accept an intermediate value, especially in capped outputs; H2 reduces that concern but conditions on post-training behavior and can exclude harder items differently. Clean output does not prove unchanged reasoning, and a score decrease does not prove knowledge erasure. Emotion/ARC scores can move through label calibration. No mechanism from the source paper is measured. No multiple-comparison correction is applied; the joint PROVEN rule is conservative but the separate intervals are nominal.

![Accuracy by task](figures/accuracy.png)

![Math gap with format controls](figures/forgetting_gap.png)

![Seeds and format failures](figures/seed_and_format.png)

## Training resources and token counts

{resources}

Confirmation evaluated {token_totals['input_tokens']:,} input tokens, generated {token_totals['output_tokens']:,} math output tokens, and scored {token_totals['scored_output_tokens']:,} next-token classification positions. Scored positions are distinct from freely generated tokens. Training token counts are saved in each training metadata file; resource figures exclude downloads, evaluation and lost work.

## Reproduction, compute and evidence

Run scripts/validate.py, scripts/analyze.py, then scripts/report.py using /workspace/tools/mlenv/bin/python. Raw predictions, samples, revisions, pilot selection, timing and compute accounting are under results/. See figures/colab_run.txt for hardware and timestamped training/evaluation logs. The named Colab session b9-102c was stopped after completion; no other session was accessed or stopped. Local git only, no push.

{timing}

CU sums the first allocation through its logged termination and all replacement allocations through termination or stop, at the observed L4 rate of 1.54 CU/hour. Two VMs were pruned and unsynced work was lost; saved baseline predictions were restored and the unchanged protocol completed on a third L4. Interrupted seed-11 outputs were archived and its complete evaluation was regenerated after reconstructing the model. See results/session_history*.txt and results/allocation*.json. Replacement allocations are conservatively accounted from timestamps before their creation records. Shared account balance changes include concurrent sessions and are not attributed to this experiment. Setup includes queue waiting, recovery downtime and unobserved work from the pruned VM. Training/evaluation stage times come from saved run logs and therefore undercount the lost work; CU accounting includes its full allocation duration.

Source: [LoRA vs Full Fine-tuning: An Illusion of Equivalence](https://www.microsoft.com/en-us/research/publication/lora-vs-full-fine-tuning-an-illusion-of-equivalence/).
'''
(R/'writeup.md').write_text(text)
readme=(R/'README.md').read_text().split('\n## Completed run')[0]
(R/'README.md').write_text(readme+'\n## Completed run\n\n'+timing+'\n\nFinal results and limitations: writeup.md. Verdict: '+s['verdict']+'.\n')
logs=[]
for p in sorted(O.glob('colab_*.log')):logs.append('FILE '+p.name+'\n'+p.read_text(errors='replace'))
(R/'figures/colab_run.txt').write_text('\n\n'.join(logs))
print('Wrote writeup.md and proof logs')
