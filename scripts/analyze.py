"""Registered paired bootstrap with shared item draws across seed slots."""
import json,pathlib,numpy as np,csv,argparse
parser=argparse.ArgumentParser();parser.add_argument("--descriptive-seeds",nargs="+",type=int);args=parser.parse_args()
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=pathlib.Path(__file__).resolve().parents[1];O=R/'results';F=R/'figures';F.mkdir(exist_ok=True)
plt.rcParams.update({'font.size':12,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'savefig.dpi':150})
seeds=args.descriptive_seeds or [11,22,33]
assert len(set(seeds))==len(seeds) and set(seeds)<=set([11,22,33])
for tag in ['base']+[f'{m}_s{s}' for m in ['full','lora'] for s in seeds]:
 assert (O/f'confirm_{tag}_DONE.json').exists(),tag
nseeds=len(seeds)
tasks=['gsm','arc','emotion'];rng=np.random.default_rng(10203);B=10000
S=json.load(open(O/'samples.json'))['confirm']
def rows(tag,task):
 p=O/f'confirm_{tag}_{task}.jsonl';d={x['id']:x for x in map(json.loads,p.read_text().splitlines())}
 assert len(d)==len(S[task]),(p,len(d))
 return [d[x['id']] for x in S[task]]
def ci(a):
 a=np.array(a);a=a[np.isfinite(a)]
 return [float(v) for v in np.percentile(a,[2.5,97.5])] if len(a) else [None,None]
def stats(v,bs):return {'estimate':float(v),'ci':ci(bs)}
base={t:np.array([x['correct'] for x in rows('base',t)],float) for t in tasks}
D={m:{t:np.array([[x['correct'] for x in rows(f'{m}_s{s}',t)] for s in seeds],float) for t in tasks} for m in ['full','lora']}
mask=np.array([[not(a['format_failure'] or b['format_failure']) for a,b in zip(rows(f'full_s{s}','gsm'),rows(f'lora_s{s}','gsm'))] for s in seeds],float)
config=json.load(open(O/'confirm_config.json'));margin=config['margin_pp']
boot={m:{t:{k:[] for k in ['accuracy','change']} for t in tasks} for m in D};gap=[];clean=[];gain=[]
for z in range(B):
 ss=rng.integers(0,nseeds,nseeds)
 for t in tasks:
  ii=rng.integers(0,len(base[t]),len(base[t]));b=base[t][ii].mean()
  for m in D:
   acc=D[m][t][ss][:,ii].mean();boot[m][t]['accuracy'].append(acc*100);boot[m][t]['change'].append((acc-b)*100)
  d=(D['lora'][t]-D['full'][t])[ss][:,ii]
  if t=='gsm':
   gap.append(100*d.mean());ms=mask[ss][:,ii];valid=ms.sum(axis=1);valid=np.where(valid>0,valid,np.nan);clean.append(float(100*np.mean((d*ms).sum(axis=1)/valid)) if np.all(np.isfinite(valid)) else np.nan)
  if t=='emotion':gain.append(float(-100*d.mean()))
def verdict(st,threshold=margin,equiv=False):
 lo,hi=st['ci']
 if lo is None or hi is None or st['estimate'] is None:return 'INCONCLUSIVE'
 if equiv:return 'PROVEN' if lo>-3 and hi<3 else 'DISPROVEN' if hi<-3 or lo>3 else 'INCONCLUSIVE'
 return 'PROVEN' if lo>threshold else 'DISPROVEN' if hi<threshold else 'INCONCLUSIVE'
main=stats(100*(D['lora']['gsm']-D['full']['gsm']).mean(),gap)
h2=stats(100*np.mean(((D['lora']['gsm']-D['full']['gsm'])*mask).sum(1)/mask.sum(1)),clean) if np.all(mask.sum(1)>0) else {'estimate':None,'ci':[None,None],'reason':'At least one paired seed has no common valid-format math items'}
h3=stats(100*(D['full']['emotion']-D['lora']['emotion']).mean(),gain)
for name,st in [('H1',main),('H2',h2),('H3',h3)]:st['verdict']=verdict(st,equiv=name=='H3')
original=stats(main['estimate'],gap);original['verdict']=verdict(original,threshold=20)
summary={'original_20pp_H1':original,'margin_pp':margin,'H1':main,'H2':h2,'H3':h3,'valid_math_per_seed':mask.sum(1).astype(int).tolist(),'base':{},'arms':{},'seeds':{},'tokens':{},'bootstrap':{'draws':B,'seed':10203,'method':'paired seed resampling then shared item draw across selected seeds, separately per benchmark'}}
vs=[main['verdict'],h2['verdict'],h3['verdict']];summary['verdict']='DISPROVEN' if 'DISPROVEN' in vs else 'PROVEN' if vs==['PROVEN']*3 else 'INCONCLUSIVE'
for t in tasks:summary['base'][t]={'accuracy':float(100*base[t].mean())}
for m in D:
 summary['arms'][m]={}
 for t in tasks:summary['arms'][m][t]={'accuracy':stats(100*D[m][t].mean(),boot[m][t]['accuracy']),'change':stats(100*(D[m][t]-base[t]).mean(),boot[m][t]['change'])}
 for s in seeds:
  tag=f'{m}_s{s}';summary['seeds'][tag]={t:float(np.mean([x['correct'] for x in rows(tag,t)])*100) for t in tasks}
for tag in ['base']+[f'{m}_s{s}' for m in D for s in seeds]:
 rr=rows(tag,'gsm');summary.setdefault('format',{})[tag]={k:sum(x[k] for x in rr) for k in ['format_failure','no_number','letter_only','empty','capped']}
 summary['format'][tag]['n']=len(rr)
 summary['format'][tag]['mean_output_tokens']=float(np.mean([x['output_tokens'] for x in rr]))
 summary['tokens'][tag]={t:{k:sum(x[k] for x in rows(tag,t)) for k in ['input_tokens','output_tokens','scored_output_tokens']} for t in tasks}
summary['seeds_included']=seeds
summary['registered_seeds']=[11,22,33]
summary['analysis_scope']='EXPLORATORY completed pairs; registered confirmation incomplete' if args.descriptive_seeds else 'Registered complete confirmation'
if args.descriptive_seeds:
 for key in ['H1','H2','H3','original_20pp_H1']:
  summary[key]['nominal_rule_outcome']=summary[key]['verdict'];summary[key]['verdict']='INCONCLUSIVE'
 summary['verdict']='INCONCLUSIVE'
json.dump(summary,open(O/('descriptive_summary.json' if args.descriptive_seeds else 'summary.json'),'w'),indent=2)
with open(O/('descriptive_results.csv' if args.descriptive_seeds else 'main_results.csv'),'w') as f:
 w=csv.writer(f);w.writerow(['arm','gsm_accuracy_pct','gsm_change_pp','arc_accuracy_pct','arc_change_pp','emotion_accuracy_pct','emotion_gain_pp'])
 for m in ['base','full','lora']:w.writerow([m]+[v for t in tasks for v in ([summary['base'][t]['accuracy'],0] if m=='base' else [summary['arms'][m][t]['accuracy']['estimate'],summary['arms'][m][t]['change']['estimate']])])
colors=['#234f70','#c36a38','#3b8975'];names=['Base','Full FT','LoRA r=16']
fig,axes=plt.subplots(1,3,figsize=(13,4))
for ax,t,label in zip(axes,tasks,['GSM8K math','ARC-Easy reasoning','Emotion target task']):
 vals=[summary['base'][t]['accuracy']]+[summary['arms'][m][t]['accuracy']['estimate'] for m in D]
 ax.bar(names,vals,color=colors,width=.65)
 for x,v in enumerate(vals):
  label_y=v+1.5 if x==0 else summary['arms'][list(D)[x-1]][t]['accuracy']['ci'][1]+1.5
  ax.text(x,label_y,f'{v:.1f}%',ha='center',fontsize=11)
 for x,m in enumerate(D,1):
  v=summary['arms'][m][t]['accuracy'];ax.errorbar(x,v['estimate'],yerr=[[v['estimate']-v['ci'][0]],[v['ci'][1]-v['estimate']]],fmt='none',ecolor='black',capsize=4)
 ax.set(title=label,ylabel='Accuracy (%)',ylim=(0,100));ax.tick_params(axis='x',labelsize=10)
fig.suptitle('Qwen3-1.7B: '+(f'exploratory, {nseeds} complete seed pairs' if args.descriptive_seeds else 'registered confirmation'),fontsize=15);fig.tight_layout();fig.savefig(F/'accuracy.png');plt.close(fig)
fig,ax=plt.subplots(figsize=(8,4.5))
for y,(name,st) in enumerate([('All math responses',main),('Common valid-format subset',h2)]):
 if st['estimate'] is None:
  ax.text(0,y,'Undefined: no common valid-format items',fontsize=10);continue
 ax.errorbar(st['estimate'],y,xerr=[[st['estimate']-st['ci'][0]],[st['ci'][1]-st['estimate']]],fmt='o',capsize=6,color=colors[1],markersize=8)
 ax.text(st['estimate'],y+.17,f"{st['estimate']:+.2f} [{st['ci'][0]:+.2f}, {st['ci'][1]:+.2f}]",ha='center',fontsize=11)
ax.axvline(0,color='gray',linestyle=':');ax.axvline(margin,color='black',linestyle='--',label=f'Registered margin: {margin:g} pp');ax.set(yticks=[0,1],yticklabels=['All 500 items','Format-controlled'],ylim=(-.5,1.6),xlabel='Extra math loss from full FT (percentage points)',title=('Exploratory: ' if args.descriptive_seeds else '')+'math retention with a format check');ax.legend(loc='lower right',fontsize=10);fig.tight_layout();fig.savefig(F/'forgetting_gap.png');plt.close(fig)
fig,axes=plt.subplots(1,2,figsize=(11,4.5))
for m,col in zip(D,colors[1:]):
 axes[0].plot(seeds,[summary['seeds'][f'{m}_s{s}']['gsm'] for s in seeds],'-o',label=m,color=col)
 rates=[100*summary['format'][f'{m}_s{s}']['format_failure']/500 for s in seeds];axes[1].plot(seeds,rates,'-o',label=m,color=col)
axes[0].axhline(summary['base']['gsm']['accuracy'],color=colors[0],linestyle=':',label='base');axes[0].set(title='Math accuracy across training seeds',xlabel='Paired training seed',ylabel='GSM8K accuracy (%)',xticks=seeds)
axes[1].set(title='Failures include capped or unparseable answers',xlabel='Paired training seed',ylabel='Format-failure rate (%)',xticks=seeds,ylim=(0,None));axes[0].legend();axes[1].legend();fig.tight_layout();fig.savefig(F/'seed_and_format.png');plt.close(fig)
cell=[]
for m,name in zip(['base','full','lora'],names):
 row=[name]
 for t in tasks:
  if m=='base':row.append(f"{summary['base'][t]['accuracy']:.2f}%")
  else:
   z=summary['arms'][m][t];c=z['change'];row.append(f"{z['accuracy']['estimate']:.2f}%\nΔ {c['estimate']:+.2f} [{c['ci'][0]:+.2f}, {c['ci'][1]:+.2f}]")
 cell.append(row)
fig,ax=plt.subplots(figsize=(12,3.3));ax.axis('off');table=ax.table(cellText=cell,colLabels=['Method','GSM8K','ARC-Easy','Emotion'],loc='center',cellLoc='center',colWidths=[.18,.28,.28,.26]);table.auto_set_font_size(False);table.set_fontsize(12);table.scale(1,3)
for (r,c),cellx in table.get_celld().items():
 cellx.set_edgecolor('#dddddd')
 if r==0:cellx.set_facecolor('#234f70');cellx.set_text_props(color='white',weight='bold')
 elif r%2:cellx.set_facecolor('#edf2f4')
ax.set_title((f'Exploratory, {nseeds} complete seed pairs: ' if args.descriptive_seeds else '')+'accuracy and change (pp), 95% CIs',fontsize=14,pad=20);fig.tight_layout();fig.savefig(F/'table.png',bbox_inches='tight');plt.close(fig)
print(json.dumps({k:summary[k] for k in ['verdict','H1','H2','H3']},indent=2))
