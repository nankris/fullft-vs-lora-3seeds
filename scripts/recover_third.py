"""Recover the third allocation without resetting cumulative compute accounting."""
import pathlib,json,time,datetime,tarfile,subprocess
R=pathlib.Path(__file__).resolve().parents[1];O=R/'results'
a=json.loads((O/'allocation.json').read_text())
if not (O/'allocation_second.json').exists():
 (O/'allocation_second.json').write_text(json.dumps(a,indent=2))
 end=datetime.datetime.fromisoformat('2026-10-19T04:16:23+00:00').timestamp()
 prior=a['prior_CU_estimate']+(end-a['allocated_epoch'])/3600*1.54
 a.update(allocated_epoch=datetime.datetime.fromisoformat('2026-10-19T04:17:00+00:00').timestamp(),allocated_utc='2026-10-19T04:17:00+00:00',prior_CU_estimate=prior,second_termination_utc='2026-10-19T04:16:23+00:00')
 (O/'allocation.json').write_text(json.dumps(a,indent=2))
# Preserve earlier logs. Do not mix replacement VM timestamps with earlier runtime logs.
for name in ['colab_confirm_recovery.log','colab_snapshot_daemon.log','colab_snapshot_boot.log']:
 p=O/name
 if p.exists():p.rename(O/(p.stem+'_second'+p.suffix))
with tarfile.open(O/'restore.tar.gz','w:gz') as t:
 for p in O.glob('*.json*'):
  if p.name.startswith(('confirm_','pilot_')) or p.name=='samples.json':t.add(p,arcname='results/'+p.name)
print(a)
