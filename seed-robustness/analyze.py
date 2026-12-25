"""Seed sensitivity of the saved scoring-policy contrast; no inference."""
import os
for key in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ[key] = '2'
os.environ['TOKENIZERS_PARALLELISM'] = 'false'
import argparse
import hashlib
import itertools
import json
import resource
import time
from pathlib import Path
import numpy as np

parser = argparse.ArgumentParser()
parser.add_argument('--pilot', action='store_true')
args = parser.parse_args()
start = time.monotonic()
root = Path(__file__).resolve().parents[1]
out = Path(__file__).parent / ('pilot' if args.pilot else 'results')
out.mkdir(exist_ok=False)
source = root / 'scoring-audit/results/row_scores.jsonl'
rows = [json.loads(line) for line in source.read_text().splitlines()]
ids = [r['id'] for r in rows if r['arm'] == 'base']
assert len(set(ids)) == len(ids) == 500
if args.pilot:
    ids = ids[:10]
index = {(r['arm'], r['id']): r for r in rows}
assert len(index) == len(rows) == 3500
seeds = [11, 22, 33]
records = []
original, uncapped = [], []
for seed in seeds:
    a, b = [], []
    for item in ids:
        full, lora = [index[(f'{m}_s{seed}', item)] for m in ('full', 'lora')]
        for r in (full, lora):
            assert r['uncapped'] == (r['original'] and not r['capped'])
        x = int(lora['original']) - int(full['original'])
        y = int(lora['uncapped']) - int(full['uncapped'])
        a.append(x); b.append(y)
        records.append(dict(seed=seed, item=item, original_gap=x, uncapped_gap=y, contribution=x-y))
    original.append(a); uncapped.append(b)
data = {'original': np.array(original), 'uncapped': np.array(uncapped)}
data['contribution'] = data['original'] - data['uncapped']
(out / 'paired_rows.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in records))
B = 100 if args.pilot else 10000
rng = np.random.default_rng(81427)
subsets = {f'seed_{s}': [j] for j, s in enumerate(seeds)}
subsets.update({f'omit_{s}': [k for k in range(3) if k != j] for j, s in enumerate(seeds)})
summary = dict(unique_questions=len(ids), seeds=seeds, draws=B, rng=81427,
               source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(), subsets={})
draws = {}
for name, selected in subsets.items():
    means = {k: v[selected].mean(axis=0) for k, v in data.items()}
    samples = {k: [] for k in means}
    for _ in range(B):
        ii = rng.integers(0, len(ids), len(ids))
        for k, v in means.items():
            samples[k].append(100*v[ii].mean())
    summary['subsets'][name] = {}
    for k, values in samples.items():
        draws[name+'_'+k] = values
        summary['subsets'][name][k] = dict(estimate_pp=float(100*means[k].mean()),
            ci95_pp=np.percentile(values, [2.5, 97.5]).tolist())
seed_means = 100*data['contribution'].mean(axis=1)
flips = [float(np.mean(seed_means*np.array(signs))) for signs in itertools.product([-1, 1], repeat=3)]
summary['seed_sign_flip'] = dict(seed_contributions_pp=seed_means.tolist(), null_means_pp=flips,
    two_sided_p=float(np.mean(np.abs(flips) >= abs(seed_means.mean())-1e-12)),
    assumption='Independent symmetric seed-level contrasts; shared questions held fixed')
summary['consistent_observed_seeds'] = all(v['contribution']['estimate_pp'] > 0 and v['contribution']['ci95_pp'][0] > 0 for v in summary['subsets'].values())
if not args.pilot:
    prior = json.loads((root/'scoring-audit/results/summary.json').read_text())
    assert np.isclose(seed_means.mean(), prior['cap_contribution']['estimate_pp'])
summary['elapsed_seconds'] = time.monotonic()-start
summary['peak_rss_mib'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024
np.savez_compressed(out/'bootstrap_draws.npz', **draws)
(out/'summary.json').write_text(json.dumps(summary, indent=2)+'\n')
print(json.dumps(summary, indent=2))
