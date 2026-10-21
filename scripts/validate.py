"""Check benchmark exclusions, parser failure cases, and saved prediction consistency."""
import ast,re,json,pathlib
R=pathlib.Path(__file__).resolve().parents[1];O=R/'results'
mod=ast.parse((R/'scripts/worker.py').read_text());nodes=[n for n in mod.body if isinstance(n,ast.FunctionDef) and n.name in ['extract','numeric']];env={'re':re};exec(compile(ast.Module(body=nodes,type_ignores=[]),'extractor','exec'),env)
cases=[('Final answer: 1,234',1234),('After 3 steps, the answer is -12.',-12),(r'We get 7, then \boxed{42}.',42),('Final answer: 3/4','3/4'),('A',None),('',None),('The emotion is joy.',None),('Final answer: $12.50','12.50')]
for s,want in cases:
 got=env['extract'](s);assert (got is None and want is None) or (got is not None and want is not None and env['numeric'](got)==env['numeric'](want)),(s,got,want)
samples=json.load(open(O/'samples.json'));old=set(json.load(open(O/'prior_gsm_ids.json')))
for task in ['train','gsm','arc','emotion']:
 p={x['id'] for x in samples['pilot'][task]};c={x['id'] for x in samples['confirm'][task]}
 # Emotion uses different HF validation and test splits, so IDs may repeat across them.
 if task!='emotion':assert p.isdisjoint(c),task
assert old.isdisjoint(x['id'] for x in samples['confirm']['gsm'])
assert len(samples['confirm']['gsm'])>=500
n=0
for p in O.glob('*_gsm.jsonl'):
 for x in map(json.loads,p.read_text().splitlines()):
  pred=env['extract'](x['text']);assert pred==x['prediction']
  good=pred is not None and env['numeric'](pred)==env['numeric'](x['answer'])
  assert good==x['correct'];assert x['output_tokens']<=384
  assert x['format_failure']==(x['no_number'] or x['capped'] or x['letter_only'] or x['empty'])
  n+=1
print(f'PASS: parser adversarial examples, fresh sample exclusions, {n} saved math predictions')
