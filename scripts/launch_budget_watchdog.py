"""Install a detached deadline on this VM; local collector stops earlier at 5.8 CU."""
import pathlib,json,subprocess
R=pathlib.Path(__file__).resolve().parents[1];a=json.loads((R/'results/allocation.json').read_text())
deadline=a['allocated_epoch']+(5.9-a['prior_CU_estimate'])/1.54*3600
code='import time\nfrom google.colab import runtime\ndeadline='+repr(deadline)+'\nwhile time.time()<deadline:time.sleep(min(15,max(0,deadline-time.time())))\nprint("Budget deadline: release named VM",flush=True)\nruntime.unassign()\n'
launch=R/'scripts/launch_budget_watchdog_remote.py'
launch.write_text('import pathlib,subprocess,json,time\nR=pathlib.Path("/content/fullft_lora")\np=R/"watchdog.py";p.write_text('+repr(code)+')\nproc=subprocess.Popen(["nohup","python","-u",str(p)],stdout=open(R/"budget_watchdog.log","a"),stderr=subprocess.STDOUT,start_new_session=True)\n(R/"results/budget_watchdog.json").write_text(json.dumps({"deadline_epoch":'+repr(deadline)+',"CU_upper_estimate_deadline":5.9,"pid":proc.pid,"started":time.time()},indent=2))\nprint("Detached budget watchdog",proc.pid)\n')
subprocess.run(['colab','exec','-s','fullft-lora','--timeout','30','-f',str(launch)],check=True,timeout=45)
