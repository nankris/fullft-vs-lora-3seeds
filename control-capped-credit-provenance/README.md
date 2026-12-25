# Control: provenance of credited capped answers

Question: is the 1.73-point cap credit made of finished answers or coincidental last numbers?
Rule frozen in `../PLAN.md` ("2026-10-26 second pass") before scoring. Inputs: saved math generations only.
Run: `python analyze.py` (0.5 s, 43 MB), then `python render.py`.

Result (`results/summary.json`, `results/credited_capped.jsonl`):
- 28 credited capped adapted responses (1 full FT, 27 LoRA); 25 came through the last-number fallback.
- 14 of 28 (50%) are answer-evidenced, below the frozen 75% line. Outcome: the post must say a substantial share rests on last-number matches.
- Evidenced-only policy gap: +1.00 pp [-2.20, +4.13]. Credit resting on last-number-only matches: 0.93 pp [0.33, 1.73].
- Placebo (cut solved fallback responses at half their characters): 5 of 206 still scored correct (2.4%), a ceiling for coincidence.
- Descriptive, not scored: reading the 14 non-evidenced LoRA tails, all end on a computed value equal to the reference, usually just before a final-answer line. The heuristic is conservative.
Limits: the evidence rule is crude; no generation with a longer budget was run.
