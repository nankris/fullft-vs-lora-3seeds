# Does one seed drive the scoring contribution?

This exploratory extension uses the existing 500 shared questions and three
trained seed pairs. It adds no training or generations. The dated rule is in
[frozen-plan.md](frozen-plan.md). Earlier scoring results remain unchanged.

From the repository root, in a fresh copy without this folder's generated
`pilot/` and `results/` directories:

```bash
OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 TOKENIZERS_PARALLELISM=false \
python seed-robustness/analyze.py --pilot
OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 TOKENIZERS_PARALLELISM=false \
python seed-robustness/analyze.py
python seed-robustness/render.py
```

Python and NumPy suffice. The analysis refuses to overwrite existing output
folders. `results/paired_rows.jsonl` saves all 1,500 paired item contributions;
`summary.json` includes the input hash, every interval and exact sign-flip null;
`bootstrap_draws.npz` saves all 10,000 draws per subset and contrast.
The original text remains in the source result files indexed by arm and item.

The cap-credit contribution is 2.00, 1.80 and 1.40 percentage points for seeds
11, 22 and 33. Leaving out one seed gives 1.60, 1.70 and 1.90 points. Every
nominal question-bootstrap interval excludes zero, satisfying the frozen
observed-seed consistency rule. These intervals hold retained trained models
fixed and do not describe future training variability. They are unadjusted
exploratory checks, not six independent replications.

The exact two-sided paired seed sign-flip p-value is 0.25, the smallest possible
with three nonzero pairs. It assumes independent symmetric seed contrasts while
holding the question set fixed. Thus consistency in these observed seeds is not
population-level significance. Shared questions cannot supply additional seeds.

Pilot: 10 questions per seed, 100 draws, 0.073 seconds, 40.5 MiB peak RSS.
Full: 500 questions per seed, 10,000 draws, 0.731 seconds, 48.4 MiB peak RSS.
Two threads, CPU only. The figure is `figures/seed_robustness.png`; its CSV is
`results/seed_table.csv`. Render with the shared table2png tool using title
“The scoring contribution appears in every seed” and a footnote specifying
conditional question-bootstrap intervals.
