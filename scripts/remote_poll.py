import os,subprocess,time,json,pathlib
R=pathlib.Path('/content/fullft_lora')
if not (R/'results/recovery_environment.json').exists():
 import importlib.metadata,sys
 (R/'results/recovery_environment.json').write_text(json.dumps({'python':sys.version,'packages':{x:importlib.metadata.version(x) for x in ['torch','transformers','peft','datasets']},'observed_epoch':time.time()},indent=2))
print(time.strftime('%Y-%m-%d %H:%M:%S UTC',time.gmtime()))
print(subprocess.getoutput('nvidia-smi --query-gpu=name,memory.used,utilization.gpu --format=csv'))
print(subprocess.getoutput("pgrep -af 'python.*worker.py'"))
runner=json.loads((R/'runner.json').read_text()) if (R/'runner.json').exists() else {}
state=subprocess.getoutput('ps -o stat= -p '+str(runner.get('pid',0))).strip()
runner.update(running=bool(state and not state.startswith('Z')),observed_epoch=time.time(),process_state=state)
(R/'results/remote_job_status.json').write_text(json.dumps(runner,indent=2))
print(runner)
for p in R.glob('*.log'):
 print(p.name);print('\n'.join(p.read_text(errors='replace').splitlines()[-7:]))
inventory=[]
for ck in (R/'checkpoints').glob('*/state.pt'):
 training=R/'results'/('confirm_'+ck.parent.name+'_training.json')
 if training.exists() and training.stat().st_mtime>=ck.stat().st_mtime:
  transfer=R/'transfer'/ck.parent.name;ready=transfer/'READY.json'
  if not transfer.exists():
   transfer.mkdir(parents=True)
   subprocess.Popen(['nohup','python',str(R/'split_state.py'),str(ck),str(transfer)],stdout=open(R/'split_state.log','a'),stderr=subprocess.STDOUT,start_new_session=True)
  if ready.exists():inventory.append(dict(tag=ck.parent.name,**json.loads(ready.read_text())))
(R/'results/checkpoint_inventory.json').write_text(json.dumps(inventory,indent=2))
subprocess.run(['tar','-czf',str(R/'snapshot.tmp.tar.gz'),'-C',str(R),'results']+[p.name for p in R.glob('*.log')],check=True)

os.replace(R/'snapshot.tmp.tar.gz',R/'snapshot.tar.gz')
