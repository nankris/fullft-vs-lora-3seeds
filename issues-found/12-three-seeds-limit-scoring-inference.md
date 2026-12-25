# Three seeds limit inference about scoring behavior

## What
A positive seed-and-question bootstrap interval for a scoring contribution can
be mistaken for strong evidence that the effect generalizes to future training.
Only three trained pairs are available; repeated questions do not add seeds.

## Evidence
`seed-robustness/results/summary.json` reports contributions of 2.00, 1.80 and
1.40 points. All single-seed and leave-one-out question-bootstrap intervals
exclude zero, but those intervals hold the trained models fixed. Enumerating
the eight seed-level sign flips gives a two-sided p-value of 0.25 under the
independent symmetric-seed null, the minimum attainable with three pairs.

## Impact
The scoring arithmetic is exact for these saved outputs and consistent across
observed seeds. Its broader training-population interpretation remains weak.
The conditional intervals and the seed-level test answer different questions.

## Fix/status
Report both diagnostics and their assumptions. Keep the registered inconclusive
method verdict and all prior results unchanged. No new generation or training
is claimed. More independent trained pairs would be required for strong
seed-population inference.
