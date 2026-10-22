import pathlib,subprocess,json,time
R=pathlib.Path("/content/fullft_lora")
p=R/"watchdog.py";p.write_text('import time\nfrom google.colab import runtime\ndeadline=1792393967.136049\nwhile time.time()<deadline:time.sleep(min(15,max(0,deadline-time.time())))\nprint("Budget deadline: release named VM",flush=True)\nruntime.unassign()\n')
proc=subprocess.Popen(["nohup","python","-u",str(p)],stdout=open(R/"budget_watchdog.log","a"),stderr=subprocess.STDOUT,start_new_session=True)
(R/"results/budget_watchdog.json").write_text(json.dumps({"deadline_epoch":1792393967.136049,"CU_upper_estimate_deadline":5.9,"pid":proc.pid,"started":time.time()},indent=2))
print("Detached budget watchdog",proc.pid)
