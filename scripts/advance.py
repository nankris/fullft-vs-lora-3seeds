"""Seal pilot choices in git BEFORE launching fresh-model confirmation."""
import pathlib,json,numpy as np,subprocess,sys,time
R=pathlib.Path(__file__).resolve().parents[1];O=R/'results'
def rr(tag,task):return list(map(json.loads,(O/f'pilot_{tag}_{task}.jsonl').read_text().splitlines()))
recipes={'full':[(1e-5,'full_lr1e-5'),(5e-5,'full_lr5e-5')],'lora':[(5e-5,'lora_lr5e-5'),(2e-4,'lora_lr2e-4')]}
for t in ['base']+[x[1] for z in recipes.values() for x in z]:assert (O/f'pilot_{t}_DONE.json').exists(),t
if (O/'confirm_config.json').exists():raise SystemExit('Registered configuration already exists. Inspect and resume; do not overwrite.')
chosen={};scores={}
for m,rs in recipes.items():
 for lr,t in rs:scores[t]={task:float(np.mean([x['correct'] for x in rr(t,task)])*100) for task in ['emotion','arc','gsm']}
 chosen[m]=min(rs,key=lambda z:(-scores[z[1]]['emotion'],z[0]))
gap=scores[chosen['lora'][1]]['gsm']-scores[chosen['full'][1]]['gsm'];margin=max(0.,min(20.,gap))
c={'full_lr':chosen['full'][0],'lora_lr':chosen['lora'][0],'margin_pp':margin,'pilot_gap_pp':gap,'pilot_scores':scores,'selected':{m:z[1] for m,z in chosen.items()},'registered_epoch':time.time()}
json.dump(c,open(O/'confirm_config.json','w'),indent=2)
text=f'''\n## Confirmatory registration, sealed after pilot and before fresh-model runs\n\nSelected full FT LR {c['full_lr']:g}, LoRA LR {c['lora_lr']:g}, chosen by emotion validation accuracy with lower-LR tie break. Pilot scores are in results/confirm_config.json. The selected pilot math gap was {gap:.4f} pp. The fixed pilot-to-confirmation mapping yields margin **{margin:.4f} pp** for H1 and H2, compared with the original 20 pp. This is an extrapolation from a different model and disjoint items; it may fail. H3 remains +/-3 pp. A three-point target-task difference is the largest acceptable increase in classification errors for calling adaptation gains similar. No confirmatory predictions have been inspected to set these values.\n\nThe confirmatory sample remains 500 GSM8K, 400 ARC-Easy and 600 emotion test items for each of 3 paired seeds on Qwen3-1.7B. The margin is a predicted per-100-question excess failure count that would motivate keeping a baseline route for general questions; it is not a universal safety threshold. A small pilot-derived margin can remain unresolved at this sample size; the budget forbids resizing based on the observed result.\n'''
with open(R/'README.md','a') as f:f.write(text)
subprocess.run(['git','add','README.md','results/confirm_config.json'],cwd=R,check=True)
subprocess.run(['git','commit','-m','Seal pilot-selected learning rates and margin before confirmation'],cwd=R,check=True)
print(json.dumps(c,indent=2),flush=True)
if '--launch' in sys.argv:
 for local,remote in [(O/'confirm_config.json','results/confirm_config.json'),(R/'scripts/worker.py','worker.py')]:subprocess.run(['colab','upload','-s','fullft-lora',str(local),'/content/fullft_lora/'+remote],check=True)
 subprocess.run(['colab','exec','-s','fullft-lora','-f',str(R/'scripts/launch_confirm.py')],check=True)
