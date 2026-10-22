import importlib.metadata,json,pathlib,time,subprocess
d={"observed_epoch":time.time(),"stage":"after dependency installation, during worker training","packages":{x:importlib.metadata.version(x) for x in ["torch","transformers","peft","datasets"]},"gpu":subprocess.getoutput("nvidia-smi --query-gpu=name --format=csv,noheader")}
pathlib.Path("/content/fullft_lora/results/recovery_environment_fourth_ready.json").write_text(json.dumps(d,indent=2))
print(json.dumps(d))
