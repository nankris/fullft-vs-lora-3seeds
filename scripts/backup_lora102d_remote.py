import pathlib,subprocess
R=pathlib.Path('/content/exp102c')
code="""import pathlib,time,torch,shutil
r=pathlib.Path('/content/exp102c');p=r/'checkpoints/lora_s33/state.pt'
while True:
 if p.exists():
  try:
   d=torch.load(p,map_location='cpu',weights_only=False)
   if d['step']==128:
    shutil.copyfile(p,r/'lora_s33_final.pt');print('Backed up step 128',flush=True);break
  except Exception as e:print(type(e).__name__,flush=True)
 time.sleep(10)
"""
(R/'backup_lora102d.py').write_text(code)
p=subprocess.Popen(['nohup','python','-u',str(R/'backup_lora102d.py')],stdout=open(R/'backup_lora102d.log','a'),stderr=subprocess.STDOUT,start_new_session=True)
print('Detached adapter backup',p.pid)
