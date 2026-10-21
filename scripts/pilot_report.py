"""Describe pilot without mixing it into confirmatory inference."""
import json,pathlib,csv
import numpy as np
R=pathlib.Path(__file__).resolve().parents[1];O=R/'results'
tags=['base','full_lr1e-5','full_lr5e-5','lora_lr5e-5','lora_lr2e-4'];out=[]
for tag in tags:
 if not (O/f'pilot_{tag}_DONE.json').exists():continue
 row={'arm':tag}
 for task in ['gsm','arc','emotion']:
  rows=[json.loads(x) for x in (O/f'pilot_{tag}_{task}.jsonl').read_text().splitlines()]
  row[task+'_n']=len(rows);row[task+'_accuracy_pct']=100*np.mean([x['correct'] for x in rows])
  if task=='gsm':
   for flag in ['format_failure','no_number','letter_only','capped']:row[flag+'_pct']=100*np.mean([x[flag] for x in rows])
 out.append(row)
json.dump(out,open(O/'pilot_summary.json','w'),indent=2)
if out:
 with open(O/'pilot_results.csv','w') as f:
  w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
print(json.dumps(out,indent=2))
if len(out)==5:
 import matplotlib;matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 plt.rcParams.update({'font.size':12,'savefig.dpi':150,'axes.spines.top':False,'axes.spines.right':False})
 names=['Full FT\n1e-5','Full FT\n5e-5','LoRA\n5e-5','LoRA\n2e-4'];colors=['#c36a38','#c36a38','#3b8975','#3b8975']
 fig,axes=plt.subplots(1,2,figsize=(11,4.5))
 for ax,key,title in zip(axes,['emotion_accuracy_pct','gsm_accuracy_pct'],['Emotion validation (192 items)','GSM8K pilot math (64 items)']):
  vals=[x[key] for x in out[1:]];ax.bar(names,vals,color=colors,width=.65)
  ax.axhline(out[0][key],color='#234f70',linestyle=':',label=f'Base {out[0][key]:.1f}%')
  for j,v in enumerate(vals):ax.text(j,v+2,f'{v:.1f}%',ha='center',fontsize=11)
  ax.set(title=title,ylabel='Accuracy (%)',xlabel='Method and learning rate',ylim=(0,102));ax.legend(loc='upper right',fontsize=10)
 axes[1].text(1,12,'100% empty\nresponses',ha='center',fontsize=10,color='#873c24')
 fig.suptitle('Pilot: a higher full-FT rate hurt both target and math scores',fontsize=14)
 fig.tight_layout();fig.savefig(R/'figures/pilot_learning_rates.png');plt.close(fig)
