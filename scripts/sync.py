import subprocess,pathlib,tarfile,json,time,sys
R=pathlib.Path(__file__).resolve().parents[1]
def call(a):
 p=subprocess.run(a,capture_output=True,text=True,timeout=50);print(p.stdout,p.stderr,flush=True)
 if p.returncode:raise SystemExit(p.returncode)
 return p.stdout
hb=R/'results/heartbeat_state.json'
last=json.loads(hb.read_text()).get('epoch',0) if hb.exists() else 0
if time.time()-last>=60:
 try:
  p=subprocess.run(['colab','exec','-s','fullft-lora','--timeout','25','-f',str(R/'scripts/heartbeat.py')],capture_output=True,text=True,timeout=40)
  hb.write_text(json.dumps({'epoch':time.time(),'returncode':p.returncode,'output':p.stdout+p.stderr},indent=2))
 except subprocess.TimeoutExpired:
  hb.write_text(json.dumps({'epoch':time.time(),'reason':'Heartbeat client timeout; detached job and snapshot remain independent'},indent=2))
usage=call(['colab','usage'])
with open(R/'results/usage_checks.log','a') as f:f.write(time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())+'\n'+usage+'\n')
a=json.load(open(R/'results/allocation.json'));cu=a.get('prior_CU_estimate',0)+(time.time()-a['allocated_epoch'])/3600*1.54
print(f'Conservative allocation CU: {cu:.4f}',flush=True)
# A VM-side detached daemon writes an atomic snapshot every 30s.
# Avoid repeated kernel websocket attachments during background inference.
call(['colab','download','-s','fullft-lora','/content/fullft_lora/snapshot.tar.gz',str(R/'results/remote_snapshot.tar.gz')])
with tarfile.open(R/'results/remote_snapshot.tar.gz') as tar:
 for m in tar.getmembers():
  if not m.isfile():continue
  if m.name.startswith('results/') and '..' not in m.name:
   (R/m.name).write_bytes(tar.extractfile(m).read())
  elif m.name.endswith('.log') and '/' not in m.name:
   (R/'results'/('colab_'+m.name)).write_bytes(tar.extractfile(m).read())
proof='\n\n'.join('FILE '+p.name+'\n'+p.read_text(errors='replace') for p in sorted((R/'results').glob('colab_*.log')))
(R/'figures/colab_run.txt').write_text(proof)
job=R/'results/remote_job_status.json'
if job.exists():
 age=time.time()-json.loads(job.read_text()).get('observed_epoch',0)
 print(f'Snapshot age: {age:.1f}s',flush=True)
 if age>180: print('WARNING: snapshot stale; verify detached daemon before trusting progress',flush=True)
if cu>=5.8:
 print('BUDGET STOP: 5.8 CU safety boundary',flush=True)
 out=call(['colab','stop','-s','fullft-lora']);(R/'results/stop.txt').write_text(out)
 now=time.time();(R/'results/BUDGET_STOP.json').write_text(json.dumps({'CU_upper_estimate':a.get('prior_CU_estimate',0)+(now-a['allocated_epoch'])/3600*1.54,'epoch':now,'reason':'5.8-CU safety boundary after final snapshot'},indent=2))
 raise SystemExit(9)
