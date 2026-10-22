# Two-seed run: full fine-tuning versus LoRA, with format controls

**Verdict: INCONCLUSIVE.** The registered three-seed confirmation did not finish within the cumulative compute budget. All estimates below are **exploratory**, using the 2 complete paired seeds (11, 22); the third seed is excluded from pooled comparisons even if one of its arms finished. No confirmatory hypothesis is declared proven or disproven.

**Headline: full fine-tuning finished 1.50 GSM8K points behind LoRA in the completed pairs.** Signed extra full-FT loss: +1.50 [-2.00, +4.90] pp, exploratory paired 95% bootstrap CI.

| Method | GSM8K accuracy; change [95% CI] | ARC-Easy accuracy; change [95% CI] | Emotion accuracy; gain [95% CI] |
|---|---|---|---|
| base | 80.00% | 83.00% | 47.00% |
| full | 74.10%; -5.90 [-9.80, -2.00] pp | 83.75%; +0.75 [-4.50, +5.75] pp | 78.25%; +31.25 [+26.50, +35.83] pp |
| lora | 75.60%; -4.40 [-8.20, -0.60] pp | 85.50%; +2.50 [-0.25, +5.25] pp | 79.42%; +32.42 [+27.67, +37.00] pp |

![Main results table](figures/table.png)

Changes are percentage points from the shared baseline. Adapted scores average 2 seeds on the same 500 GSM8K, 400 ARC-Easy and 600 emotion items; they do not represent 1000 distinct math problems.

## Registered tests and incomplete confirmation

H1 required full FT's extra math loss to exceed the pilot-selected 3.125 pp margin; H2 required that gap on common valid-format responses; H3 required emotion gains within +/-3 pp. All three remain INCONCLUSIVE because the registered sample is incomplete. The original 20-point prediction stays a separate, unestablished claim.

For transparency, the exploratory H1 estimate is +1.50 [-2.00, +4.90] pp; H2 is +4.54 [+1.19, +7.98] pp on [446, 435] common valid-format questions; H3 (full FT minus LoRA target gain) is -1.17 [-4.33, +2.00] pp. These are descriptive intervals, not replacements for the registered decision. With only two complete seed pairs, seed uncertainty is particularly poorly estimated.

## Two-sentence plain-English takeaway

The completed runs showed a small math gap favoring LoRA, but counting capped answers as wrong reversed its direction. The planned three-seed confirmation remained incomplete, so these results do not settle the forgetting hypothesis or prove equal target-task gains.

## Math response audit

| Method | Format failure | No number | Empty | Capped | Letter only | Mean generated tokens |
|---|---:|---:|---:|---:|---:|---:|
| base | 52/500 (10.40%) | 0/500 (0.00%) | 0/500 (0.00%) | 52/500 (10.40%) | 0/500 (0.00%) | 257.0 |
| full | 28/1000 (2.80%) | 0/1000 (0.00%) | 0/1000 (0.00%) | 28/1000 (2.80%) | 0/1000 (0.00%) | 161.1 |
| lora | 107/1000 (10.70%) | 0/1000 (0.00%) | 0/1000 (0.00%) | 107/1000 (10.70%) | 0/1000 (0.00%) | 237.9 |

Categories overlap. Format failure includes capped generation, missing numeric answers, empty responses and single-letter answers. H2 removes items failing format in either paired arm, making it a conditional comparison that can select easier questions. A parseable wrong answer still does not prove erased knowledge.

## Post-hoc truncation sensitivity

The registered primary parser counts numeric matches even when capped. Counting every capped response as incorrect instead gives full FT 74.10% and LoRA 73.70%, an extra full-FT loss of -0.40 [-4.00, +3.00] pp. This changes the point-estimate direction. Nineteen capped LoRA responses and zero capped full-FT responses in the included pairs had matched the gold numeric answer; the baseline had eight. This exploratory check changes the scoring rule, not the registered verdict, and demonstrates sensitivity to truncation. See results/truncation_sensitivity.json.

## Method

The pilot used Qwen/Qwen3-0.6B: 1,024 emotion training examples, 192 emotion validation texts, 64 GSM8K and 100 ARC-Easy questions. Full-FT learning rates were 1e-5 and 5e-5; LoRA rates were 5e-5 and 2e-4. Target validation accuracy selected full FT at 1e-5 and LoRA at 2e-4. The selected pilot math gap was two answers out of 64, or 3.125 pp. A mapping committed before the pilot converted that gap to the confirmatory margin. The README and selected configuration were committed before fresh-model confirmation.

Confirmation used Qwen/Qwen3-1.7B, a different model from the earlier Qwen3-4B experiments, and public HF dair-ai/emotion rather than AG News. Pilot and confirmatory samples are disjoint, including exact emotion-text deduplication. The 500 confirmatory GSM8K items also exclude the items used in my two earlier experiments in this series. Training used 1,024 new examples, 128 optimizer updates, effective batch eight, response-only loss, 192-token training limit and Adafactor. Full FT stores trainable weights in FP32; LoRA r=16, alpha=32, dropout=0 targets all eligible linear layers with FP32 trainable adapters. Both use bf16 autocast and no quantization. Training left-truncates prompts to reserve answer tokens; evaluation does not truncate inputs.

GSM8K uses greedy generation, thinking disabled, a 384-token cap and a numeric parser prioritizing boxed answers, explicit answer markers, then the last number. Exact rational values are compared. All generated responses and token counts are retained. ARC and emotion use restricted next-token label scores rather than free generation. Emotion uses the sampled natural class mix. The label-token audit is saved in results/label_token_audit.json.

Exploratory CIs use 10,000 bootstrap resamples (RNG 10203) of complete paired seeds and shared item indices across those seeds, separately for each benchmark. This preserves item difficulty correlation. Neither bootstrapping nor fresh items compensate for a missing training seed. The sealed default scripts/analyze.py still requires all three pairs; the explicitly labelled --descriptive-seeds option produces results/descriptive_summary.json separately.

## Resources, recovery and limitations

| Method | Trainable parameters | Mean train minutes | Peak allocated GB |
|---|---:|---:|---:|
| full | 1,720,574,976 | 5.54 | 17.65 |
| lora | 17,432,576 | 3.26 | 8.15 |

The included evaluations processed 560,115 input tokens, generated 527,482 math output tokens, and scored 5,000 classification positions. Counts exclude the pilot, archived predictions and the excluded partial seed. Training token counts are saved in metadata.

Three VMs were terminated and a fourth recovered the same protocol. The unchanged baseline was restored. Interrupted seed-11 training reproduced its first 128 losses exactly; its active evaluation was regenerated in full. The third-seed attempt exhausted the cumulative safety allowance. All lost work, provisioning and terminated allocations count toward compute; shared account balance changes are not charged wholly to this experiment. No post-result seed expansion or hypothesis change was made. See results/completion_status.json, results/session_history*.txt and results/allocation*.json.

The pilot's high full-FT rate produced empty math answers on all 64 pilot items and worse target validation performance. It was rejected by the preset target-only selection rule, not by inspecting confirmation. This is evidence of recipe sensitivity, not a controlled claim that learning rate alone explains differences across model sizes and tasks.

Other limits: one narrow classification task, one confirmatory size and one adapter rank; only two rates per method; learning-rate transfer from 0.6B to 1.7B; numeric fallback can accept an intermediate value; restricted label scoring can reflect calibration. No weight-geometry or internal knowledge mechanism was measured. The exploratory intervals are nominal, uncorrected for multiple comparisons, and limited by two observed seeds.

![Task accuracies](figures/accuracy.png)

![Format-controlled math comparison](figures/forgetting_gap.png)

![Seed variation and format failures](figures/seed_and_format.png)

Timing: estimated 210 minutes vs actual 501.1 minutes; NVIDIA L4; 5.813 CU (allocation-time estimate).

Timing stages are in results/timing.json. Setup includes queue, recovery downtime, downloads and unobserved lost work; GPU run and evaluation stages use surviving logs. The session fullft-lora was stopped at the safety boundary. No other experiment session was accessed or stopped.

Reproduce: python scripts/validate.py; python scripts/analyze.py --descriptive-seeds 11 22; python scripts/finalize_incomplete.py. Raw JSONL/CSV, sample IDs, pinned revisions and logs are under results/; hardware and run excerpts are in figures/colab_run.txt. Source: [LoRA vs Full Fine-tuning: An Illusion of Equivalence](https://www.microsoft.com/en-us/research/publication/lora-vs-full-fine-tuning-an-illusion-of-equivalence/).
