import subprocess,pathlib,time,json
R=pathlib.Path('/content/fullft_lora')
p=subprocess.Popen(['nohup','python','-u',str(R/'snapshot_daemon.py')],stdout=open(R/'snapshot_boot.log','a'),stderr=subprocess.STDOUT,start_new_session=True)
print('Snapshot daemon',p.pid)
print(subprocess.getoutput('nvidia-smi --query-gpu=name,utilization.gpu --format=csv'))
