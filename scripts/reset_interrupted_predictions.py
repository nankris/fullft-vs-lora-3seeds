import pathlib,json,time
R=pathlib.Path('/content/fullft_lora/results')
for task in ['gsm','arc','emotion']:
 p=R/f'confirm_full_s11_{task}.jsonl'
 if p.exists():p.rename(R/f'archived_second_full_s11_{task}.jsonl')
print('Archived interrupted seed-11 outputs; retrained seed will evaluate all items afresh',time.time())
