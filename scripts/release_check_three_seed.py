"""Verify completeness and provenance before publication."""
import pathlib,json,hashlib,ast,re
R=pathlib.Path(__file__).resolve().parents[1];O=R/'results'
for p,h in json.loads((O/'provenance/source_script_sha256.json').read_text()).items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
for p,h in json.loads((O/'provenance/reused_file_sha256.json').read_text()).items():assert hashlib.sha256((O/p).read_bytes()).hexdigest()==h,p
S=json.loads((O/'samples.json').read_text())['confirm'];mod=ast.parse((R/'scripts/worker.py').read_text());nodes=[n for n in mod.body if isinstance(n,ast.FunctionDef) and n.name in ['extract','numeric']];env={'re':re};exec(compile(ast.Module(body=nodes,type_ignores=[]),'parser','exec'),env)
for tag in ['base']+[f'{m}_s{s}' for s in [11,22,33] for m in ['full','lora']]:
 assert (O/f'confirm_{tag}_DONE.json').exists(),tag
 for task in ['gsm','arc','emotion']:
  rows=[json.loads(x) for x in (O/f'confirm_{tag}_{task}.jsonl').read_text().splitlines()]
  assert len(rows)==len(S[task]) and len({x['id'] for x in rows})==len(rows),(tag,task)
  assert [x['id'] for x in rows]==[x['id'] for x in S[task]],(tag,task,'order')
  for x in rows:
   if task=='gsm':
    assert env['extract'](x['text'])==x['prediction']
    assert x['correct']==(x['prediction'] is not None and env['numeric'](x['prediction'])==env['numeric'](x['answer']))
   else:assert x['correct']==(x['prediction']==x['answer'])
s=json.loads((O/'summary.json').read_text());assert s['seeds_included']==[11,22,33] and s['analysis_scope']=='Registered complete confirmation'
assert json.loads((O/'compute102d.json').read_text())['CU_used_estimate']<6
for name in ['README.md','writeup.md','blog.md']:
 text=(R/name).read_text();assert '\u2014' not in text,name
blog=(R/'blog.md').read_text();assert 1200<=len(blog.split())<=1700,len(blog.split())
for n in ['accuracy.png','forgetting_gap.png','seed_and_format.png','table.png','diagram.png','diagram.excalidraw','colab_run.txt']:assert (R/'figures'/n).stat().st_size>100,n
print('PASS complete seven-model evaluation, parser, source/reused hashes, three seeds, budget, blog and figures')
