import json,collections,pathlib,hashlib
R=pathlib.Path(__file__).resolve().parents[1];p=R/'results/samples.json';d=json.load(open(p));out={}
for phase in ['pilot','confirm']:
 out[phase]={k:dict(collections.Counter(a['label'] for a in d[phase][k])) for k in ['train','emotion']}
for ka in ['train','emotion']:
 for kb in ['train','emotion']:
  overlap=len({x['text'] for x in d['pilot'][ka]}&{x['text'] for x in d['confirm'][kb]});out[f'pilot_{ka}_vs_confirm_{kb}_exact_text_overlap']=overlap;assert overlap==0
for phase in ['pilot','confirm']:
 overlap=len({x['text'] for x in d[phase]['train']}&{x['text'] for x in d[phase]['emotion']});out[phase+'_train_eval_exact_text_overlap']=overlap;assert overlap==0
out['samples_sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
json.dump(out,open(R/'results/sample_audit.json','w'),indent=2);print('PASS: exact-text disjoint pilot/confirmation and train/evaluation; SHA256',out['samples_sha256'])
