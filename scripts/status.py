"""Local-only progress summary, safe while the remote worker and collector run."""
import pathlib,json,time
R=pathlib.Path(__file__).resolve().parents[1];O=R/'results'
a=json.loads((O/'allocation.json').read_text())
print('CU conservative:',round(a.get('prior_CU_estimate',0)+(time.time()-a['allocated_epoch'])/3600*1.54,3))
print('Complete:',[x.name.removeprefix('confirm_').removesuffix('_DONE.json') for x in O.glob('confirm_*_DONE.json')])
for p in sorted(O.glob('confirm_*_gsm.jsonl')):print(p.stem,len(p.read_text().splitlines()))
p=O/'colab_confirm_recovery.log'
if p.exists():print('\n'.join(p.read_text(errors='replace').splitlines()[-3:]))
