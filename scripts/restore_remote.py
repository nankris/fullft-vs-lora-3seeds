import pathlib,tarfile,subprocess,time,json
R=pathlib.Path('/content/fullft_lora');R.mkdir(exist_ok=True)
with tarfile.open('/content/restore_checkpoints.tar.gz') as t:t.extractall(R)
command="set -e; python -m pip install -q 'transformers==4.57.1' 'peft==0.17.1' 'datasets==4.2.0' accelerate; python -m pip uninstall -y librosa torchvision torchaudio >/dev/null 2>&1 || true; python -u /content/fullft_lora/worker.py --phase confirm"
p=subprocess.Popen(['nohup','bash','-c',command],stdout=open(R/'confirm_recovery.log','a'),stderr=subprocess.STDOUT,start_new_session=True)
(R/'runner.json').write_text(json.dumps({'pid':p.pid,'phase':'confirm','started':time.time()}))
print('Detached recovery pid',p.pid)
