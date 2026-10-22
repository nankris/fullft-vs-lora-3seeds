"""Detached Colab worker. Restart same phase to resume steps and JSONL rows."""
import os,time,json,re,random,argparse,pathlib,gc,subprocess
os.environ['TOKENIZERS_PARALLELISM']='false'
os.environ['PYTORCH_CUDA_ALLOC_CONF']='expandable_segments:True'
import torch,numpy as np
from transformers import AutoTokenizer,AutoModelForCausalLM,Adafactor,set_seed
from peft import LoraConfig,get_peft_model
from huggingface_hub import model_info
P=argparse.ArgumentParser();P.add_argument('--phase',choices=['pilot','confirm'],required=True);args=P.parse_args()
R=pathlib.Path('/content/fullft_lora');O=R/'results';O.mkdir(exist_ok=True)
S=json.load(open(O/'samples.json'))[args.phase]
MODEL='Qwen/Qwen3-'+('0.6B' if args.phase=='pilot' else '1.7B')
meta=O/(args.phase+'_environment.json')
if meta.exists(): rev=json.load(open(meta))['revision']
else:
 rev=model_info(MODEL).sha
 import transformers,peft,datasets
 json.dump(dict(model=MODEL,revision=rev,torch=torch.__version__,transformers=transformers.__version__,peft=peft.__version__,datasets=datasets.__version__,gpu=torch.cuda.get_device_name(),start=time.time()),open(meta,'w'),indent=2)
tok=AutoTokenizer.from_pretrained(MODEL,revision=rev);tok.padding_side='left'
if tok.pad_token_id is None:tok.pad_token=tok.eos_token
labels=['sadness','joy','love','anger','fear','surprise']
def log(s):print(time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),s,flush=True)
def prompt(x,task):
 if task=='emotion': q='Identify the emotion expressed in the text. Choose sadness, joy, love, anger, fear, or surprise. Reply with a sentence naming the emotion.\nText: '+x['text']
 elif task=='gsm':q=x['question']+'\nSolve step by step. Finish with: Final answer: <number>.'
 else:q=x['question']+'\n'+'\n'.join(f'{a}. {b}' for a,b in zip(x['choices']['label'],x['choices']['text']))+'\nAnswer with the choice label.'
 p=tok.apply_chat_template([{'role':'user','content':q}],tokenize=False,add_generation_prompt=True,enable_thinking=False)
 return p+('The emotion is' if task=='emotion' else '')
def readrows(path):
 if not path.exists():return []
 rows=[]
 for line in path.read_text().splitlines():
  try: rows.append(json.loads(line))
  except json.JSONDecodeError:pass
 # repair any interrupted tail
 path.write_text(''.join(json.dumps(x)+'\n' for x in rows))
 return rows
def extract(s):
 s=s.replace(',','');num=r'[-+]?\d+(?:\.\d+)?(?:/\d+)?'
 for pattern in [r'\\boxed\{([^{}]+)\}',r'(?:final answer|answer)(?:\s+is)?\s*[:=]?\s*\$?('+num+')']:
  matches=re.findall(pattern,s,re.I)
  if matches:
   n=re.findall(num,matches[-1]);
   if n:return n[-1]
 n=re.findall(num,s);return n[-1] if n else None
def numeric(s):
 from fractions import Fraction
 try:return Fraction(str(s).replace('$','').replace(',','').strip())
 except:return None
@torch.inference_mode()
@torch.autocast('cuda',dtype=torch.bfloat16)
def evaluate(m,tag):
 m.zero_grad(set_to_none=True);m.eval();m.config.use_cache=True
 for task in ['emotion','arc','gsm']:
  path=O/f'{args.phase}_{tag}_{task}.jsonl';rows=readrows(path);done={x['id'] for x in rows}
  data=[x for x in S[task] if x['id'] not in done];start=time.time();n0=len(rows)
  batch=24 if task=='gsm' else 32
  for j in range(0,len(data),batch):
   xs=data[j:j+batch];ps=[prompt(x,task) for x in xs];inp=tok(ps,padding=True,return_tensors='pt').to('cuda')
   if task=='gsm':
    out=m.generate(**inp,max_new_tokens=384,do_sample=False,pad_token_id=tok.pad_token_id,eos_token_id=tok.eos_token_id)
    gens=out[:,inp.input_ids.shape[1]:]
   else: logits=m(**inp,logits_to_keep=1).logits[:,-1].float()
   with open(path,'a') as f:
    for k,x in enumerate(xs):
     row={'id':x['id'],'input_tokens':int(inp.attention_mask[k].sum()),'scored_output_tokens':1 if task!='gsm' else 0}
     if task=='gsm':
      ids=gens[k].tolist();eos=ids.index(tok.eos_token_id)+1 if tok.eos_token_id in ids else len(ids);ids=ids[:eos]
      text=tok.decode(ids,skip_special_tokens=True);pred=extract(text);cap=len(ids)>=384 and ids[-1]!=tok.eos_token_id
      no_num=pred is None;letter=bool(re.fullmatch(r'\s*[A-Fa-f][.!]?\s*',text))
      row.update(text=text,prediction=pred,answer=x['answer'],correct=pred is not None and numeric(pred)==numeric(x['answer']),output_tokens=len(ids),capped=cap,no_number=no_num,letter_only=letter,empty=not text.strip(),format_failure=no_num or cap or letter or not text.strip())
     else:
      ls=labels if task=='emotion' else x['choices']['label'];cs=[tok.encode((' ' if task=='emotion' else '')+z,add_special_tokens=False)[0] for z in ls]
      assert len(set(cs))==len(cs),(ls,cs)
      scores=logits[k,cs].tolist();pred=ls[int(np.argmax(scores))];ans=labels[x['label']] if task=='emotion' else x['answerKey']
      row.update(prediction=pred,answer=ans,correct=pred==ans,output_tokens=0,label_scores=scores)
     f.write(json.dumps(row)+'\n')
   log(f'EVAL {tag} {task} {min(j+batch,len(data))+n0}/{len(S[task])} seconds={time.time()-start:.1f}')
  rows=readrows(path);log(f'SCORE {tag} {task} n={len(rows)} acc={np.mean([x["correct"] for x in rows]):.6f}')
 m.config.use_cache=False

def load():
 m=AutoModelForCausalLM.from_pretrained(MODEL,revision=rev,torch_dtype=torch.float32,attn_implementation='sdpa').to('cuda');m.config.use_cache=False;return m

def train(m,method,lr,seed,tag):
 set_seed(seed)
 if method=='lora':m=get_peft_model(m,LoraConfig(r=16,lora_alpha=32,lora_dropout=0,target_modules='all-linear',task_type='CAUSAL_LM'))
 m.gradient_checkpointing_enable();m.enable_input_require_grads();m.train()
 opt=Adafactor([p for p in m.parameters() if p.requires_grad],lr=lr,relative_step=False,scale_parameter=False,warmup_init=False)
 ck=R/'checkpoints'/tag;ck.mkdir(parents=True,exist_ok=True);state=ck/'state.pt';startstep=0
 if state.exists():
  d=torch.load(state,weights_only=False,map_location='cpu');m.load_state_dict(d['model'],strict=False);opt.load_state_dict(d['optimizer']);startstep=d['step'];del d;gc.collect()
  for st in opt.state.values():
   for k,v in st.items():
    if torch.is_tensor(v):st[k]=v.cuda()
 trainset=list(S['train']);random.Random(seed).shuffle(trainset)
 examples=[]
 for x in trainset:
  p=prompt(x,'emotion');answer=' '+labels[x['label']]+'.'+tok.eos_token
  a=tok.encode(answer,add_special_tokens=False);q=tok.encode(p,add_special_tokens=False)[-(192-len(a)):];examples.append((q+a,[-100]*len(q)+a))
 t=time.time();torch.cuda.reset_peak_memory_stats();history=O/f'{args.phase}_{tag}_train.jsonl'
 for step in range(startstep,128):
  opt.zero_grad();losses=[]
  for k in range(4):
   group=[examples[(step*8+k*2+z)%len(examples)] for z in range(2)];n=max(len(a) for a,b in group)
   ids=torch.tensor([[tok.pad_token_id]*(n-len(a))+a for a,b in group],device='cuda');ys=torch.tensor([[-100]*(n-len(b))+b for a,b in group],device='cuda');mask=ids.ne(tok.pad_token_id)
   with torch.autocast('cuda',dtype=torch.bfloat16):loss=m(input_ids=ids,attention_mask=mask,labels=ys).loss
   (loss/4).backward();losses.append(float(loss.detach()))
  torch.nn.utils.clip_grad_norm_(m.parameters(),1.0);opt.step()
  with open(history,'a') as f:f.write(json.dumps(dict(step=step+1,loss=float(np.mean(losses)),elapsed=time.time()-t))+'\n')
  if (step+1)%16==0:log(f'TRAIN {tag} step={step+1}/128 loss={np.mean(losses):.5f} seconds={time.time()-t:.1f}')
  if (step+1)%32==0:
   sd={k:v.detach().cpu() for k,v in m.state_dict().items() if method=='full' or 'lora_' in k}
   torch.save(dict(step=step+1,model=sd,optimizer=opt.state_dict()),ck/'state.tmp');os.replace(ck/'state.tmp',state);del sd
 stats=dict(method=method,seed=seed,lr=lr,steps=128,train_input_tokens=sum(len(a) for a,b in examples),train_target_tokens=sum(sum(z!=-100 for z in b) for a,b in examples),seconds=time.time()-t,trainable=sum(p.numel() for p in m.parameters() if p.requires_grad),peak_gb=torch.cuda.max_memory_allocated()/1e9,resumed_from_step=startstep)
 previous=O/f'{args.phase}_{tag}_training.json'
 if startstep==128 and previous.exists():
  original=json.load(open(previous));stats['recovery_seconds']=stats['seconds'];stats['seconds']=original['seconds'];stats['peak_gb']=original['peak_gb'];stats['original_training_preserved']=True
 json.dump(stats,open(O/f'{args.phase}_{tag}_training.json','w'),indent=2)
 del opt;gc.collect();torch.cuda.empty_cache();return m

log(subprocess.getoutput('nvidia-smi'))
if args.phase=='pilot': arms=[('full',1e-5,7,'full_lr1e-5'),('full',5e-5,7,'full_lr5e-5'),('lora',5e-5,7,'lora_lr5e-5'),('lora',2e-4,7,'lora_lr2e-4')]
else:
 c=json.load(open(O/'confirm_config.json'));arms=[(a,c[a+'_lr'],s,f'{a}_s{s}') for s in [11,22,33] for a in ['full','lora']]
for method,lr,seed,tag in [('base',0,0,'base')]+arms:
 done=O/f'{args.phase}_{tag}_DONE.json'
 if done.exists():log('SKIP completed '+tag);continue
 log(f'BEGIN {args.phase} {tag}');m=load()
 if method!='base':m=train(m,method,lr,seed,tag)
 evaluate(m,tag);json.dump({'time':time.time()},open(done,'w'));del m;gc.collect();torch.cuda.empty_cache()
 # completed checkpoints unnecessary once raw predictions are durable
 import shutil
 if (R/'checkpoints'/tag).exists():shutil.rmtree(R/'checkpoints'/tag)
log('PHASE COMPLETE '+args.phase)
