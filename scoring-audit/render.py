"""Render tables and a paired-policy interval plot from saved summaries."""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='2'
import json, csv, sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=Path(__file__).resolve().parent;s=json.loads((p/'results/summary.json').read_text())
sys.path.insert(0, os.environ.get('TABLE2PNG_DIR', 'tig-tools'))  # optional local table renderer
from table2png import render_table
out=p/'figures';out.mkdir(exist_ok=True)
names=['Original parser','Capped answers wrong','Explicit answer only','Explicit + capped wrong']
rows=[]
for name,(key,v) in zip(names,s['policies'].items()):
    lo,hi=v['ci95_pp'];rows.append([name,f"{v['full_accuracy_pct']:.2f}%",f"{v['lora_accuracy_pct']:.2f}%",f"{v['estimate_pp']:+.2f} [{lo:+.2f}, {hi:+.2f}]"])
header=['Scoring policy','Full FT','LoRA','LoRA − full FT (pp; 95% CI)']
with (out/'policies.csv').open('w') as f:
    w=csv.writer(f);w.writerow(header);w.writerows(rows)
render_table(header,rows,str(out/'policies.png'),title='Same answers, four scoring policies',subtitle='500 unique math questions · 3 paired training seeds',footnote='Exploratory paired seed/item bootstrap; 10,000 draws. Positive gaps favor LoRA.',width=1000)
rows=[]
for m,label in [('full','Full FT'),('lora','LoRA')]:
    t=s['transitions'][m];lost=sum(t['lost_by_seed']);repair=sum(t['repaired_by_seed'])
    rows.append([label,f'{lost}/1,200',f'{repair}/300',f'{repair-lost:+d}/1,500'])
header=['Method','Lost baseline successes','Repaired baseline failures','Net correct answers']
with (out/'transitions.csv').open('w') as f:
    w=csv.writer(f);w.writerow(header);w.writerows(rows)
render_table(header,rows,str(out/'transitions.png'),title='Net accuracy hides losses and repairs',subtitle='Original parser · totals across three seeds',footnote='400 baseline successes and 100 failures, each evaluated after all three training seeds. Repeated questions are not independent.',width=1000)
fig,ax=plt.subplots(figsize=(9,4.4));colors=['#254e70','#008c82','#9b5b38','#76559a']
for i,(name,(key,v)) in enumerate(zip(names,s['policies'].items())):
    est=v['estimate_pp'];lo,hi=v['ci95_pp'];ax.errorbar(est,i,xerr=[[est-lo],[hi-est]],fmt='o',color=colors[i],capsize=5)
ax.axvline(0,color='gray',lw=1);ax.set_yticks(range(4),names);ax.invert_yaxis();ax.set_xlabel('LoRA accuracy minus full FT accuracy (percentage points)');ax.set_title('The scoring rule changes the estimated gap');ax.spines[['top','right']].set_visible(False)
fig.tight_layout();fig.savefig(out/'policy_intervals.png',dpi=160);plt.close(fig)
