import pathlib,time,subprocess,json,os
from google.colab import runtime
R=pathlib.Path('/content/fullft_lora');a=json.loads((R/'results/allocation_102d.json').read_text());deadline=a['allocated_epoch']+5.8/a['CU_per_hour']*3600
while True:
 if time.time()>deadline:
  print('5.8 CU budget watchdog release',flush=True);runtime.unassign();break
 runner=json.loads((R/'runner102d.json').read_text());state=subprocess.getoutput('ps -o stat= -p '+str(runner['pid'])).strip()
 (R/'results/job102d.json').write_text(json.dumps({'epoch':time.time(),'process_state':state,'running':bool(state and not state.startswith('Z')),'completed':[p.name for p in (R/'results').glob('confirm_*_DONE.json')],'budget_deadline':deadline},indent=2))
 packed=subprocess.run(['tar','-czf',str(R/'snapshot102d.tmp.tar.gz'),'-C',str(R),'results','run102d.log'])
 if packed.returncode in (0,1):os.replace(R/'snapshot102d.tmp.tar.gz',R/'snapshot102d.tar.gz')
 else:print('Snapshot tar failure',packed.returncode,flush=True)
 time.sleep(25)
