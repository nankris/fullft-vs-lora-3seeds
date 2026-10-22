import subprocess,pathlib
R=pathlib.Path('/content/fullft_lora')
print(subprocess.getoutput("ps -eo pid,stat,comm | tail -30"))
print([(p.name,p.stat().st_size) for p in R.glob('*log')])
for p in R.glob('*log'):
 if p.name!='run102d.log':print(p.name,p.read_text(errors='replace')[-1800:])
print('Snapshot mtime', (R/'snapshot102d.tar.gz').stat().st_mtime)
print('Seed33',[(p.name,p.stat().st_size) for p in (R/'results').glob('*s33*')])
