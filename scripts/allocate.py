"""Retry only fullft-lora; preserve the original two-hour slot deadline across restarts."""
import subprocess,time,pathlib,json,re,datetime,os
R=pathlib.Path(__file__).resolve().parents[1];O=R/'results'
def call(a):
 p=subprocess.run(a,capture_output=True,text=True);print(datetime.datetime.now(datetime.timezone.utc).isoformat(),a,p.stdout,p.stderr,flush=True);return p
state=O/'slot_wait.json'
if not state.exists():
 # The saved log records the first refusal before this resumed invocation.
 json.dump({'first_refusal_utc':'2026-10-18T22:57:36+00:00','deadline_epoch':datetime.datetime.fromisoformat('2026-10-19T00:57:36+00:00').timestamp(),'last_attempt_epoch':time.time()},open(state,'w'),indent=2)
w=json.load(open(state))
while time.time()<w['deadline_epoch']:
 time.sleep(max(0,min(300-(time.time()-w['last_attempt_epoch']),w['deadline_epoch']-time.time())))
 if time.time()>=w['deadline_epoch']:break
 floor=float(pathlib.Path(os.environ.get('CU_FLOOR_FILE','cu_floor.txt')).read_text())
 u=call(['colab','usage']);match=re.search(r'balance:\s*([\d.]+)',u.stdout)
 if u.returncode or not match:raise SystemExit('Cannot verify balance')
 balance=float(match[1])
 if balance<=floor:
  print('Floor reached; recheck in 15 minutes',flush=True);time.sleep(min(900,max(0,w['deadline_epoch']-time.time())));continue
 p=call(['colab','new','--gpu','L4','-s','fullft-lora']);w['last_attempt_epoch']=time.time();json.dump(w,open(state,'w'),indent=2)
 if p.returncode:continue
 json.dump({'allocated_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'allocated_epoch':time.time(),'balance_start':balance,'prior_usage':u.stdout,'max_CU':6,'assumed_L4_CU_hour':1.54},open(O/'allocation.json','w'),indent=2)
 try:
  tmp=R/'scripts'/'remote_mkdir.py';tmp.write_text("import os; os.makedirs('/content/fullft_lora/results',exist_ok=True)\n")
  if call(['colab','exec','-s','fullft-lora','-f',str(tmp)]).returncode:raise RuntimeError('mkdir failed')
  for local,remote in [(O/'samples.json','results/samples.json'),(R/'scripts/worker.py','worker.py')]:
   if call(['colab','upload','-s','fullft-lora',str(local),'/content/fullft_lora/'+remote]).returncode:raise RuntimeError('upload failed')
  if call(['colab','exec','-s','fullft-lora','-f',str(R/'scripts/bootstrap.py')]).returncode:raise RuntimeError('bootstrap failed')
 except BaseException:
  call(['colab','stop','-s','fullft-lora']);raise
 break
else:pass
if not (O/'allocation.json').exists():
 json.dump({'reason':'No L4 slot within original two-hour wait window','ended_epoch':time.time()},open(O/'NO_SLOT.json','w'),indent=2)
 print('No slot after two hours',flush=True)
