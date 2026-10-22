import pathlib,subprocess,time,json
R=pathlib.Path('/content/fullft_lora')
print(subprocess.getoutput('nvidia-smi --query-gpu=name,memory.used,utilization.gpu --format=csv'))
print(subprocess.getoutput("pgrep -af 'worker.py'"))
p=R/'run102d.log'
print('\n'.join(p.read_text(errors='replace').splitlines()[-9:]) if p.exists() else 'No log yet')
print('DONE', [p.name for p in (R/'results').glob('confirm_*_DONE.json')])
