# Full fine-tuning versus LoRA: the registered three-seed test

Question: Does full fine-tuning lose more math accuracy than LoRA after emotion adaptation, controlling for answer format?

This completes my earlier two-seed run of the same test; it is not a new independent confirmation. The two-seed run's protocol and registration are preserved in [results/provenance/two_seed_run_README.md](results/provenance/two_seed_run_README.md). No hypothesis, sample, parser, model, hyperparameter or statistical rule is changed. Source: [LoRA vs Full Fine-tuning: An Illusion of Equivalence](https://www.microsoft.com/en-us/research/publication/lora-vs-full-fine-tuning-an-illusion-of-equivalence/).

## Registration before the third seed was run

Reuse completed paired seeds 11 and 22 and the shared baseline from the two-seed run. Run BOTH full FT and LoRA seed 33 from the pinned pretrained Qwen/Qwen3-1.7B revision 70d244cc86ccca08cf5af4e1e306ecf908b1ad5e. Full FT LR 1e-5, LoRA LR 2e-4, rank 16, alpha 32, dropout zero, all-linear. Adafactor, 128 steps, batch eight via four microbatches of two, 192-token training limit, response-only loss, FP32 trainable weights with bf16 autocast, no quantization. Exact 1,024 emotion training texts and evaluation items are copied in results/samples.json: 500 GSM8K, 400 ARC-Easy, 600 emotion. Pilot and confirmatory items are disjoint, and confirmatory math excludes the questions used in my two earlier experiments in this series. These are fresh relative to the pilot and those experiments, but intentionally the SAME registered test items as the two-seed run, not new data chosen after results.

GSM8K: greedy decoding, thinking off, 384-token cap, batch 24, boxed/answer-marker/last-number parser with exact rational comparison. All output text, token counts and failure flags retained. Emotion and ARC use restricted next-token scoring. Worker and analysis are copied from the two-seed run unchanged (apart from the working-path and session labels); the working path on the GPU VM is /content/fullft_lora. No earlier session is accessed.

H1: extra full-FT math loss (LoRA accuracy minus full accuracy) exceeds 3.125 pp. H2: same margin on common valid-format items per paired seed. Margin comes from the sealed pilot mapping and observed two-answer/64 pilot gap, not a new guess. Its practical meaning is approximately three extra math failures per hundred after adaptation. H3: full minus LoRA emotion gain equivalent within +/-3 pp, allowing at most three extra target errors per hundred. Original 20-pp prediction remains separately tested and must not be replaced by the smaller margin in the narrative.

10,000 paired-seed bootstrap draws, RNG 10203; independently for each task draw item indices shared across selected seeds. H1/H2 PROVEN if lower 95% percentile bound exceeds 3.125, DISPROVEN if upper bound below 3.125, otherwise INCONCLUSIVE. H3 PROVEN if CI strictly inside [-3,3], DISPROVEN if wholly outside, otherwise INCONCLUSIVE. Overall PROVEN requires all three; DISPROVEN if any is disproven; otherwise INCONCLUSIVE. Require ALL three pairs. No sample expansion or selective seed removal. Three seeds and 500 unique math items may remain insufficient for this small margin.

Post-hoc sensitivity: unchanged copied script marks every capped response incorrect; report separately and never replace the registered decision.

## Decisions

- The two-seed run contains a completed full-FT seed-33 arm, but I decided to run both seed-33 arms again. I archived it in results/provenance and and reran full seed 33 as well as LoRA, independent of its score. The active third-seed files come entirely from this allocation.
- Reuse baseline and seeds 11/22 exactly, avoiding duplicate compute and preserving the intended paired design. Source scripts were kept as they were; only the unchanged worker, validator, analyzer and sensitivity scripts were executed here. The older orchestration scripts hardcode the earlier GPU session and were not run.
- A fixed 6-CU cap applies to this run's allocation; the two-seed run's compute is reported separately. Compute is recorded as allocation duration times the observed L4 CU/hour, rather than attributing shared-account balance changes.
- Use detached VM-side worker, checkpoint every 32 steps, incremental predictions, independent snapshots and frequent local downloads. The GPU session was stopped on completion or failure.

## Timing and resume

Timing: estimated 150 minutes vs actual 178.2 minutes; NVIDIA L4; 2.238 CU (conservative allocation-time estimate).

## Snapshot recovery during seed-33 evaluation

On resume the worker was healthy, but GNU tar had returned warning status 1 because the result directory changed while being archived. That terminated the independent snapshot/watchdog process. Only this run's monitoring script was changed to accept tar status 1 and retry other failures, then restarted on the same session. The scientific worker and analysis remain unchanged. The local collector continued checking usage throughout; no evaluation was restarted or modified.

## Recovery of the missing LoRA evaluation

The first VM for this run terminated at 2026-10-19 19:53:29 UTC, as recorded by the session log. Full FT seed 33 was complete and retained; LoRA's durable snapshot contained complete training, ARC/emotion and 120/500 math responses, without an exported checkpoint. Archive all of that incomplete LoRA attempt, reconstruct LoRA seed 33 with the unchanged worker and regenerate its entire evaluation from one set of weights. Compare its saved training losses against the archived 128-step history. This avoids mixing predictions across reconstructed weights. The replacement's cumulative budget includes the first allocation and provisioning, excludes the unallocated gap, and keeps the same 6-CU hard cap. Neither seeds 11/22 nor the completed full-FT arm is rerun.

Checkpoint protection: the replacement's exact final LoRA adapter/optimizer checkpoint was downloaded before evaluation finished (the checkpoint backup record in results/ records its size and SHA-256). It is ignored by git to avoid committing model weights. All 128 reconstructed training losses match the archived attempt exactly; all active replacement evaluation rows are regenerated, regardless of that audit. The surviving full-FT seed-33 predictions remain from the first allocation.

Reproduce the saved result locally with `bash scripts/finish_three_seed.sh`; it runs audits, the unchanged analysis and sensitivity, and publication generation. No GPU session is needed for these saved-data steps. Historical copied orchestration scripts are retained for provenance and must not be launched for this experiment.

## Completed result

All three pairs complete. Overall INCONCLUSIVE; H1 +1.93 [-1.13, +5.00] pp (INCONCLUSIVE); H2 +4.16 [+1.30, +7.16] pp (INCONCLUSIVE); H3 -1.11 [-3.67, +1.22] pp (INCONCLUSIVE). Capped-as-wrong gap +0.20 [-3.07, +3.33] pp, exploratory. See writeup.md for the full report.

Timing: estimated 150 minutes vs actual 178.2 minutes; NVIDIA L4; 2.238 CU (conservative allocation-time estimate).

## Exploratory scoring follow-up

[Scoring audit](scoring-audit/README.md) reproduces the saved math decisions,
compares four extraction/completion policies and separates lost baseline
successes from repaired failures. Accepting capped responses contributes
1.73 points (95% paired bootstrap CI 0.80 to 2.80) to the observed 1.93-point
LoRA advantage. These are new analyses of existing outputs, not new training
runs or a replacement for the registered inconclusive result.

[Seed robustness](seed-robustness/README.md) checks individual seeds and every
leave-one-out pair. The cap-credit contribution is positive in all observed
seeds, but the exact seed-level two-sided sign-flip p-value is 0.25. Conditional
question-bootstrap intervals must not be interpreted as strong evidence about
future training runs.
