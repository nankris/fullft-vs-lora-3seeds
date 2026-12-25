# Follow-up plan: answer extraction and measured retention

## 2026-10-24 — frozen before new scoring

Existing aggregate results and a few example outputs have been read. These are
exploratory follow-ups on existing generations, not fresh confirmation or new
training. Preserve the registered analysis and all source results unchanged.

### CPU: factorial scoring ablation
Hypothesis: accepting numeric matches in unfinished responses accounts for much
of the measured LoRA advantage. Independently switch (a) last-number fallback
on/off and (b) acceptance of capped outputs on/off. The explicit-only parser
keeps the original boxed and answer-marker branches exactly; absent markers
score incorrect. All four policies use all 500 items and all three paired seeds.
Primary follow-up contrast: registered gap minus capped-as-wrong gap. Call the
scoring contribution positive only if its paired bootstrap 95% CI excludes zero.
Call it a majority of the observed gap descriptively if its point estimate is
more than half the original positive gap; this is not a causal knowledge claim.
Report explicit-only policies regardless of direction. Save row-level decisions,
parser branch, all changed responses, source hashes and bootstrap draws.

### CPU: baseline-defined difficulty and transition ablation
Hypothesis: aggregate accuracy conceals both lost baseline successes and repaired
baseline failures. Split items by the unchanged base model's correctness and cap
status, determined before adaptation. Report each method's wrong-after-correct
and correct-after-wrong counts, and the paired gap on baseline-uncapped items.
Use the original parser for this analysis. Do not select items using adapted
model behavior. A subgroup gap is directional only if its nominal 95% CI excludes
zero; no subgroup replaces the full-sample verdict. Report all four strata.

### Sample, precision, compute and headline rules
Use every saved baseline and adapted GSM8K response: 3,500 outputs, 500 unique
questions, three training seed pairs. Pilot the first 10 items per arm with 100
bootstrap draws for timing; full analysis uses 10,000 draws, RNG 73219, paired
seed sampling and shared item draws. Resample the contrast jointly. For subsets,
resample within the prespecified subset. Existing gap CI spans roughly six
points; this sample cannot certify a two-point method equivalence. At worst a
bounded paired item difference has SE 1/sqrt(500), or 4.47 points, before seed
uncertainty. Sparse strata will be descriptive, not powered confirmations.
No sample-size shopping or extra seeds. Estimate under five CPU minutes and
300 MB RAM per run; two threads. No model inference or GPU work is necessary
for these measurement questions. A causal claim about higher decoding budgets
or fair learning-rate tuning would require separate training/generation and is
outside the headline. Remove the unverifiable historical collapse hook.
