import pathlib,json,time,datetime,tarfile,subprocess
R=pathlib.Path(__file__).resolve().parents[1];O=R/'results'
a=json.load(open(O/'allocation.json'))
if not (O/'allocation_first.json').exists():
 (O/'allocation_first.json').write_text(json.dumps(a,indent=2))
 end=datetime.datetime.fromisoformat('2026-10-19T00:15:23.195812+00:00').timestamp()
 prior=(end-a['allocated_epoch'])/3600*1.54
 a.update(allocated_epoch=time.time()-60,allocated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),prior_CU_estimate=prior,first_termination_utc='2026-10-19T00:15:23.195812+00:00',balance_start=115.03)
 (O/'allocation.json').write_text(json.dumps(a,indent=2))
with tarfile.open(O/'restore.tar.gz','w:gz') as t:
 for p in O.glob('*.json*'):
  if p.name.startswith(('confirm_','pilot_')) or p.name=='samples.json':t.add(p,arcname='results/'+p.name)
