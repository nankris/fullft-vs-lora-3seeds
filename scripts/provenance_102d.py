import pathlib,json,hashlib
R=pathlib.Path(__file__).resolve().parents[1];O=R/'results'
original=json.loads((O/'provenance/source_script_sha256.json').read_text())
for p,h in original.items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in O.glob('confirm_*') if not p.name.startswith(('confirm_full_s33','confirm_lora_s33'))}
files['samples.json']=hashlib.sha256((O/'samples.json').read_bytes()).hexdigest()
(O/'provenance/reused_file_sha256.json').write_text(json.dumps(files,indent=2))
print('Verified unchanged source scripts; hashed reused inputs/results')
