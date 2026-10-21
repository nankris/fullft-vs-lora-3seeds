"""Publication prose for an incomplete confirmation; called by finalize_incomplete.py."""
trunc=json.loads((O/'truncation_sensitivity.json').read_text())
blog=f'''# Full fine-tuning trailed LoRA by {abs(head):.1f} math points in two completed runs

The dramatic collapse from an earlier test did not repeat, but a missing third seed keeps the verdict open.

“LoRA forgets less than full fine-tuning.” That finding in [LoRA vs Full Fine-tuning: An Illusion of Equivalence](https://www.microsoft.com/en-us/research/publication/lora-vs-full-fine-tuning-an-illusion-of-equivalence/) offers an appealing bargain: adapt a general model to a narrow job while preserving more of its existing skills.

For an engineer building an assistant, the difference matters. You might train on support tickets and still expect the assistant to calculate a refund. A model that learns ticket categories but stops answering arithmetic questions has created a new operational problem.

My previous experiment seemed to show exactly that. Full fine-tuning dropped from 90.5% to zero on math. Then I opened the responses: every answer was a classification letter. That was a real failure, but it did not tell me whether the model had lost its mathematical knowledge.

This follow-up produced a much smaller observed difference. **Full fine-tuning scored {abs(head):.2f} percentage points {('below' if head>=0 else 'above')} LoRA on GSM8K across two completed training pairs.** The exploratory 95% confidence interval for extra full-FT loss was {s['H1']['ci'][0]:+.2f} to {s['H1']['ci'][1]:+.2f} points.

The verdict is **INCONCLUSIVE**. I registered three paired seeds and completed only two before the compute stop. The numbers are useful observations, but I will not turn a partial run into a successful confirmation.

## What I tested

The earlier tests used Qwen3-4B and news classification. This time the pilot used Qwen/Qwen3-0.6B, and the fresh confirmatory model was Qwen/Qwen3-1.7B. The new adaptation task was emotion classification from the public Hugging Face `dair-ai/emotion` dataset.

Given a text, the model identified sadness, joy, love, anger, fear or surprise. Training answers named the emotion in a sentence. This reduced the direct pressure to reply to unrelated questions with a single classification letter, although it could not guarantee good formatting elsewhere.

Each training run used 1,024 examples, 128 optimizer updates and an effective batch of eight. Full fine-tuning updated every weight. LoRA used rank 16, alpha 32, zero dropout and adapters on all eligible linear layers. Both used Adafactor, FP32 stored trainable parameters and bf16 autocast, without quantization.

The pilot swept two learning rates per method and selected each recipe using accuracy on 192 emotion validation texts. It chose 1e-5 for full FT and 2e-4 for LoRA. The pilot also measured 64 math and 100 ARC-Easy questions. These pilot items were kept out of confirmation.

The confirmatory evaluation used 500 fresh GSM8K test problems, 400 ARC-Easy questions and 600 emotion test texts. The math sample excluded the earlier experiments' questions. I checked emotion texts for duplicates across pilot and confirmation, rather than trusting split names alone.

All GPU work ran on NVIDIA L4. Seeds 11 and 22 completed for both methods. Seed 33 is excluded from pooled comparisons because its paired evaluation did not finish. Raw partial outputs remain saved; they are not silently counted as wrong or mixed into a complete pair.

![Pilot and confirmatory pipeline](figures/diagram.png)

The pilot chooses the recipes before the fresh-model test. The diagram shows the planned three-seed comparison; the reported pooled results contain two complete pairs, not the whole plan.

## A small observed gap, with substantial uncertainty

The shared baseline scored {acc('base','gsm'):.2f}% on math. Full FT averaged {acc('full','gsm'):.2f}% and LoRA {acc('lora','gsm'):.2f}%. Both adapted models scored below the baseline in these completed runs.

The second general benchmark gave a different picture. ARC-Easy accuracy was {acc('base','arc'):.2f}% before training, {acc('full','arc'):.2f}% after full FT and {acc('lora','arc'):.2f}% after LoRA. Forgetting cannot be summarized safely from one benchmark alone.

Emotion accuracy rose from {acc('base','emotion'):.2f}% to {acc('full','emotion'):.2f}% for full FT and {acc('lora','emotion'):.2f}% for LoRA. Both recipes improved their intended task substantially under restricted label scoring.

![Accuracy on math, reasoning and the target task](figures/accuracy.png)

This puts the target gain beside the general-skill scores. It also shows why the headline is a difference between methods, rather than a claim that either method preserved everything.

The intervals come from 10,000 bootstrap resamples of paired seeds and shared benchmark items. Sharing each question draw across seeds preserves the fact that the same difficult item can trip up multiple models. With two training pairs, the interval still has a severe limit: it cannot represent training outcomes we never observed.

## The format check changes the comparison

For math, the answer extractor looks first for a boxed answer, then an explicit answer marker, then the last number. It normalizes commas and compares exact numeric values. Every generated response and output-token count is saved.

I separately logged empty replies, letter-only replies, missing numbers and responses that reached the 384-token generation cap. A capped answer is flagged even if its final number happens to match the expected answer.

Across the completed pairs, full FT's format-failure rate was {format_rate['full']:.2f}%, versus {format_rate['lora']:.2f}% for LoRA. The raw all-item accuracy remains the application-level metric. A user still experiences a failed response even when the cause is formatting or an insufficient generation budget.

The format-controlled comparison keeps only question-and-seed pairs where both methods produced usable responses. It retained {s['valid_math_per_seed'][0]} and {s['valid_math_per_seed'][1]} of the 500 questions. On that subset, extra full-FT math loss was {stat(s['H2'])} points.

![Math gap before and after the format filter](figures/forgetting_gap.png)

The primary, filtered and post-hoc capped-as-wrong estimates differ. The filtered comparison describes a different set of outputs; it cannot prove that the remaining difference is erased knowledge.

Every recorded format failure in these completed runs was a response hitting the token cap; neither method returned empty or letter-only math answers. LoRA hit the cap more often. Removing such outputs can therefore favor LoRA on the remaining subset. The filter can preferentially remove harder questions. The numeric fallback can also accept an intermediate number. Saving responses lets someone audit those choices instead of taking the aggregate score on trust.

A post-hoc check counted every capped response as wrong, including numeric matches. Full FT then scored {trunc['arms']['full']['accuracy']:.2f}% and LoRA {trunc['arms']['lora']['accuracy']:.2f}%. The point estimate reversed: full FT led by {abs(trunc['extra_full_loss']['estimate']):.2f} points, with an extra-loss interval of {trunc['extra_full_loss']['ci'][0]:+.2f} to {trunc['extra_full_loss']['ci'][1]:+.2f}.

That does not replace the registered score. It shows that the small primary advantage depends on accepting 19 capped LoRA responses whose extracted numbers matched. None of full FT's capped responses matched. A longer generation budget could change the comparison.

## What surprised me and what I got wrong

The original prediction was at least 20 extra points of math loss from full FT. The pilot-selected recipes differed by only two correct answers out of 64, or 3.125 points. A mapping committed before the pilot converted that estimate into the confirmatory margin, bounded between zero and 20.

That is a noisy prediction. Lowering it before confirmation did not make it established, and the incomplete confirmation cannot rescue the original 20-point claim. The observed direction also remains uncertain in the all-item exploratory interval.

The pilot's learning-rate sensitivity was striking. Full FT at 5e-5 gave empty replies on all 64 pilot math problems and reached 76.04% on emotion validation. At 1e-5, it reached 50.00% on math and 84.90% on emotion validation. The target-only selection rule chose the lower rate without consulting confirmatory outcomes.

That does not prove learning rate explains every difference from the earlier experiment. Model size, task and training precision changed too. It does show why a poor full-FT recipe should not become a general statement about the method.

![Learning-rate pilot](figures/pilot_learning_rates.png)

The pilot's high-rate collapse stays visible. It was rejected by the registered target-validation rule, rather than promoted into the main comparison because it made the forgetting story look stronger.

I also predicted comparable target-task gains, within three points. The exploratory full-FT-minus-LoRA gain difference was {stat(s['H3'])} points. That interval does not establish equivalence, and the missing seed leaves the registered test unresolved.

## What I would do in production

1. Keep a general-skill test set before adaptation, together with the generated responses. A score alone will not explain whether the assistant started emitting labels, ran out of tokens or made arithmetic errors.

2. Tune each method on held-out target data under a matched update budget. This two-rate pilot is a starting point, not an exhaustive search or a guarantee that a rate transfers between model sizes.

3. Set an acceptable target-task difference before comparing retention. Here, three extra errors per hundred emotion classifications was the limit for calling the gains similar.

4. Track format failures and truncation separately from accuracy. Preserve the all-item score, and label results on successfully formatted answers as conditional.

## What this leaves open

This is one short classification adaptation, one confirmatory model size and one adapter rank. Emotion and ARC use restricted next-token scoring, so gains can include label calibration. Math uses greedy generation with thinking disabled and a fixed answer budget.

Three Colab VMs were terminated during the work. A fourth recovered the same protocol, but the cumulative compute allowance ran out before a complete third pair. Lost work counts toward the budget. The stop protects the budget; it does not weaken the original evidence requirement.

{timing}

I did not measure the source paper's weight geometry or its proposed forgetting mechanism. The defensible result is a small observed math gap in two completed pairs, a meaningful formatting caveat, and an unfinished confirmation.

Code: <repo link placeholder>
'''
(R/'blog.md').write_text(blog)
assert 1200<=len(blog.split())<=1700,len(blog.split())
assert '\u2014' not in blog
print('Blog word count',len(blog.split()))
