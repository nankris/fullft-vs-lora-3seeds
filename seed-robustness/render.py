"""Render the seed robustness table from saved results."""
import csv
import json
from pathlib import Path
p = Path(__file__).resolve().parent
s = json.loads((p/'results/summary.json').read_text())
with (p/'results/seed_table.csv').open('w') as f:
    writer = csv.writer(f)
    writer.writerow(['Training seed', 'Original gap (pp)', 'Capped = wrong (pp)', 'Cap credit (pp; 95% CI)'])
    for seed in s['seeds']:
        v = s['subsets'][f'seed_{seed}']
        c = v['contribution']
        writer.writerow([seed, f"{v['original']['estimate_pp']:+.2f}", f"{v['uncapped']['estimate_pp']:+.2f}", f"{c['estimate_pp']:.2f} [{c['ci95_pp'][0]:.2f}, {c['ci95_pp'][1]:.2f}]"])
