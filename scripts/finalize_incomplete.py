"""Publish an explicitly incomplete registered test, with exploratory complete-pair results.

This is an operational fallback, not a change to the sealed decision rule.
Never promote these exploratory intervals to a confirmatory verdict.
"""
import pathlib,json,subprocess,sys,datetime,time,re,hashlib
R=pathlib.Path(__file__).resolve().parents[1];O=R/'results';PY=sys.executable
assert len(list(O.glob('confirm_*_DONE.json')))<7,'Use finalize.py for complete confirmation'
sessions=subprocess.check_output(['colab','sessions'],text=True);assert '[fullft-lora]' not in sessions
(O/'sessions_final.txt').write_text(sessions)
p=subprocess.run(['colab','usage'],text=True,capture_output=True,check=True);(O/'usage_after_stop.txt').write_text(p.stdout+p.stderr)
seeds=[s for s in [11,22,33] if all((O/f'confirm_{m}_s{s}_DONE.json').exists() for m in ['full','lora'])]
assert seeds, 'No complete paired seed available'
for script in ['validate.py','audit_samples.py','pilot_report.py']:
 subprocess.run([PY,str(R/'scripts'/script)],cwd=R,check=True)
subprocess.run([PY,str(R/'scripts/analyze.py'),'--descriptive-seeds',*map(str,seeds)],cwd=R,check=True)
subprocess.run([PY,str(R/'scripts/truncation_sensitivity.py')],cwd=R,check=True)
trunc=json.loads((O/'truncation_sensitivity.json').read_text())
subprocess.run([PY,str(R/'scripts/plot_sensitivity.py')],cwd=R,check=True)
a=json.loads((O/'allocation.json').read_text());stop=json.loads((O/'BUDGET_STOP.json').read_text())
cu=a['prior_CU_estimate']+(stop['epoch']-a['allocated_epoch'])/3600*1.54
assert cu<6,cu
account={'stop_epoch':stop['epoch'],'allocated_CU_estimate':cu,'prior_CU_estimate':a['prior_CU_estimate'],'accounting':'All four allocations, through logged runtime termination or final stop, at observed 1.54 CU/hour. Conservative start timestamps; estimate, not isolated billing.'}
(O/'compute_accounting.json').write_text(json.dumps(account,indent=2)+'\n')
t=json.loads((O/'timing.json').read_text());now=datetime.datetime.now(datetime.timezone.utc);start=datetime.datetime.fromisoformat(t['start_ist'])
train=sum(json.loads(p.read_text())['seconds'] for p in O.glob('*_training.json'))/60
if (O/'interrupted_training_stats.json').exists():train+=json.loads((O/'interrupted_training_stats.json').read_text())['full_s11_second_allocation']['seconds']/60
# Logs contain distinct VM phases; partial evaluations count as work, not scores.
ev={}
for log in O.glob('colab_*.log'):
 if 'snapshot' in log.stem:continue
 for line in log.read_text(errors='replace').splitlines():
  m=re.search(r'EVAL (\S+) (\S+) \d+/\d+ seconds=([\d.]+)',line)
  if m:ev[(log.stem,m[1],m[2])]=max(ev.get((log.stem,m[1],m[2]),0),float(m[3]))
# Add time in interrupted training attempts not represented by a completed metadata file.
extra_train=0
for log in O.glob('colab_*.log'):
 if 'snapshot' in log.stem:continue
 steps={}
 for line in log.read_text(errors='replace').splitlines():
  m=re.search(r'TRAIN (\S+) step=(\d+)/128 .* seconds=([\d.]+)',line)
  if m:steps[m[1]]=(int(m[2]),float(m[3]))
 extra_train+=sum(seconds/60 for step,seconds in steps.values() if step<128)
train+=extra_train;eval_min=sum(ev.values())/60;actual=(now-start).total_seconds()/60;writeup=max(0,(now.timestamp()-account['stop_epoch'])/60)
t.update(end_ist=now.astimezone(datetime.timezone(datetime.timedelta(hours=5,minutes=30))).isoformat(),actual_minutes=actual,GPU='NVIDIA L4',CU_estimate=cu,stage_minutes={'setup':actual-train-eval_min-writeup,'GPU run':train,'eval':eval_min,'writeup':writeup},stage_accounting='Exclusive wall-time partition. GPU run uses completed training metadata plus logged interrupted attempts; eval sums per-VM evaluation log durations. Writeup is post-stop finalization; concurrent drafting belongs to the running stage. Setup is the remainder, including queue, downloads, recovery downtime and unobserved lost work. Stage log totals are estimates; all allocation time counts toward CU.')
(O/'timing.json').write_text(json.dumps(t,indent=2)+'\n')
s=json.loads((O/'descriptive_summary.json').read_text());c=json.loads((O/'confirm_config.json').read_text());n=len(seeds)
def stat(d):return f"{d['estimate']:+.2f} [{d['ci'][0]:+.2f}, {d['ci'][1]:+.2f}]" if d['estimate'] is not None else 'undefined'
def acc(m,k):return s['base'][k]['accuracy'] if m=='base' else s['arms'][m][k]['accuracy']['estimate']
rows=['| Method | GSM8K accuracy; change [95% CI] | ARC-Easy accuracy; change [95% CI] | Emotion accuracy; gain [95% CI] |','|---|---|---|---|']
for m in ['base','full','lora']:
 row=[m]
 for k in ['gsm','arc','emotion']:
  row.append(f"{acc(m,k):.2f}%"+('' if m=='base' else '; '+stat(s['arms'][m][k]['change'])+' pp'))
 rows.append('| '+' | '.join(row)+' |')
head=s['H1']['estimate'];direction='behind' if head>=0 else 'ahead of'
timing=f"Timing: estimated 210 minutes vs actual {actual:.1f} minutes; NVIDIA L4; {cu:.3f} CU (allocation-time estimate)."
counts={}
for tag in ['base']+[f'{m}_s{x}' for m in ['full','lora'] for x in [11,22,33]]:
 counts[tag]={task:len((O/f'confirm_{tag}_{task}.jsonl').read_text().splitlines()) if (O/f'confirm_{tag}_{task}.jsonl').exists() else 0 for task in ['gsm','arc','emotion']}
(O/'completion_status.json').write_text(json.dumps({'verdict':'INCONCLUSIVE','reason':'Registered three paired seeds not completed before cumulative CU safety stop','complete_paired_seeds':seeds,'required_paired_seeds':[11,22,33],'prediction_counts':counts,'selection_rule':'All and only complete paired seeds, independent of scores; incomplete or unpaired seed excluded from pooled comparisons'},indent=2)+'\n')
formats=['| Method | Format failure | No number | Empty | Capped | Letter only | Mean generated tokens |','|---|---:|---:|---:|---:|---:|---:|']
format_rate={}
for method in ['base','full','lora']:
 tags=['base'] if method=='base' else [f'{method}_s{x}' for x in seeds];nn=sum(s['format'][tag]['n'] for tag in tags)
 vals=[sum(s['format'][tag][k] for tag in tags) for k in ['format_failure','no_number','empty','capped','letter_only']]
 format_rate[method]=100*vals[0]/nn
 formats.append('| '+method+' | '+' | '.join(f'{v}/{nn} ({v/nn*100:.2f}%)' for v in vals)+' | '+f"{sum(s['format'][tag]['mean_output_tokens'] for tag in tags)/len(tags):.1f}"+' |')
resources=['| Method | Trainable parameters | Mean train minutes | Peak allocated GB |','|---|---:|---:|---:|']
for method in ['full','lora']:
 runs=[json.loads((O/f'confirm_{method}_s{x}_training.json').read_text()) for x in seeds]
 resources.append(f"| {method} | {runs[0]['trainable']:,} | {sum(x['seconds'] for x in runs)/60/n:.2f} | {max(x['peak_gb'] for x in runs):.2f} |")
tokens={k:sum(d[k] for tag in s['tokens'].values() for d in tag.values()) for k in ['input_tokens','output_tokens','scored_output_tokens']}
writeup=f'''# Full fine-tuning versus LoRA, with format controls

**Verdict: INCONCLUSIVE.** The registered three-seed confirmation did not finish within the cumulative compute budget. All estimates below are **exploratory**, using the {n} complete paired seeds ({', '.join(map(str,seeds))}); the third seed is excluded from pooled comparisons even if one of its arms finished. No confirmatory hypothesis is declared proven or disproven.

**Headline: full fine-tuning finished {abs(head):.2f} GSM8K points {direction} LoRA in the completed pairs.** Signed extra full-FT loss: {stat(s['H1'])} pp, exploratory paired 95% bootstrap CI.

{chr(10).join(rows)}

![Main results table](figures/table.png)

Changes are percentage points from the shared baseline. Adapted scores average {n} seeds on the same 500 GSM8K, 400 ARC-Easy and 600 emotion items; they do not represent {n*500} distinct math problems.

## Registered tests and incomplete confirmation

H1 required full FT's extra math loss to exceed the pilot-selected 3.125 pp margin; H2 required that gap on common valid-format responses; H3 required emotion gains within +/-3 pp. All three remain INCONCLUSIVE because the registered sample is incomplete. The original 20-point prediction stays a separate, unestablished claim.

For transparency, the exploratory H1 estimate is {stat(s['H1'])} pp; H2 is {stat(s['H2'])} pp on {s['valid_math_per_seed']} common valid-format questions; H3 (full FT minus LoRA target gain) is {stat(s['H3'])} pp. These are descriptive intervals, not replacements for the registered decision. With only two complete seed pairs, seed uncertainty is particularly poorly estimated.

## Two-sentence plain-English takeaway

The completed runs showed a small math gap favoring LoRA, but counting capped answers as wrong reversed its direction. The planned three-seed confirmation remained incomplete, so these results do not settle the forgetting hypothesis or prove equal target-task gains.

## Math response audit

{chr(10).join(formats)}

Categories overlap. Format failure includes capped generation, missing numeric answers, empty responses and single-letter answers. H2 removes items failing format in either paired arm, making it a conditional comparison that can select easier questions. A parseable wrong answer still does not prove erased knowledge.

## Post-hoc truncation sensitivity

The registered primary parser counts numeric matches even when capped. Counting every capped response as incorrect instead gives full FT {trunc['arms']['full']['accuracy']:.2f}% and LoRA {trunc['arms']['lora']['accuracy']:.2f}%, an extra full-FT loss of {stat(trunc['extra_full_loss'])} pp. This changes the point-estimate direction. Nineteen capped LoRA responses and zero capped full-FT responses in the included pairs had matched the gold numeric answer; the baseline had eight. This exploratory check changes the scoring rule, not the registered verdict, and demonstrates sensitivity to truncation. See results/truncation_sensitivity.json.

## Method

The pilot used Qwen/Qwen3-0.6B: 1,024 emotion training examples, 192 emotion validation texts, 64 GSM8K and 100 ARC-Easy questions. Full-FT learning rates were 1e-5 and 5e-5; LoRA rates were 5e-5 and 2e-4. Target validation accuracy selected full FT at 1e-5 and LoRA at 2e-4. The selected pilot math gap was two answers out of 64, or 3.125 pp. A mapping committed before the pilot converted that gap to the confirmatory margin. The README and selected configuration were committed before fresh-model confirmation.

Confirmation used Qwen/Qwen3-1.7B, a different model from the earlier Qwen3-4B experiments, and public HF dair-ai/emotion rather than AG News. Pilot and confirmatory samples are disjoint, including exact emotion-text deduplication. The 500 confirmatory GSM8K items also exclude the items used in my two earlier experiments in this series. Training used 1,024 new examples, 128 optimizer updates, effective batch eight, response-only loss, 192-token training limit and Adafactor. Full FT stores trainable weights in FP32; LoRA r=16, alpha=32, dropout=0 targets all eligible linear layers with FP32 trainable adapters. Both use bf16 autocast and no quantization. Training left-truncates prompts to reserve answer tokens; evaluation does not truncate inputs.

GSM8K uses greedy generation, thinking disabled, a 384-token cap and a numeric parser prioritizing boxed answers, explicit answer markers, then the last number. Exact rational values are compared. All generated responses and token counts are retained. ARC and emotion use restricted next-token label scores rather than free generation. Emotion uses the sampled natural class mix. The label-token audit is saved in results/label_token_audit.json.

Exploratory CIs use 10,000 bootstrap resamples (RNG 10203) of complete paired seeds and shared item indices across those seeds, separately for each benchmark. This preserves item difficulty correlation. Neither bootstrapping nor fresh items compensate for a missing training seed. The sealed default scripts/analyze.py still requires all three pairs; the explicitly labelled --descriptive-seeds option produces results/descriptive_summary.json separately.

## Resources, recovery and limitations

{chr(10).join(resources)}

The included evaluations processed {tokens['input_tokens']:,} input tokens, generated {tokens['output_tokens']:,} math output tokens, and scored {tokens['scored_output_tokens']:,} classification positions. Counts exclude the pilot, archived predictions and the excluded partial seed. Training token counts are saved in metadata.

Three VMs were terminated and a fourth recovered the same protocol. The unchanged baseline was restored. Interrupted seed-11 training reproduced its first 128 losses exactly; its active evaluation was regenerated in full. The third-seed attempt exhausted the cumulative safety allowance. All lost work, provisioning and terminated allocations count toward compute; shared account balance changes are not charged wholly to this experiment. No post-result seed expansion or hypothesis change was made. See results/completion_status.json, results/session_history*.txt and results/allocation*.json.

The pilot's high full-FT rate produced empty math answers on all 64 pilot items and worse target validation performance. It was rejected by the preset target-only selection rule, not by inspecting confirmation. This is evidence of recipe sensitivity, not a controlled claim that learning rate alone explains differences across model sizes and tasks.

Other limits: one narrow classification task, one confirmatory size and one adapter rank; only two rates per method; learning-rate transfer from 0.6B to 1.7B; numeric fallback can accept an intermediate value; restricted label scoring can reflect calibration. No weight-geometry or internal knowledge mechanism was measured. The exploratory intervals are nominal, uncorrected for multiple comparisons, and limited by two observed seeds.

![Task accuracies](figures/accuracy.png)

![Format-controlled math comparison](figures/forgetting_gap.png)

![Seed variation and format failures](figures/seed_and_format.png)

{timing}

Timing stages are in results/timing.json. Setup includes queue, recovery downtime, downloads and unobserved lost work; GPU run and evaluation stages use surviving logs. The session fullft-lora was stopped at the safety boundary.

Reproduce: python scripts/validate.py; python scripts/analyze.py --descriptive-seeds {' '.join(map(str,seeds))}; python scripts/finalize_incomplete.py. Raw JSONL/CSV, sample IDs, pinned revisions and logs are under results/; hardware and run excerpts are in figures/colab_run.txt. Source: [LoRA vs Full Fine-tuning: An Illusion of Equivalence](https://www.microsoft.com/en-us/research/publication/lora-vs-full-fine-tuning-an-illusion-of-equivalence/).
'''
(R/'writeup.md').write_text(writeup)
readme=(R/'README.md').read_text().split('\n## Completed run')[0].split('\n## Final outcome')[0]
readme=re.sub(r'Timing: estimated 210 minutes \([^\n]+',timing+' See results/timing.json for the original stage estimates and final stage accounting.',readme,count=1)
(R/'README.md').write_text(readme+'\n## Final outcome\n\nINCONCLUSIVE: the registered three-seed confirmation is incomplete. The two complete pairs are reported only as exploratory results; no hypothesis or sample-size requirement was relaxed. See writeup.md and results/completion_status.json.\n\n'+timing+'\n')
# A separate template keeps the publication prose reviewable without mixing it into analysis.
ns={'json':json,'s':s,'c':c,'t':t,'a':account,'seeds':seeds,'stat':stat,'acc':acc,'format_rate':format_rate,'head':head,'direction':direction,'timing':timing,'R':R,'O':O}
exec(compile((R/'scripts/blog_incomplete.py').read_text(),'blog_incomplete.py','exec'),ns)
logs=['FILE '+p.name+'\n'+p.read_text(errors='replace') for p in sorted(O.glob('colab_*.log'))]
(R/'figures/colab_run.txt').write_text('\n\n'.join(logs))
manifest={str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for pat in ['*.json','*.jsonl','*.csv'] for p in sorted(O.glob(pat)) if p.name!='release_manifest.json'}
manifest['registration_commit']=subprocess.check_output(['git','log','-1','--format=%H','--grep=Seal pilot-selected'],cwd=R,text=True).strip()
(O/'release_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Incomplete confirmation published honestly:',seeds,'CU',cu)
