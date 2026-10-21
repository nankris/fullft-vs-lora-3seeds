import subprocess,time,pathlib,json
R=pathlib.Path('/content/exp102c')
# Check for an existing worker first, so retries cannot duplicate GPU jobs.
existing=subprocess.getoutput("pgrep -af '^python(3([.][0-9]+)?)? -u /content/exp102c/worker.py'")
if existing:raise RuntimeError('Worker already running: '+existing)
p=subprocess.Popen(['nohup','python','-u',str(R/'worker.py'),'--phase','confirm'],stdout=open(R/'confirm.log','a'),stderr=subprocess.STDOUT,start_new_session=True)
(R/'runner.json').write_text(json.dumps({'pid':p.pid,'phase':'confirm','started':time.time()}))
print({'pid':p.pid,'phase':'confirm','started':time.time()})
