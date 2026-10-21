# 04 (102c): Scoring confound

- **Experiment:** 102c (this repo)
- **Found by:** an independent read-only review of the repo on 21 Oct 2026, 21:13-21:18 IST (fact sheet `102c-fullft-vs-lora-forgetting.md`). Numbers and paths below come from that review, which checked them against the repo's results files.

## Issue and evidence
Scoring confound: LoRA keeps base's verbose style (mean 238 gen tokens, 10.7% capped, like base 257 / 10.4%) while full FT shortens (161 tokens, 2.8% capped). The math "gap" sign depends on how capped answers are scored (+1.5 vs −0.4). 384-token cap is binding for base/LoRA. H2 filter conditions on post-treatment behavior (selection bias, admitted).

## Status
Open, documented. Nothing in the results was changed because of it. The README/writeup or the Substack post states where it changes how the result should be read. Any fix needs a new pre-registered run on fresh data (hypothesis rules), not an edit to these numbers.
