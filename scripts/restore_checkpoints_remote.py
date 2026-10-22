import pathlib,shutil
R=pathlib.Path("/content/fullft_lora/checkpoints")
items=[]
for tag,parts in items:
 p=R/tag;p.mkdir(parents=True,exist_ok=True)
 with (p/"state.pt").open("wb") as out:
  for part in parts:
   with open(part,"rb") as src:shutil.copyfileobj(src,out,1024*1024)
 print("Restored",tag)
