# 07 (102c): LR fairness

- **Experiment:** 102c (this repo)
- **Found by:** an independent read-only review of the repo on 21 Oct 2026, 21:13-21:18 IST (fact sheet `102c-fullft-vs-lora-forgetting.md`). Numbers and paths below come from that review, which checked them against the repo's results files.

## Issue and evidence
LR fairness: 2-point grids, edge selections, LR picked on 0.6B and transferred to 1.7B; full FT 5e-5 collapse shows recipe sensitivity dominates method differences.

## Status
Open, documented. Nothing in the results was changed because of it. The README/writeup or the Substack post states where it changes how the result should be read. Any fix needs a new pre-registered run on fresh data (hypothesis rules), not an edit to these numbers.
