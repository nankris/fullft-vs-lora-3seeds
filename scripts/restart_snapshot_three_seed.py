import pathlib,subprocess,json,time
R=pathlib.Path('/content/fullft_lora')
p=subprocess.Popen(['python3','-u',str(R/'snapshot_three_seed.py')],stdout=open(R/'snapshot102d.log','a'),stderr=subprocess.STDOUT,start_new_session=True)
print('Restarted snapshot/watchdog',p.pid)
(R/'results/snapshot_recovery102d.json').write_text(json.dumps({'epoch':time.time(),'pid':p.pid,'reason':'GNU tar status 1 on concurrently updated result directory killed original monitor; accept warning status and retry on errors; worker unchanged'},indent=2))
