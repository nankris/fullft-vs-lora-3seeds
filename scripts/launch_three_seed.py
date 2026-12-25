import pathlib,subprocess,time,json,tarfile
R=pathlib.Path('/content/fullft_lora');R.mkdir(exist_ok=True)
with tarfile.open('/content/input-fullft.tar.gz') as t:t.extractall(R)
assert not subprocess.getoutput("pgrep -af '^python -u /content/fullft_lora/worker.py'")
command="set -e; python -m pip install -q 'transformers==4.57.1' 'peft==0.17.1' 'datasets==4.2.0' accelerate; python -m pip uninstall -y librosa torchvision torchaudio >/dev/null 2>&1 || true; python -u /content/fullft_lora/record_env_three_seed.py; python -u /content/fullft_lora/worker.py --phase confirm"
p=subprocess.Popen(['nohup','bash','-c',command],stdout=open(R/'run102d.log','a'),stderr=subprocess.STDOUT,start_new_session=True)
(R/'runner102d.json').write_text(json.dumps({'pid':p.pid,'started':time.time()}))
q=subprocess.Popen(['nohup','python','-u',str(R/'snapshot_three_seed.py')],stdout=open(R/'snapshot102d.log','a'),stderr=subprocess.STDOUT,start_new_session=True)
print('Detached worker',p.pid,'snapshot/watchdog',q.pid)
