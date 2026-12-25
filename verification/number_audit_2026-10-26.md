# Number audit, 2026-10-26

Every figure in the post is recomputed from the saved raw generation files
(`results/confirm_*_gsm.jsonl`) or read from the saved summary named in the source column.
Reproduce: `python verification/number_audit_2026-10-26.py`.
Result: 77 claims checked, 0 mismatches against the post. Wording fixes made in the post this
pass (not number errors): headline/subtitle hedged, "slightly more repairs" replaced by
"about equal" (103 vs 98), the 448-question subgroup labelled exploratory, the cap-credit
share tied to the new provenance control. Table PNGs (policies, seed table, transitions)
were re-read against the sources; the policies table was re-rendered with a fifth row.

| claim | value in post | source | recomputed | status |
|---|---|---|---|---|
| base math acc % | 80.0 | confirm_base_gsm.jsonl | 80.0 | OK |
| full FT math acc % | 74.0 | confirm_full_s*_gsm.jsonl | 74.0 | OK |
| LoRA math acc % | 75.93 | confirm_lora_s*_gsm.jsonl | 75.9333 | OK |
| full loss pp | 6.0 | raw | 6.0 | OK |
| LoRA loss pp | 4.07 | raw | 4.0667 | OK |
| gap pp | 1.93 | raw | 1.9333 | OK |
| H1 CI lo | -1.13 | results/summary.json | -1.1333 | OK |
| H1 CI hi | 5.0 | results/summary.json | 5.0 | OK |
| margin pp | 3.125 | results/confirm_config.json | 3.125 | OK |
| pilot gap = 2/64 pp | 3.125 | 2/64 | 3.125 | OK |
| emotion base % | 47.0 | results/summary.json | 47.0 | OK |
| emotion full % | 78.72 | results/summary.json | 78.7222 | OK |
| emotion LoRA % | 79.83 | results/summary.json | 79.8333 | OK |
| H3 est | -1.11 | results/summary.json | -1.1111 | OK |
| H3 lo | -3.67 | results/summary.json | -3.6667 | OK |
| H3 hi | 1.22 | results/summary.json | 1.2222 | OK |
| capped full (of 1500) | 53 | raw capped flag | 53 | OK |
| capped LoRA (of 1500) | 151 | raw capped flag | 151 | OK |
| base capped | 52 | raw | 52 | OK |
| capped-correct full | 1 | raw | 1 | OK |
| capped-correct LoRA | 27 | raw | 27 | OK |
| cap credit pp | 1.73 | scoring-audit/results/summary.json | 1.7333 | OK |
| cap CI lo | 0.8 | same | 0.8 | OK |
| cap CI hi | 2.8 | same | 2.8 | OK |
| 26 extra credited /1500 pp | 1.73 | (27-1)/1500 | 1.7333 | OK |
| share of gap | 0.9 | 1.7333/1.9333 | 0.8966 | OK |
| capped-as-wrong gap | 0.2 | scoring-audit | 0.2 | OK |
|   CI lo | -3.0 | same | -3.0 | OK |
|   CI hi | 3.4 | same | 3.4 | OK |
| explicit-only gap | -4.13 | scoring-audit | -4.1333 | OK |
|   CI lo | -15.4 | same | -15.4 | OK |
|   CI hi | 5.07 | same | 5.0667 | OK |
| fallback uses full | 168 | scoring-audit parser_counts | 168 | OK |
| fallback uses LoRA | 326 | scoring-audit parser_counts | 326 | OK |
| full lost | 193 | raw | 193 | OK |
| full repaired | 103 | raw | 103 | OK |
| full net loss | 90 | raw | 90 | OK |
| lora lost | 159 | raw | 159 | OK |
| lora repaired | 98 | raw | 98 | OK |
| lora net loss | 61 | raw | 61 | OK |
| base correct | 400 | raw | 400 | OK |
| base missed | 100 | raw | 100 | OK |
| base uncapped n | 448 | scoring-audit | 448 | OK |
| uncapped-stratum gap | 3.2 | scoring-audit | 3.1994 | OK |
|   lo | 0.22 | same | 0.2232 | OK |
|   hi | 6.25 | same | 6.25 | OK |
| seed_11 contribution | 2.0 | seed-robustness | 2.0 | OK |
| seed_22 contribution | 1.8 | seed-robustness | 1.8 | OK |
| seed_33 contribution | 1.4 | seed-robustness | 1.4 | OK |
| omit_11 contribution | 1.6 | seed-robustness | 1.6 | OK |
| omit_22 contribution | 1.7 | seed-robustness | 1.7 | OK |
| omit_33 contribution | 1.9 | seed-robustness | 1.9 | OK |
| sign-flip p | 0.25 | seed-robustness | 0.25 | OK |
| LoRA budget: train cap tokens | 384 | scripts/worker.py max_new_tokens | 384 | OK |
| steps | 128 | results/confirm_lora_s11_training.json | 128 | OK |
| 1024 texts = 128 steps x 8 | 1024 | 128*8 | 1024 | OK |
| LoRA lr | 0.0002 | confirm_config | 0.0002 | OK |
| full lr | 1e-05 | confirm_config | 0.0 | OK |
| emotion n | 600 | samples.json | 600 | OK |
| ARC n | 400 | samples.json | 400 | OK |
| math n | 500 | samples.json | 500 | OK |
| control: credited capped adapted n | 28 | control summary | 28 | OK |
| control: evidenced share | 0.5 | control summary | 0.5 | OK |
| control: last-number-only credit pp | 0.93 | control summary | 0.9333 | OK |
| control: evidenced-only gap pp | 1.0 | control summary | 1.0 | OK |
| mean output tokens full | 174 | results/summary.json format | 173.6593 | OK |
| mean output tokens LoRA | 233 | results/summary.json format | 233.256 | OK |
| mean output tokens base | 257 | results/summary.json format | 257.002 | OK |
| credited capped adapted via fallback | 25 | control summary | 25 | OK |
| evidenced count | 14 | control summary | 14 | OK |
| placebo kept correct | 5 | control summary | 5 | OK |
| placebo n | 206 | control summary | 206 | OK |
| placebo rate % | 2.4 | control summary | 2.4272 | OK |
| evidenced-only gap lo | -2.2 | control summary | -2.2 | OK |
| evidenced-only gap hi | 4.13 | control summary | 4.1333 | OK |
| last-number-only credit lo | 0.33 | control summary | 0.3333 | OK |
| last-number-only credit hi | 1.73 | control summary | 1.7333 | OK |

TOTAL 77 MISMATCH 0
