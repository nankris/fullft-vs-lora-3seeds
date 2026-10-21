"""Detached, bounded-memory checkpoint transfer preparation on the named VM."""
import sys,pathlib,json,time
src=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
parts=[]
with src.open('rb') as f:
 i=0
 while block:=f.read(64*1024*1024):
  p=out/f'part.{i:04d}';p.write_bytes(block);parts.append({'path':str(p),'bytes':len(block)});i+=1
(out/'READY.json').write_text(json.dumps({'parts':parts,'bytes':sum(x['bytes'] for x in parts),'epoch':time.time()}))
