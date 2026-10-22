"""Orchestration for the three-seed run only. Source scientific scripts are untouched."""
import pathlib,json,time,subprocess,tarfile,sys
R=pathlib.Path(__file__).resolve().parents[1];O=R/'results';SESSION='fullft-lora-recovery'
def call(args,timeout=90):
 p=subprocess.run(args,capture_output=True,text=True,timeout=timeout)
 if p.returncode:raise RuntimeError(p.stdout+p.stderr)
 return p.stdout+p.stderr
if sys.argv[1]=='collect':
 u=call(['colab','usage']);print(u)
 with (O/'usage_checks_102d.log').open('a') as f:f.write(str(time.time())+'\n'+u+'\n')
 a=json.loads((O/'allocation_102d.json').read_text());cu=(time.time()-a['allocated_epoch'])/3600*a['CU_per_hour'];print('Allocation CU estimate',round(cu,4))
 if cu>5.8:
  print(call(['colab','stop','-s',SESSION]));raise SystemExit('Budget safety stop')
 try:print(call(['colab','exec','-s',SESSION,'--timeout','15','-f',str(R/'scripts/poll_three_seed.py')],25))
 except Exception as e:print('Kernel heartbeat failed; collecting independent snapshot:',type(e).__name__)
 print(call(['colab','download','-s',SESSION,'/content/fullft_lora/snapshot102d.tar.gz',str(O/'snapshot102d.tar.gz')],55))
 with tarfile.open(O/'snapshot102d.tar.gz') as t:
  for m in t.getmembers():
   if not m.isfile() or '..' in m.name:continue
   if m.name.startswith('results/'):(R/m.name).write_bytes(t.extractfile(m).read())
   elif '/' not in m.name and m.name.endswith('.log'):(O/('colab102d_'+m.name)).write_bytes(t.extractfile(m).read())
 (R/'figures/colab_run.txt').write_text('\n'.join(p.read_text(errors='replace') for p in O.glob('colab102d_*.log')))
