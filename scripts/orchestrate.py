"""Resume named pilot/confirmation, syncing frequently; never silently finalize partial data."""
import subprocess,pathlib,time,json,fcntl,sys
R=pathlib.Path(__file__).resolve().parents[1];O=R/'results';PY='/workspace/tools/mlenv/bin/python'
lock=open(O/'.orchestrate.lock','w')
try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
except BlockingIOError:sys.exit('An orchestrator is already collecting this experiment')
def run(name,*args):return subprocess.run([PY,str(R/'scripts'/name),*args],cwd=R).returncode
if not (O/'allocation.json').exists():
 if run('allocate.py'):raise SystemExit('Allocation failure')
if not (O/'allocation.json').exists():raise SystemExit('No allocation')
backupper=None
while True:
 a=json.load(open(O/'allocation.json'));cu=a.get('prior_CU_estimate',0)+(time.time()-a['allocated_epoch'])/3600*1.54
 if cu>=5.8:
  # Preserve the latest detached snapshot before releasing; sync also enforces the cap.
  code=run('sync.py')
  if code!=9:
   p=subprocess.run(['colab','stop','-s','b9-102c'],capture_output=True,text=True);(O/'stop.txt').write_text(p.stdout+p.stderr)
   now=time.time();json.dump({'CU_upper_estimate':a.get('prior_CU_estimate',0)+(now-a['allocated_epoch'])/3600*1.54,'epoch':now},open(O/'BUDGET_STOP.json','w'))
  break
 code=run('sync.py')
 if code==0 and (backupper is None or backupper.poll() is not None):
  backupper=subprocess.Popen([PY,str(R/'scripts/backup_checkpoints.py')],cwd=R,stdout=open(O/'checkpoint_collector.log','a'),stderr=subprocess.STDOUT)
 if code==9:break
 if code:print('Sync failed; will retry without launching duplicate work',flush=True)
 elif len(list(O.glob('pilot_*_DONE.json')))==5 and not (O/'confirm_config.json').exists():
  if run('advance.py','--launch'):
   subprocess.run(['colab','stop','-s','b9-102c']);raise SystemExit('Advance failed')
 elif len(list(O.glob('confirm_*_DONE.json')))==7:
  p=subprocess.run(['colab','usage'],capture_output=True,text=True);(O/'usage_before_stop.txt').write_text(p.stdout+p.stderr)
  p=subprocess.run(['colab','stop','-s','b9-102c'],capture_output=True,text=True);(O/'stop.txt').write_text(p.stdout+p.stderr)
  json.dump({'stop_epoch':time.time(),'allocated_CU_estimate':a.get('prior_CU_estimate',0)+(time.time()-a['allocated_epoch'])/3600*1.54,'prior_CU_estimate':a.get('prior_CU_estimate',0),'accounting':'Sum of first allocation to logged termination and replacement allocation to stop, at 1.54 CU/hour'},open(O/'compute_accounting.json','w'),indent=2)
  run('validate.py');run('analyze.py');break
 if code==0 and (O/'remote_job_status.json').exists():
  job=json.load(open(O/'remote_job_status.json'))
  if not job['running'] and not (job['phase']=='pilot' and len(list(O.glob('pilot_*_DONE.json')))==5):
   subprocess.run(['colab','stop','-s','b9-102c']);json.dump({'reason':'Detached worker exited before completion','job':job,'stop_epoch':time.time()},open(O/'WORKER_FAILED.json','w'),indent=2);break
 time.sleep(60)
