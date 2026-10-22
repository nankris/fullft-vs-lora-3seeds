# The three-seed answer: full fine-tuning versus LoRA

**Verdict: INCONCLUSIVE under the joint decision rule registered for the two-seed run.** All three paired seeds are complete. This completes the registered two-seed run (same items, same rule); it is not an independent replication.

**Headline: +1.93 percentage points of extra math loss from full FT versus LoRA** (95% paired bootstrap CI -1.13 to +5.00). Positive favors LoRA.

| Method | GSM8K accuracy; change [95% CI] | ARC-Easy accuracy; change [95% CI] | Emotion accuracy; gain [95% CI] |
|---|---|---|---|
| base | 80.00% | 83.00% | 47.00% |
| full | 74.00%; -6.00 [-9.60, -2.53] pp | 83.50%; +0.50 [-3.58, +4.50] pp | 78.72%; +31.72 [+27.00, +36.39] pp |
| lora | 75.93%; -4.07 [-7.60, -0.53] pp | 84.83%; +1.83 [-1.08, +4.67] pp | 79.83%; +32.83 [+28.11, +37.50] pp |

![Main results table](figures/table.png)

Adapted scores average three seeds over the SAME 500 math, 400 ARC and 600 emotion test items. There are 500 unique math questions, not 1,500 independent questions. Changes are percentage points from the shared baseline.

## Registered decisions

| Test | Estimate [95% CI], pp | Required region | Verdict |
|---|---|---|---|
| H1: extra full-FT math loss | +1.93 [-1.13, +5.00] | above 3.125 | INCONCLUSIVE |
| H2: common valid-format math gap | +4.16 [+1.30, +7.16] | above 3.125 | INCONCLUSIVE |
| H3: full minus LoRA emotion gain | -1.11 [-3.67, +1.22] | within [-3,+3] | INCONCLUSIVE |
| Original 20-pp math prediction | +1.93 [-1.13, +5.00] | above 20 | DISPROVEN |

The overall rule requires all H1/H2/H3 to be PROVEN; any DISPROVEN makes it DISPROVEN; otherwise INCONCLUSIVE. These labels apply to this fixed operational hypothesis, not to all claims about LoRA. H2 common valid-format counts by seed: [446, 435, 441]. This subset is selected by post-training behavior and can select easier questions.

## Two-sentence plain-English takeaway

Full fine-tuning and LoRA both improved emotion classification and both lost math accuracy in this recipe. The completed three-seed test does not support the original dramatic forgetting story, and the size of the measured math gap depends on how capped answers are scored.

## Math response audit

| Method | Capped responses | No number | Empty | Letter only | Mean output tokens |
|---|---:|---:|---:|---:|---:|
| base | 52/500 (10.40%) | 0 | 0 | 0 | 257.0 |
| full | 53/1500 (3.53%) | 0 | 0 | 0 | 173.7 |
| lora | 151/1500 (10.07%) | 0 | 0 | 0 | 233.3 |

Every recorded format failure was a cap hit. Unlike in the first experiment of this series, no adapted math response collapsed to a classification letter. This checks observable response behavior; it does not prove a particular internal knowledge mechanism.

## Capped-response sensitivity, kept separate

Marking every capped math answer incorrect gives full FT 73.93% and LoRA 74.13%, with extra full-FT loss +0.20 [-3.07, +3.33] pp. Baseline becomes 78.40%. The primary registered parser remains unchanged; this exploratory sensitivity never replaces its verdict. Capped numeric matches: {"base": 8, "full_s11": 0, "full_s22": 0, "full_s33": 1, "lora_s11": 10, "lora_s22": 9, "lora_s33": 8}.

![Task accuracies](figures/accuracy.png)

![Registered math gaps](figures/forgetting_gap.png)

![Seed variability and response failures](figures/seed_and_format.png)

## Method, provenance and limits

Pinned Qwen/Qwen3-1.7B revision 70d244cc86ccca08cf5af4e1e306ecf908b1ad5e, public HF dair-ai/emotion, openai/gsm8k and allenai/ai2_arc. Reused unchanged baseline and seeds 11/22 from the two-seed run; freshly trained both seed-33 arms here, archiving the earlier full-FT seed 33. No new items were selected after inspecting confirmation. The registered items were fresh relative to the pilot and my two earlier experiments in this series. Source worker, parser, sample split, analysis and sensitivity scripts were copied from the two-seed run unchanged at the time (later edits only renamed paths and session labels). Their hashes and reused prediction hashes are saved in results/provenance/.

Same 1,024 training texts, 128 steps, effective batch eight, 192-token training limit and Adafactor. Full FT LR 1e-5, FP32 trainable base weights; all-linear LoRA LR 2e-4, rank 16, alpha 32, zero dropout, FP32 trainable adapters over FP32 base. Both bf16 autocast, no quantization. Target-only pilot selection on Qwen3-0.6B determined rates and the 3.125-pp margin before the original confirmation. Greedy GSM8K generation, thinking off, batch 24, 384-token cap; numeric parser prioritizes boxed answers, explicit answer markers, then the last number, comparing exact rational values. ARC/emotion use restricted label logits, not free responses.

CIs: 10,000 paired seed resamples then shared item draws across selected seeds, separately per task, RNG 10203. Sensitivity uses RNG 10204. Three training seeds give limited information about rare training failures; bootstrap intervals are nominal and not multiplicity-adjusted. This single model, single task and short recipe cannot establish a universal method ranking or erased internal knowledge. Pilot LR transfer, conditional H2 selection, restricted label scoring, capped responses and fallback numeric parsing remain limitations. That first experiment used a different model, task and precision recipe, so this is not a one-factor causal correction of it.

Evaluation totals across included baseline and six adapted arms: 784,161 input tokens, 738,874 generated math tokens and 7,000 label-scoring positions. Training counts are in each training metadata JSON. New seed-33 training: full FT 5.71 minutes; LoRA 3.29 minutes.

## Timing and compute

Timing: estimated 150 minutes vs actual 178.2 minutes; NVIDIA L4; 2.238 CU (conservative allocation-time estimate).

Stage minutes are saved in results/timing.json. Setup includes the unallocated gap between VM termination and sandbox recovery; that wall time is excluded from CU accounting. Only this three-seed run's allocations are charged here; the two-seed run previously reported 5.813 CU. Its pilot and previous training costs are excluded from this completion's allocation estimate. Shared-account balance changes are not attributed wholesale. Both arms ran detached with checkpoints and incremental predictions; snapshots were downloaded throughout. The first VM terminated before LoRA evaluation was durable; its incomplete LoRA predictions are archived. The unchanged LoRA training was reconstructed and its full evaluation regenerated on a replacement. Training-loss and prediction replay checks are in results/recovery_replay102d.json. The replacement fullft-lora-recovery was stopped after all results were saved. See figures/colab_run.txt, results/compute102d.json, results/environment102d.json and results/usage_checks_102d.log.

Reproduce locally: `python scripts/validate.py`, `python scripts/analyze.py`, `python scripts/truncation_sensitivity.py`, `python scripts/publish_three_seed.py`. The older orchestration scripts target the earlier GPU session and are kept for provenance only; scripts/monitor_three_seed.py and scripts/manage_three_seed.py are the ones used for this run.

Source: [LoRA vs Full Fine-tuning: An Illusion of Equivalence](https://www.microsoft.com/en-us/research/publication/lora-vs-full-fine-tuning-an-illusion-of-equivalence/).
