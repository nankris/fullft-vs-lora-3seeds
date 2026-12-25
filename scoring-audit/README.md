# How answer extraction changes the measured retention gap

Two exploratory CPU experiments use saved generations without changing model
weights or earlier results. The frozen rules are in [frozen-plan.md](frozen-plan.md).

Run from the repository root:

```bash
python scoring-audit/analyze.py --pilot
python scoring-audit/analyze.py
```

Dependencies: Python, NumPy. No model downloads, inference or GPU required.
The first command checks timing on ten items per arm; it is not evidence for the
article. The second scores all 500 unique questions across three paired seeds
and the shared baseline. Outputs live in separate `pilot/` and `results/` folders.

`results/row_scores.jsonl` records all 3,500 row-level scoring decisions.
`affected_outputs.jsonl` includes the original text for every correct response
that loses credit under either scoring restriction. Original generations remain
in `../results/confirm_*_gsm.jsonl`; their SHA-256 hashes are in `summary.json`.
The extractor is reproduced without importing the GPU worker; exact agreement
with every saved prediction and correctness flag is asserted before analysis.

`bootstrap_draws.npz` contains the complete draws. Within each draw, paired seed
indices and shared question indices are used for all policies, allowing a paired
CI for the policy contrast. Baseline strata are resampled within each stratum.
Intervals are nominal exploratory percentile intervals; three seeds are weak
support for generalizing to future training runs. The explicit-only policy is a
format requirement, not a gold-standard correctness adjudication. The cap flag
is the saved worker flag; complete answers at the cap can still lose credit.

The transition counts are descriptive. They separate lost baseline successes
from repaired baseline failures, rather than interpreting net accuracy as a
count of erased skills. Baseline-defined strata avoid selecting on adapted
outputs, but do not identify a causal mechanism or solve benchmark contamination.

## Results

The original gap is +1.93 points (95% CI -1.13 to +5.00). Counting capped
responses as wrong yields +0.20 (-3.00 to +3.40). Their paired difference is
+1.73 (+0.80 to +2.80), satisfying the frozen directional rule and accounting
for 89.7% of the observed point estimate. This ratio has no reported CI and
must not be interpreted as a fraction of latent forgetting explained.
Explicit-only scoring yields -4.13 (-15.40 to +5.07); combining restrictions
yields -4.33 (-15.60 to +4.80). Neither supports a directional ranking.

Full FT loses 193 baseline-correct responses and repairs 103 baseline failures;
LoRA loses 159 and repairs 98, pooled across three seeds. The baseline-uncapped
subset (448 questions) favors LoRA by 3.20 points (0.22 to 6.25), nominally.
All four correctness/cap strata, including sparse groups, remain in the summary.

Full analysis: 2.91 seconds, peak RSS 49.9 MiB; pilot: 0.047 seconds, 38.7 MiB.
Both ran with a two-thread limit. The historical capped-as-wrong interval differs
slightly because this analysis uses new shared draws to estimate the paired
policy contrast; point estimates agree. The original files remain unchanged.

Run `python scoring-audit/render.py` with NumPy, Matplotlib and the shared
`table2png` renderer available to reproduce the figure CSVs and PNGs. All three
PNGs were visually inspected for legibility and clipping.
