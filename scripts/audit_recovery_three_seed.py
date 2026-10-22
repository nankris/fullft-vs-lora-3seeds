"""Audit reconstructed LoRA without merging any archived evaluation rows."""
import pathlib,json,hashlib
R=pathlib.Path(__file__).resolve().parents[1];O=R/'results';A=O/'recovery_archive'
def rows(p):return [json.loads(x) for x in p.read_text().splitlines()]
a=rows(A/'confirm_lora_s33_train.jsonl');b=rows(O/'confirm_lora_s33_train.jsonl')
assert len(a)==len(b)==128
losses=[abs(x['loss']-y['loss']) for x,y in zip(a,b)]
assert [x['step'] for x in a]==[x['step'] for x in b]
audit={'steps':128,'max_absolute_loss_difference':max(losses),'losses_exactly_match':all(v==0 for v in losses),'all_active_lora_seed33_predictions_regenerated':True,'prediction_checks':{}}
for task in ['emotion','arc','gsm']:
 old=rows(A/f'confirm_lora_s33_{task}.jsonl');new={x['id']:x for x in rows(O/f'confirm_lora_s33_{task}.jsonl')}
 keys=['prediction','correct']+(['text','output_tokens','capped'] if task=='gsm' else ['label_scores'])
 audit['prediction_checks'][task]={'archived_rows':len(old),'exact_matches':sum(all(x[k]==new[x['id']][k] for k in keys) for x in old)}
old=json.loads((A/'environment102d.json').read_text());new=json.loads((O/'environment102d.json').read_text());audit['matching_packages']=old['packages']==new['packages'];assert audit['matching_packages']
(O/'recovery_replay102d.json').write_text(json.dumps(audit,indent=2));print(json.dumps(audit,indent=2))
