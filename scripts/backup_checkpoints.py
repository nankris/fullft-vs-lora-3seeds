"""Resume bounded-memory downloads of finalized checkpoints, part by part."""
import pathlib,json,subprocess,time,os,concurrent.futures,fcntl,sys
R=pathlib.Path(__file__).resolve().parents[1];O=R/'results';backup=O/'checkpoint_backups';backup.mkdir(exist_ok=True)
lock=open(O/'.checkpoint_backup.lock','w')
try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
except BlockingIOError:sys.exit(0)
p=O/'checkpoint_inventory.json'
def download(part,target):
 dest=target/pathlib.Path(part['path']).name
 if dest.exists() and dest.stat().st_size==part['bytes']:return True
 cp=subprocess.run(['colab','download','-s','fullft-lora',part['path'],str(dest.with_name(dest.name+'.tmp'))],capture_output=True,text=True,timeout=50)
 if cp.returncode:print(cp.stdout,cp.stderr,flush=True);return False
 tmp=dest.with_name(dest.name+'.tmp')
 if tmp.stat().st_size!=part['bytes']:return False
 os.replace(tmp,dest);return True
if p.exists():
 for x in json.loads(p.read_text()):
  target=backup/x['tag'];target.mkdir(exist_ok=True)
  if (target/'READY.json').exists():continue
  with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
   complete=list(pool.map(lambda part:download(part,target),x.get('parts',[])))
  if complete and all(complete):
   (target/'READY.json').write_text(json.dumps(x,indent=2))
   with open(O/'checkpoint_backup_log.jsonl','a') as f:f.write(json.dumps(dict(tag=x['tag'],bytes=x['bytes'],download_epoch=time.time()))+'\n')
   print('Saved checkpoint',x['tag'],x['bytes'],flush=True)
