"""Render the policy table with the answer-evidenced-only policy added."""
import os
import json, sys
from pathlib import Path
sys.path.insert(0, os.environ.get('TABLE2PNG_DIR', 'tig-tools'))  # optional local table renderer
from table2png import render_table
p=Path(__file__).resolve().parent;root=p.parent
s=json.loads((root/'scoring-audit/results/summary.json').read_text());c=json.loads((p/'results/summary.json').read_text())
names=['Original parser','Capped answers wrong','Capped credit only if answer-evidenced','Explicit answer only','Explicit + capped wrong']
rows=[];P=s['policies']
def r(name,f,l,e,lo,hi):rows.append([name,f'{f:.2f}%',f'{l:.2f}%',f'{e:+.2f} [{lo:+.2f}, {hi:+.2f}]'])
o=P['original'];r(names[0],o['full_accuracy_pct'],o['lora_accuracy_pct'],o['estimate_pp'],*o['ci95_pp'])
u=P['uncapped'];r(names[1],u['full_accuracy_pct'],u['lora_accuracy_pct'],u['estimate_pp'],*u['ci95_pp'])
e=c['evidenced_only_gap'];r(names[2],e['full_pct'],e['lora_pct'],e['estimate_pp'],*e['ci95_pp'])
x=P['explicit'];r(names[3],x['full_accuracy_pct'],x['lora_accuracy_pct'],x['estimate_pp'],*x['ci95_pp'])
y=P['explicit_uncapped'];r(names[4],y['full_accuracy_pct'],y['lora_accuracy_pct'],y['estimate_pp'],*y['ci95_pp'])
header=['Scoring policy','Full FT','LoRA','LoRA − full FT (pp; 95% CI)']
(p/'results').mkdir(exist_ok=True)
render_table(header,rows,str(p/'results/policies_five.png'),title='Same answers, five scoring policies',subtitle='500 unique math questions · 3 paired training seeds',footnote='Exploratory paired seed/item bootstrap; 10,000 draws. Positive gaps favor LoRA.',width=1000)
