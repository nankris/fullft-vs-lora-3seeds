"""Create readable, hand-drawn setup diagram without changing copied source script."""
import pathlib,json
R=pathlib.Path(__file__).resolve().parents[1];E=[]
def el(kind,id,x,y,w,h,text=None,color='#e7f5ff'):
 d=dict(id=id,type=kind,x=x,y=y,width=w,height=h,angle=0,strokeColor='#25384a',backgroundColor=color,fillStyle='hachure',strokeWidth=2,strokeStyle='solid',roughness=1,opacity=100,groupIds=[],frameId=None,roundness={'type':3},seed=len(E)+100,version=1,versionNonce=len(E)+300,isDeleted=False,boundElements=None,updated=1,link=None,locked=False)
 if kind=='text':d.update(text=text,fontSize=18,fontFamily=1,textAlign='left',verticalAlign='top',containerId=None,originalText=text,autoResize=True,lineHeight=1.25,backgroundColor='transparent',roundness=None,baseline=h-5)
 if kind=='arrow':d.update(points=[[0,0],[w,h]],lastCommittedPoint=None,startBinding=None,endBinding=None,startArrowhead=None,endArrowhead='arrow',backgroundColor='transparent')
 E.append(d)
def box(id,x,y,w,h,text,color):
 el('rectangle',id,x,y,w,h,color=color);el('text',id+'t',x+18,y+18,w-36,h-36,text)
el('text','title',30,20,1100,30,'Complete the missing seed, keep the original test')
box('prior',30,95,320,155,'REUSE, unchanged\nQwen3-1.7B baseline\nPaired seeds 11 and 22\nRaw predictions from\nthe two-seed run','#e7f5ff')
box('inputs',30,330,320,190,'FIXED protocol from\nthe two-seed run\n1,024 emotion training texts\n500 math + 400 ARC items\n600 emotion test items\nSame parser and token cap','#fff3bf')
box('full',440,95,285,140,'SEED 33: full FT\n128 updates, LR 1e-5\nFP32 trainable weights\nNVIDIA L4','#ffe3e3')
box('lora',440,330,285,140,'SEED 33: LoRA\nRank 16, all-linear\n128 updates, LR 2e-4\nNVIDIA L4','#d3f9d8')
box('analysis',830,165,355,240,'ALL 3 PAIRED SEEDS\n10,000 bootstrap draws\nH1: math gap > 3.125 pp\nH2: valid-format math gap\nH3: task gains within +/-3 pp\nSeparate: capped = incorrect','#f3d9fa')
el('arrow','a',365,400,55,-220);el('arrow','b',365,430,55,-30)
el('arrow','c',740,165,70,70);el('arrow','d',740,400,70,-70)
el('arrow','e',300,95,0,-25);E[-1]['points']=[[0,0],[0,-25],[700,-25],[700,60]];E[-1]['width']=700;E[-1]['height']=85
(R/'figures/diagram.excalidraw').write_text(json.dumps(dict(type='excalidraw',version=2,source='https://excalidraw.com',elements=E,appState={'viewBackgroundColor':'#ffffff','gridSize':None},files={}),indent=2))
