import pathlib,subprocess,time,json,tarfile
R=pathlib.Path('/content/exp102c');R.mkdir(exist_ok=True)
with tarfile.open('/content/input102d.tar.gz') as t:t.extractall(R)
assert not subprocess.getoutput("pgrep -af '^python -u /content/exp102c/worker.py'")
command="set -e; python -m pip install -q 'transformers==4.57.1' 'peft==0.17.1' 'datasets==4.2.0' accelerate; python -m pip uninstall -y librosa torchvision torchaudio >/dev/null 2>&1 || true; python -u /content/exp102c/record_env102d.py; python -u /content/exp102c/worker.py --phase confirm"
p=subprocess.Popen(['nohup','bash','-c',command],stdout=open(R/'run102d.log','a'),stderr=subprocess.STDOUT,start_new_session=True)
(R/'runner102d.json').write_text(json.dumps({'pid':p.pid,'started':time.time()}))
q=subprocess.Popen(['nohup','python','-u',str(R/'snapshot102d.py')],stdout=open(R/'snapshot102d.log','a'),stderr=subprocess.STDOUT,start_new_session=True)
print('Detached worker',p.pid,'snapshot/watchdog',q.pid)
