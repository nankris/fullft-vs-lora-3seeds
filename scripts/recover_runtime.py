"""Recover only this experiment after a logged runtime loss; keep cumulative CU."""
import pathlib,subprocess,json,time,re,datetime,tarfile,shutil,sys,os
R=pathlib.Path(__file__).resolve().parents[1];O=R/'results'
def call(a,timeout=90):
 p=subprocess.run(a,capture_output=True,text=True,timeout=timeout);print(p.stdout,p.stderr,flush=True)
 if p.returncode:raise RuntimeError(a)
 return p.stdout
session=call(['colab','sessions'])
assert '[fullft-lora]' not in session,'Use the existing runtime instead'
history=call(['colab','log','-s','fullft-lora']);(O/'session_history_latest.txt').write_text(history)
ends=re.findall(r'\[([^\]]+)\] EVENT: session_terminated',history);assert ends
end=datetime.datetime.strptime(ends[-1],'%Y-%m-%d %H:%M:%S').replace(tzinfo=datetime.timezone.utc).timestamp()
a=json.loads((O/'allocation.json').read_text());assert end>=a['allocated_epoch']
prior=a.get('prior_CU_estimate',0)+(end-a['allocated_epoch'])/3600*1.54
assert prior<5.5,'Insufficient budget for another recovery'
created=time.time();deadline=created+7200
while True:
 floor=float(pathlib.Path(os.environ.get('CU_FLOOR_FILE','cu_floor.txt')).read_text());usage=call(['colab','usage']);balance=float(re.search(r'balance:\s*([\d.]+)',usage)[1])
 if balance<=floor:time.sleep(900);continue
 attempt=time.time();p=subprocess.run(['colab','new','--gpu','L4','-s','fullft-lora'],capture_output=True,text=True);print(p.stdout,p.stderr,flush=True)
 if p.returncode==0:break
 if time.time()+300>deadline:raise RuntimeError('No slot after two hours')
 time.sleep(300)
try:
 index=1
 while (O/f'allocation_archive_{index}.json').exists():index+=1
 (O/f'allocation_archive_{index}.json').write_text(json.dumps(a,indent=2))
 a.update(prior_CU_estimate=prior,allocated_epoch=attempt-30,allocated_utc=datetime.datetime.fromtimestamp(attempt-30,datetime.timezone.utc).isoformat())
 (O/'allocation.json').write_text(json.dumps(a,indent=2))
 for p in O.glob('colab_*.log'):
  if p.name in ['colab_confirm_recovery.log','colab_snapshot_boot.log','colab_snapshot_daemon.log','colab_split_state.log']:p.rename(O/(p.stem+f'_allocation_{index}'+p.suffix))
 with tarfile.open(O/'restore.tar.gz','w:gz') as t:
  for p in O.glob('*.json*'):
   if p.name.startswith(('confirm_','pilot_')) or p.name=='samples.json':t.add(p,arcname='results/'+p.name)
 # A new kernel first creates the experiment directory. Heavy work remains detached.
 call(['colab','exec','-s','fullft-lora','-f',str(R/'scripts/remote_mkdir.py')])
 for name in ['worker.py','remote_poll.py','snapshot_daemon.py','split_state.py']:
  call(['colab','upload','-s','fullft-lora',str(R/'scripts'/name),'/content/fullft_lora/'+name])
 call(['colab','upload','-s','fullft-lora',str(O/'restore.tar.gz'),'/content/restore_checkpoints.tar.gz'])
 # Restore any finalized incomplete arm from bounded-memory checkpoint chunks.
 restored=[]
 for ck in (O/'checkpoint_backups').glob('*/READY.json'):
  tag=ck.parent.name
  if (O/f'confirm_{tag}_DONE.json').exists():continue
  meta=json.loads(ck.read_text())
  for part in meta['parts']:
   local=ck.parent/pathlib.Path(part['path']).name
   call(['colab','upload','-s','fullft-lora',str(local),'/content/'+tag+'_'+local.name])
  restored.append((tag,[('/content/'+tag+'_'+pathlib.Path(p['path']).name) for p in meta['parts']]))
 setup=R/'scripts/restore_checkpoints_remote.py'
 setup.write_text('import pathlib,shutil\nR=pathlib.Path("/content/fullft_lora/checkpoints")\nitems='+repr(restored)+'\nfor tag,parts in items:\n p=R/tag;p.mkdir(parents=True,exist_ok=True)\n with (p/"state.pt").open("wb") as out:\n  for part in parts:\n   with open(part,"rb") as src:shutil.copyfileobj(src,out,1024*1024)\n print("Restored",tag)\n')
 if restored:call(['colab','exec','-s','fullft-lora','--timeout','60','-f',str(setup)],timeout=80)
 call(['colab','exec','-s','fullft-lora','-f',str(R/'scripts/restore_remote.py')])
 call(['colab','exec','-s','fullft-lora','-f',str(R/'scripts/start_snapshot.py')])
 print('Recovery launched',a,flush=True)
except BaseException:
 subprocess.run(['colab','stop','-s','fullft-lora'])
 raise
