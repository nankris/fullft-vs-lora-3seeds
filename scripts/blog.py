"""Build a publication draft using only saved numerical results."""
import pathlib,json,re
R=pathlib.Path(__file__).resolve().parents[1];O=R/'results'
s=json.load(open(O/'summary.json'));c=json.load(open(O/'confirm_config.json'));t=json.load(open(O/'timing.json'));a=json.load(open(O/'compute_accounting.json'))
def stat(d):
 if d['estimate'] is None:return 'undefined because at least one seed had no common valid-format math items'
 return f"{d['estimate']:+.2f} percentage points, with a 95% interval from {d['ci'][0]:+.2f} to {d['ci'][1]:+.2f}"
def acc(m,k):return s['base'][k]['accuracy'] if m=='base' else s['arms'][m][k]['accuracy']['estimate']
head=s['H1']['estimate'];direction='lower' if head>=0 else 'higher'
ff=sum(s['format'][f'full_s{x}']['format_failure'] for x in [11,22,33])/15
lf=sum(s['format'][f'lora_s{x}']['format_failure'] for x in [11,22,33])/15
outcome=('The fresh-model comparison reversed the expected direction, favoring full fine-tuning.' if s['H1']['ci'][1]<0 else 'The fresh-model comparison favored LoRA, with uncertainty excluding zero.' if s['H1']['ci'][0]>0 else 'The fresh-model comparison did not resolve the direction of the math gap.')
orig='The upper end of the math-gap interval was below the original 20-point prediction.' if s['H1']['ci'][1]<20 else 'The math-gap interval should also be read against the original 20-point prediction, rather than only the pilot-selected threshold.'
text=f'''# Full fine-tuning scored {abs(head):.2f} math points {direction} than LoRA

A fresh model, three training seeds, and a separate check for answers that stopped looking like math.

“LoRA forgets less than full fine-tuning.” That claim appears in [LoRA vs Full Fine-tuning: An Illusion of Equivalence](https://www.microsoft.com/en-us/research/publication/lora-vs-full-fine-tuning-an-illusion-of-equivalence/). For an engineer adapting a general assistant to a narrow job, it suggests a useful bargain: update fewer parameters and keep more of the skills you already paid for.

But the bargain has two conditions. The adapted models need to learn the new job comparably well. And a lower benchmark score needs to survive a check that the model is still answering the question in the expected format.

My headline result: **full fine-tuning's extra math loss was {stat(s['H1'])}.** Negative values favor full fine-tuning. The overall registered verdict was **{s['verdict']}**. That verdict combines retention, response validity and target-task equivalence; it isn't a universal judgment about either training method.

## Why I ran this again

My first experiment in this series looked dramatic. After adapting Qwen3-4B to news classification, full fine-tuning went from 90.5% to zero on its 200 math questions. LoRA barely moved.

Then I opened the responses. Full fine-tuning had answered every math question with a classification letter. A model saying “B” instead of solving a word problem has failed the application. That observation alone cannot tell us how much mathematical knowledge its weights have lost.

The next experiment compared two ways of placing LoRA adapters. Its interval still crossed zero. Neither experiment established the clean, large full-FT-versus-LoRA forgetting claim I wanted to test here.

This time I changed the model and adaptation task, tuned learning rates in a separate pilot, repeated training three times, and made answer-format failure its own recorded outcome. I also kept the old evaluation questions out of the new math sample.

## What I tested

The pilot used Qwen/Qwen3-0.6B. The confirmatory model was Qwen/Qwen3-1.7B, rather than the Qwen3-4B used before. Both are instruction-capable Qwen3 checkpoints; thinking was disabled for evaluation. Everything ran on NVIDIA L4 GPUs. Two VMs were pruned. The baseline was restored and the interrupted adapted model was reconstructed on a third L4, with its complete evaluation regenerated and lost work included in compute accounting.

The new task was emotion classification using the public Hugging Face `dair-ai/emotion` dataset. Given a text, the model had to identify sadness, joy, love, anger, fear or surprise. Training responses named the emotion in a sentence, reducing the direct pressure to answer every unrelated question with a single classification letter.

Each run trained on 1,024 examples for 128 optimizer steps, with effective batch size eight. Full fine-tuning updated all weights. LoRA used rank 16, alpha 32 and adapters on all eligible linear layers. Both used Adafactor and FP32 stored trainable parameters with bf16 autocast, avoiding the earlier mismatch between low-precision full-model updates and FP32 adapter updates.

The pilot swept two learning rates per method. It selected full FT at {c['full_lr']:g} and LoRA at {c['lora_lr']:g}, using emotion validation accuracy on 192 items. The pilot also evaluated 64 math and 100 ARC-Easy questions. None of those evaluation items entered confirmation, and the emotion texts were checked for exact duplicates across stages.

Confirmation used paired seeds 11, 22 and 33. Every model saw the same 500 fresh GSM8K math items, 400 ARC-Easy questions and 600 emotion test texts. ARC-Easy supplied a second general benchmark. Emotion measured whether either method actually improved its intended job.

![Experiment pipeline](figures/diagram.png)

The pilot selects recipes before the fresh-model comparison. Both training methods then meet the same evaluation questions, so differences aren't caused by one arm getting an easier test.

## The results, with the denominator visible

Baseline math accuracy was {acc('base','gsm'):.2f}%. After adaptation it was {acc('full','gsm'):.2f}% for full FT and {acc('lora','gsm'):.2f}% for LoRA, averaged over three seeds.

On ARC-Easy, the corresponding scores were {acc('base','arc'):.2f}%, {acc('full','arc'):.2f}% and {acc('lora','arc'):.2f}%. On the emotion task they were {acc('base','emotion'):.2f}%, {acc('full','emotion'):.2f}% and {acc('lora','emotion'):.2f}%.

![Accuracy across the three tasks](figures/accuracy.png)

This figure puts adaptation and retention next to each other. A favorable general-skill score is harder to interpret as a training advantage if the method barely changes its target-task performance.

The first registered test asked whether full FT's extra math loss exceeded a pilot-selected margin of {c['margin_pp']:.4f} points. Its verdict was {s['H1']['verdict']}. {orig}

For uncertainty, I used 10,000 bootstrap draws that resample paired training seeds and benchmark questions. Each question draw is shared across the selected seeds, preserving the fact that the same difficult questions can trip up multiple models. Three seeds still provide a thin estimate of training variability.

## Did the model forget, or stop producing usable answers?

The math parser first looks for a boxed answer, then an explicit answer marker, then the last number. It normalizes commas and compares exact numeric values. Every response stays in the raw files, along with its generated-token count.

I separately flagged missing numbers, empty responses, single-letter responses and answers hitting the 384-token generation cap. A capped response counts as a format failure even if its last number happens to match the gold answer. Overall format-failure rates were {ff:.2f}% for full FT and {lf:.2f}% for LoRA across the three runs.

The second hypothesis repeats the comparison only where both methods produce valid-format responses for the same question and seed. That estimate was {stat(s['H2'])}; verdict {s['H2']['verdict']}. The common subsets contained {', '.join(map(str,s['valid_math_per_seed']))} questions out of 500 for the three paired seeds.

![Math retention with the format control](figures/forgetting_gap.png)

The two rows distinguish the application-level score from the comparison on common valid outputs. The latter helps identify a formatting explanation, while changing the population of questions being measured.

This is still a behavioral experiment. Correctly formatted wrong arithmetic doesn't prove erased knowledge, and excluding malformed answers doesn't recover the counterfactual answer the model would have given with perfect formatting.

## What surprised me and what I got wrong

The original prediction was a gap of at least 20 points. The selected pilot recipes produced a gap of {c['pilot_gap_pp']:.4f} points. A mapping committed before that pilot converted this to a confirmatory threshold of {c['margin_pp']:.4f}: the pilot gap, bounded between zero and 20.

The selected pilot gap was only two extra correct answers out of 64 for LoRA. That is a noisy basis for a numerical prediction, and 500 confirmatory questions with three seeds can still leave a three-point difference unresolved.

{outcome} The smaller registered hypothesis was {s['H1']['verdict'].lower()}; lowering the threshold did not guarantee success. Either way, evidence for three points would not rescue a 20-point prediction. The original claim and its smaller follow-up remain separate.

The pilot also supplied a concrete warning about learning rates. Full FT at 5e-5 returned empty answers on all 64 pilot math questions and scored 76.04% on emotion validation. At 1e-5 it scored 50.00% on math and 84.90% on emotion. The registered selection rule therefore favored the lower rate using target performance alone. The failed high-rate recipe stays in the pilot files, but it is not the confirmatory full-FT arm.

The third hypothesis required target-task gains to differ by at most three points. Full FT minus LoRA emotion gain was {stat(s['H3'])}; verdict {s['H3']['verdict']}. When this equivalence test fails or remains unresolved, I can't describe retention as coming at the same adaptation benefit.

![Pilot learning rates](figures/pilot_learning_rates.png)

This exploratory figure shows why the high-rate full-FT collapse did not become the main result. The target validation score selected the lower full-FT rate before the fresh-model test.

## What I would do in production

1. Save a general-skill evaluation set before adaptation. Keep both final scores and the actual generated responses, so a formatting regression can't masquerade as a complete explanation of forgetting.

2. Tune each method on held-out target data under the same update budget. A shared learning rate is convenient, but it doesn't guarantee comparable adaptation. This pilot was deliberately small and shouldn't be mistaken for exhaustive tuning.

3. Compare retention together with target-task improvement. Set an acceptable difference in business terms before training. Here, three extra errors per hundred emotion classifications was the equivalence limit.

4. Monitor parse failures and truncation as separate operational metrics. Retain the all-item accuracy for the real application cost, and label any analysis on successful outputs as conditional.

## Limits worth keeping attached

This is one short adaptation task, one confirmatory model size and one LoRA rank. It doesn't cover long domain pretraining, sequential adaptations or every optimizer. The two-rate pilot can select a noisy recipe, and a learning rate selected on 0.6B needn't transfer optimally to 1.7B.

Emotion and ARC scores use restricted next-token label scoring. They test class selection rather than unconstrained response quality. Math uses greedy generation with a fixed cap; a longer answer budget could change results. The fallback numeric parser can still accept an intermediate number.

The source paper studies weight geometry and forgetting on broader distributions. I didn't measure its proposed mechanism. This experiment tests a practical behavioral prediction inspired by it, under a smaller and explicitly bounded recipe.

Timing: estimated 210 minutes versus actual {t['actual_minutes']:.1f}; NVIDIA L4; {a['allocated_CU_estimate']:.3f} CU estimated from allocation time. Shared account balance changes aren't this experiment's bill.

The useful result is the measured tradeoff with its failed predictions and formatting caveat still attached.

Code: <repo link placeholder>
'''
(R/'blog.md').write_text(text)
words=len(re.findall(r"\S+",text));print('blog words:',words)
assert 1200<=words<=1700,words
assert '\u2014' not in text
