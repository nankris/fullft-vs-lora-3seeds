"""Resumable local collector; GPU worker and watchdog are independent on the VM."""
import pathlib,time,json,subprocess,sys
R=pathlib.Path(__file__).resolve().parents[1];O=R/'results'
while True:
 try:
  p=subprocess.run([sys.executable,str(R/'scripts/manage_three_seed.py'),'collect'],capture_output=True,text=True,timeout=160)
  with (O/'monitor102d.log').open('a') as f:f.write(time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())+'\n'+p.stdout+p.stderr+'\n')
  job=json.loads((O/'job102d.json').read_text()) if (O/'job102d.json').exists() else {}
  done=all((O/f'confirm_{m}_s33_DONE.json').exists() for m in ['full','lora'])
  fresh=time.time()-job.get('epoch',0)<120
  if p.returncode==0 and fresh and (done or not job.get('running',True)):
   # One final snapshot after completion, then release this session only.
   time.sleep(27)
   subprocess.run([sys.executable,str(R/'scripts/manage_three_seed.py'),'collect'],stdout=open(O/'final_collect102d.txt','w'),stderr=subprocess.STDOUT,timeout=160)
   u=subprocess.run(['colab','usage'],capture_output=True,text=True,timeout=45);(O/'usage_before_stop102d.txt').write_text(u.stdout+u.stderr)
   s=subprocess.run(['colab','stop','-s','fullft-lora-recovery'],capture_output=True,text=True,timeout=60);(O/'stop102d.txt').write_text(s.stdout+s.stderr)
   if s.returncode:raise RuntimeError('Stop failed')
   a=json.loads((O/'allocation_102d.json').read_text());end=time.time();a.update(stopped_epoch=end,CU_used_estimate=(end-a['allocated_epoch'])/3600*a['CU_per_hour'],finished=done,note_cost='Conservative allocation duration times observed 1.54 CU/hour, including provisioning; historic #102c compute excluded')
   (O/'compute102d.json').write_text(json.dumps(a,indent=2))
   print('COMPLETE' if done else 'FAILED',a,flush=True);break
 except Exception as e:
  with (O/'monitor102d.log').open('a') as f:f.write(repr(e)+'\n')
 time.sleep(45)
