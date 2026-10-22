# Three seeds did not rescue my dramatic LoRA forgetting result

*A 90.5-point math collapse started this investigation. The completed comparison tells a much smaller, messier story.*

The claim I wanted to test was straightforward: LoRA preserves general ability better than full fine-tuning. That matters if you're adapting a general assistant to classify support tickets, label documents, or recognize sentiment. A better specialist isn't much use if it stops answering everything else.

The source was [LoRA vs Full Fine-tuning: An Illusion of Equivalence](https://www.microsoft.com/en-us/research/publication/lora-vs-full-fine-tuning-an-illusion-of-equivalence/). Its authors write, “LoRA forgets less than full fine-tuning.” Their paper investigates weight structure and forgetting. My experiments test observable task behavior under a much smaller adaptation recipe. They don't reproduce the paper's mechanism experiments.

I expected a large difference. My first result appeared to deliver one. Then I read what the model had actually said.

## The result that was too clean

The first experiment in this series reported, in its own words: “Full fine-tuning cost 90.5 points of math; attention-only LoRA cost 0.5.” The Qwen3-4B baseline scored 90.5% on GSM8K, and the full fine-tuned model scored 0.0%. Attention LoRA scored 90.0%; all-linear LoRA scored 90.5%.

If you only saw that table, you could reasonably conclude that full fine-tuning had destroyed mathematical ability. I nearly wrote that story.

But all 200 full-FT math responses were single classification letters. Every question received an A, B, C, or D. The model had learned a news-classification response habit and kept using it when asked to solve arithmetic. There wasn't a mathematical attempt to inspect.

That was a severe behavior failure. Calling it erased knowledge would have gone further than the evidence. The benchmark's zero conflated answering in the wrong format with answering the math incorrectly.

A follow-up examined LoRA adapter placement and still couldn't reliably separate attention-only from all-linear adapters. Its reported coverage difference was “-0.69, 95% CI -1.49 to +0.16.” That made me more suspicious of turning one dramatic comparison into a general ranking.

## The fix, and the unfinished run

In the next run, the two-seed run, I moved to emotion classification and changed the training response to a sentence naming the emotion. I used a fresh model size and fresh evaluation items relative to the earlier runs. I also tracked empty answers, single letters, missing numbers and token-cap hits separately.

A small pilot selected each method's learning rate using target-task validation accuracy. Full FT used 1e-5; LoRA used 2e-4. A rule fixed before that pilot mapped its selected math gap to the confirmatory margin: 3.125 percentage points. The original 20-point expectation remained separately testable. It didn't quietly become the smaller prediction.

The pilot also supplied a warning. Full FT at the higher candidate learning rate produced empty math answers on all 64 pilot questions. That recipe lost the target-validation selection and wasn't used for confirmation. Choosing it anyway would have manufactured a more dramatic forgetting result.

But the two-seed run ran out of its compute allowance before the third paired seed finished. Its two completed pairs reported “+1.50 [-2.00, +4.90] pp” of extra full-FT math loss. Counting capped answers as incorrect instead gave “-0.40 [-4.00, +3.00] pp.” Even the point estimate changed direction.

Those were exploratory results. A promising conditional interval couldn't substitute for the registered third seed. This experiment finishes that exact plan.

## What I tested

The confirmatory model was Qwen/Qwen3-1.7B, pinned to the same checkpoint revision as the two-seed run. Both methods trained on the same 1,024 public Hugging Face emotion texts for 128 optimizer updates. Full FT updated all 1.72 billion parameters. LoRA used rank-16 adapters on all linear layers, about 17.4 million trainable parameters.

Both used Adafactor, an effective batch of eight, a 192-token training limit, FP32 trainable weights and bf16 autocast. Neither used quantization. These details were copied, along with the worker and parser, rather than reconstructed from memory.

Each model faced the same 500 GSM8K math questions, 400 ARC-Easy questions and 600 emotion test texts. The three paired training seeds were 11, 22 and 33. I reused the two-seed run's baseline and first two pairs, then trained both seed-33 arms on an NVIDIA L4. This completes an existing confirmation; it isn't a fresh independent replication of its first two seeds.

A runtime loss interrupted the final seed's durable evaluation. I retained the completed full-FT arm and reconstructed LoRA with the unchanged recipe. All 128 training losses and the 120 archived math responses matched exactly. I regenerated the entire LoRA evaluation from the recovered model and backed up its exact adapter checkpoint. Both allocations count toward this experiment's compute.

The confirmatory items were disjoint from the pilot, and the math questions excluded those used in my first two experiments. They remain the two-seed run's items. Choosing new questions after seeing those results would have changed the registered test.

![The unchanged protocol and completed third seed](figures/diagram.png)

The diagram shows what was reused and what was newly computed. Every arm reaches the same evaluation and the same three registered decisions.

Math answers used greedy decoding, thinking disabled and a 384-token cap. The unchanged parser looked for boxed answers, then answer markers, then the last number. Emotion and ARC used restricted label scores. Those classification scores measure label selection, not open-ended instruction following.

## The completed answer

**The headline number is +1.93 percentage points of extra math loss from full FT versus LoRA.** Its 95% paired bootstrap interval is -1.13 to +5.00 points. Positive numbers favor LoRA.

Full FT averaged 74.00% math accuracy; LoRA averaged 75.93%, against the shared 80.00% baseline. Both methods lost measured math performance after emotion adaptation. The question is how much their losses differ, not whether either model remained untouched.

![Accuracy and paired changes across tasks](figures/table.png)

This table reports all three seeds, with uncertainty on changes from baseline. The repeated seeds use the same questions, so this isn't a test on 1,500 independent math problems.

The original decision had three parts. H1 required extra full-FT math loss above 3.125 points. H2 required the same margin on questions where both paired responses passed the format checks. H3 required emotion gains to be within three points of each other.

The completed outcomes are H1 INCONCLUSIVE, H2 INCONCLUSIVE and H3 INCONCLUSIVE. The preset combined verdict is **INCONCLUSIVE**. A joint verdict doesn't establish a universal method ranking. It applies to these conditions and these margins.

![All-item and format-controlled math comparisons](figures/forgetting_gap.png)

The format-controlled estimate is +4.16 points, with a 95% interval of +1.30 to +7.16. This is conditional on post-training behavior: removing failures can change which questions remain, so it doesn't isolate hidden mathematical knowledge.

Emotion accuracy reached 78.72% for full FT and 79.83% for LoRA, from a 47.00% baseline. Their gain difference was -1.11 points, with interval -3.67 to +1.22. Similar point estimates alone don't establish the registered equivalence requirement.

![Training seeds and math response failures](figures/seed_and_format.png)

Across the three seeds, full FT hit the generation cap on 53 of 1,500 responses; LoRA did so on 151. Neither arm produced empty, single-letter or number-free math answers. Three runs expose some variation, but they don't establish the frequency of rare failures.

## What surprised me, and what I got wrong

The 90.5-point collapse made my initial expectation far too confident. The original 20-point math prediction receives **DISPROVEN** under its own rule in the completed test. I can't keep the dramatic expectation while reporting only the smaller pilot-selected margin.

The second surprise was how much the token cap mattered. If every capped response is scored incorrect, full FT reaches 73.93% and LoRA 74.13%. Their gap becomes +0.20 points, with interval -3.07 to +3.33.

That sensitivity is exploratory. It doesn't replace the original parser or registered verdict. It shows why a numeric match inside unfinished reasoning deserves attention. A last-number fallback can sometimes reward an intermediate quantity that happens to equal the gold answer.

Nor can I claim that changing response format alone fixed the first result. The model size, downstream task, rates and weight precision also changed. This series identified a flaw in the earlier interpretation, then tested a more careful operational claim. It didn't perform a one-variable causal diagnosis.

## What I would do in production

1. **Audit raw failures before naming them.** Sample actual outputs behind every large benchmark drop. Keep format compliance and task correctness as separate measurements.

2. **Freeze the whole evaluation contract.** Save question IDs, prompts, parser code, decoding settings and token budgets. An accuracy number without those choices is difficult to reproduce or compare.

3. **Check truncation explicitly.** Report cap-hit rates and rerun scoring with capped answers treated as failures. If the recommendation changes, investigate a larger generation budget before choosing a method.

4. **Require target gains and retention together.** A method that barely adapts can appear to forget less. Predeclare how close target-task performance must be, and retain the possibility that the comparison remains unresolved.

5. **Budget for paired seeds before training.** Run both methods with matched seeds and preserve checkpoints and predictions incrementally. Missing the final pair makes a registered test incomplete, even when the partial results look publishable.

## What this still doesn't settle

This is one small model, one narrow task, one adapter rank and a short training schedule. Learning rates transferred from a 0.6B pilot. Three seeds give limited precision, and the bootstrap can't discover outcomes absent from those runs. Its nominal intervals also don't include a multiple-testing correction.

ARC and emotion label scoring can reflect calibration. The valid-format comparison selects a subset after adaptation. No internal knowledge probe or weight-geometry intervention was performed. These limits matter when translating benchmark behavior into claims about forgetting.

Timing: estimated 150 minutes versus actual 178.2 minutes; NVIDIA L4; 2.238 CU for this completion. Historical experiments' compute is separate.

My practical lesson is to inspect what the scorer rewarded before deciding what the model forgot.

Code and data: [github.com/nankris/fullft-vs-lora-3seeds](https://github.com/nankris/fullft-vs-lora-3seeds)

## Screenshots
![1_summary_json](figures/screenshots/1_summary_json.png)
![2_timing](figures/screenshots/2_timing.png)
![3_usage_before](figures/screenshots/3_usage_before.png)
![4_sessions_final](figures/screenshots/4_sessions_final.png)
