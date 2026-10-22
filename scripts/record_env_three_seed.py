import importlib.metadata,json,pathlib,time,subprocess
r={'epoch':time.time(),'packages':{k:importlib.metadata.version(k) for k in ['torch','transformers','peft','datasets','accelerate']},'nvidia_smi':subprocess.getoutput('nvidia-smi')}
pathlib.Path('/content/fullft_lora/results/environment102d.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2),flush=True)
assert r['packages']['torch']=='2.11.0+cu130',r
