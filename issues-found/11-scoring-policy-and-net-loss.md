# Answer extraction and net loss need separate interpretation

## What
A last-number match is not necessarily a completed final answer. Conversely,
requiring an explicit answer marker can reject valid answers in ordinary prose.
Net accuracy loss also combines lost baseline successes with repaired failures.

## Evidence
The saved math generations retain text, extracted answer, correctness, token
count and cap flag. The new `scoring-audit/results/row_scores.jsonl` reproduces
all saved decisions, then applies independent cap and explicit-marker policies.
`scoring-audit/results/affected_outputs.jsonl` preserves every affected correct
response. The summary separates transitions and baseline-defined strata.

## Impact
The original registered gap is a property of this model recipe, decoding budget
and extraction policy. Neither a strict parser nor excluding capped outputs
isolates latent mathematical knowledge. Selecting only responses that both
adapted models finish is also selection on a post-training outcome.

## Fix/status
Exploratory factorial scoring and baseline-defined transition analyses are
reported separately from the unchanged registered result. No historical raw
results are changed. A higher-budget decoding experiment and a fair learning-rate
search remain unresolved; neither is required for the narrower measurement claim.
