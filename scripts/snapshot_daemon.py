import pathlib,time,subprocess
R=pathlib.Path('/content/exp102c')
while True:
 p=subprocess.run(['python',str(R/'remote_poll.py')],capture_output=True,text=True)
 with open(R/'snapshot_daemon.log','a') as f:f.write(p.stdout+p.stderr)
 if len(list((R/'results').glob('confirm_*_DONE.json')))==7:break
 time.sleep(30)
