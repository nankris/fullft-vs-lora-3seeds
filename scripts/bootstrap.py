import os,subprocess,pathlib,time,json
r=pathlib.Path('/content/fullft_lora');r.mkdir(exist_ok=True)
# A detached shell performs installation and GPU execution. Kernel request returns immediately.
command="set -e; python -m pip install -q 'transformers==4.57.1' 'peft==0.17.1' 'datasets==4.2.0' accelerate; python -m pip uninstall -y librosa torchvision torchaudio >/dev/null 2>&1 || true; python -u /content/fullft_lora/worker.py --phase pilot"
p=subprocess.Popen(['nohup','bash','-c',command],stdout=open(r/'pilot.log','a'),stderr=subprocess.STDOUT,start_new_session=True)
(r/'runner.json').write_text(json.dumps({'pid':p.pid,'phase':'pilot','started':time.time()}))
print({'pid':p.pid,'started':time.time()})
