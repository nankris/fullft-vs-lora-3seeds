"""Recover only fullft-lora-recovery, preserving cumulative cost and original scientific code."""
import pathlib,json,datetime,time,subprocess,tarfile,shutil,re,os
R=pathlib.Path(__file__).resolve().parents[1];O=R/'results'
def call(args,timeout=90):
 p=subprocess.run(args,capture_output=True,text=True,timeout=timeout)
 if p.returncode:raise RuntimeError(p.stdout+p.stderr)
 return p.stdout+p.stderr
assert 'No active sessions' in call(['colab','sessions'])
old=json.loads((O/'allocation_102d.json').read_text())
end=datetime.datetime(2026,10,19,19,53,29,tzinfo=datetime.timezone.utc).timestamp()
old.update(terminated_epoch=end,CU_used_estimate=(end-old['allocated_epoch'])/3600*old['CU_per_hour'])
(O/'allocation_first102d.json').write_text(json.dumps(old,indent=2))
archive=O/'recovery_archive';archive.mkdir(exist_ok=True)
for p in list(O.glob('confirm_lora_s33*'))+[O/'colab102d_run102d.log',O/'environment102d.json']:
 if p.exists():shutil.move(p,archive/p.name)
u=call(['colab','usage']);floor=float(pathlib.Path(os.environ.get('CU_FLOOR_FILE','cu_floor.txt')).read_text());balance=float(re.search(r'balance: ([\d.]+)',u).group(1))
assert balance>floor,(u,floor)
(O/'usage_recovery102d.txt').write_text(u)
start=time.time()-120
print(call(['colab','new','--gpu','L4','-s','fullft-lora-recovery'],180),flush=True)
a=dict(old);a.update(allocated_epoch=start-old['CU_used_estimate']/1.54*3600,replacement_actual_start_epoch=start,previous_CU=old['CU_used_estimate'],account_balance_before=balance,account_floor=floor,note='Effective start subtracts previous billed allocation duration; excludes downtime; two-minute conservative provisioning allowance')
a.pop('terminated_epoch',None);a.pop('CU_used_estimate',None)
(O/'allocation_102d.json').write_text(json.dumps(a,indent=2))
with tarfile.open(O/'recovery_input102d.tar.gz','w:gz') as t:
 for p in O.glob('confirm_*'):t.add(p,arcname='results/'+p.name)
 for n in ['samples.json','allocation_102d.json']:t.add(O/n,arcname='results/'+n)
 for n in ['worker.py','snapshot_three_seed.py','record_env_three_seed.py']:t.add(R/'scripts'/n,arcname=n)
print(call(['colab','upload','-s','fullft-lora-recovery',str(O/'recovery_input102d.tar.gz'),'/content/input-fullft.tar.gz']),flush=True)
print(call(['colab','exec','-s','fullft-lora-recovery','--timeout','30','-f',str(R/'scripts/launch_three_seed.py')],60),flush=True)
