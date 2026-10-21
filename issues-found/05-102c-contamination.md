# 05 (102c): Contamination

- **Experiment:** 102c (this repo)
- **Found by:** an independent read-only review of the repo on 21 Oct 2026, 21:13-21:18 IST (fact sheet `102c-fullft-vs-lora-forgetting.md`). Numbers and paths below come from that review, which checked them against the repo's results files.

## Issue and evidence
Contamination: GSM8K/ARC-Easy very likely in Qwen3 pretraining; base GSM8K 80% without thinking at 1.7B. Forgetting of memorized items may differ from skill loss.

## Status
Open, documented. Nothing in the results was changed because of it. The README/writeup or the Substack post states where it changes how the result should be read. Any fix needs a new pre-registered run on fresh data (hypothesis rules), not an edit to these numbers.
