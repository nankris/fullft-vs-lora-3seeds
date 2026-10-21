"""Incremental local sync and budget watchdog. Resume after reboot with this script."""
import pathlib,subprocess,time,json
R=pathlib.Path(__file__).resolve().parents[1]
while True:
 a=json.load(open(R/'results/allocation.json'));cu=(time.time()-a['allocated_epoch'])/3600*1.54
 if cu>=5.8:
  subprocess.run(['colab','stop','-s','b9-102c']);(R/'results/BUDGET_STOP.json').write_text(json.dumps({'utc':time.time(),'allocation_CU_upper_estimate':cu}));break
 p=subprocess.run(['/workspace/tools/mlenv/bin/python',str(R/'scripts/sync.py')],capture_output=True,text=True)
 with open(R/'results/monitor.log','a') as f:f.write(time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())+'\n'+p.stdout+p.stderr+'\n')
 if p.returncode:print('Sync failed; inspect session and log',flush=True)
 completed=len(list((R/'results').glob('confirm_*_DONE.json')))
 print(f'{time.strftime("%H:%M:%S",time.gmtime())} CU upper estimate={cu:.3f}; completed confirmation models={completed}/7',flush=True)
 if completed==7:break
 time.sleep(120)
