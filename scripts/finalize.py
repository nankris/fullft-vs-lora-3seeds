"""Finalize only a complete, stopped experiment; preserve unsupported outcomes honestly."""
import pathlib,json,datetime,time,re,subprocess,sys
R=pathlib.Path(__file__).resolve().parents[1];O=R/'results';PY=sys.executable
assert len(list(O.glob('confirm_*_DONE.json')))==7,'All seven confirmatory evaluations required'
assert (O/'stop.txt').exists(),'Stop the named Colab session before finalizing'
p=subprocess.run(['colab','sessions'],capture_output=True,text=True,check=True)
(O/'sessions_final.txt').write_text(p.stdout+p.stderr)
assert '[fullft-lora]' not in p.stdout,'Named GPU session is still allocated; stop it first'
p=subprocess.run(['colab','usage'],capture_output=True,text=True,check=True);(O/'usage_after_stop.txt').write_text(p.stdout+p.stderr)
a=json.load(open(O/'compute_accounting.json'));assert a['allocated_CU_estimate']<6,a
for script in ['validate.py','audit_samples.py','pilot_report.py']:
 subprocess.run([PY,str(R/'scripts'/script)],check=True,cwd=R)
if not (O/'summary.json').exists():subprocess.run([PY,str(R/'scripts/analyze.py')],check=True,cwd=R)
t=json.load(open(O/'timing.json'));now=datetime.datetime.now(datetime.timezone.utc);start=datetime.datetime.fromisoformat(t['start_ist'])
train=sum(json.load(open(p))['seconds'] for p in O.glob('*_training.json'))/60
if (O/'interrupted_training_stats.json').exists():train+=json.load(open(O/'interrupted_training_stats.json'))['full_s11_second_allocation']['seconds']/60
ev={}
for logfile in sorted(O.glob('colab_*.log')):
 phase=logfile.stem
 if 'snapshot' in phase:continue
 for line in logfile.read_text(errors='replace').splitlines():
  m=re.search(r'EVAL (\S+) (\S+) \d+/\d+ seconds=([\d.]+)',line)
  if m:ev[(phase,m[1],m[2])]=max(ev.get((phase,m[1],m[2]),0),float(m[3]))
eval_min=sum(ev.values())/60;actual=(now-start).total_seconds()/60;writeup=max(0,(now.timestamp()-a['stop_epoch'])/60)
t.update(end_ist=now.astimezone(datetime.timezone(datetime.timedelta(hours=5,minutes=30))).isoformat(),actual_minutes=actual,GPU='NVIDIA L4',CU_estimate=a['allocated_CU_estimate'],stage_minutes={'setup':actual-train-eval_min-writeup,'GPU run':train,'eval':eval_min,'writeup':writeup},stage_accounting='Exclusive wall-time partition. GPU run sums training stats including checkpoints; eval sums logged task evaluation times; writeup is post-stop finalization; setup is remainder including queue, downloads, model loads, orchestration, recovery downtime and unobserved work from the pruned VM. Drafting concurrent with GPU execution is included in the running stage. First VM was pruned; lost unsynced work is included in allocation CU but cannot be reconstructed in stage logs.')
json.dump(t,open(O/'timing.json','w'),indent=2)
for script in ['report.py','blog.py']:
 subprocess.run([PY,str(R/'scripts'/script)],check=True,cwd=R)
print('Final artifacts complete; inspect figures and commit locally.')
