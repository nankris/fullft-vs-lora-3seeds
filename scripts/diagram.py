import json,pathlib
R=pathlib.Path(__file__).resolve().parents[1];els=[]
def shape(id,type,x,y,w,h,color='#e7f5ff',text=None):
 d=dict(id=id,type=type,x=x,y=y,width=w,height=h,angle=0,strokeColor='#1e1e1e',backgroundColor=color,fillStyle='hachure',strokeWidth=2,strokeStyle='solid',roughness=1,opacity=100,groupIds=[],frameId=None,roundness={'type':3},seed=len(els)+100,version=1,versionNonce=len(els)+300,isDeleted=False,boundElements=None,updated=1,link=None,locked=False)
 if type=='text':d.update(text=text,fontSize=18,baseline=h-5,fontFamily=1,textAlign='left',verticalAlign='top',containerId=None,originalText=text,autoResize=True,lineHeight=1.25,backgroundColor='transparent',roundness=None)
 if type=='arrow':d.update(points=[[0,0],[w,h]],lastCommittedPoint=None,startBinding=None,endBinding=None,startArrowhead=None,endArrowhead='arrow',backgroundColor='transparent')
 els.append(d)
def box(id,x,y,w,h,text,color):
 shape(id,'rectangle',x,y,w,h,color);shape(id+'-text','text',x+16,y+16,w-32,h-32,text=text)
shape('title','text',30,15,1150,30,text='Full FT vs LoRA: measure adaptation, retention, and answer format')
box('pilot',30,85,300,150,'PILOT: Qwen3-0.6B\n4 learning-rate recipes\n192 emotion validation items\nSelect LR before confirmation','#fff3bf')
box('frozen',30,340,300,185,'CONFIRM: Qwen3-1.7B\nFresh training + test items\nPlan: 3 paired seeds\n1,024 emotion training texts\nReport: 2 complete pairs\nSeed 33 incomplete (CU stop)','#e7f5ff')
box('full',415,275,270,105,'Full fine-tuning\nAll weights updated\n128 steps, FP32 weights','#ffe3e3')
box('lora',415,440,270,105,'LoRA, rank 16\nAll linear layers\n128 steps, FP32 adapters','#d3f9d8')
box('eval',790,275,350,185,'SAME evaluation items\n500 GSM8K math questions\n400 ARC-Easy questions\n600 emotion test texts\nNumeric parser + failure flags','#e7f5ff')
box('infer',790,510,350,100,'Paired seed + item bootstrap\n95% confidence intervals\nH1 gap | H2 format | H3 gain','#f3d9fa')
shape('a1','arrow',180,245,0,78)
shape('a2','arrow',345,395,55,-65)
shape('a3','arrow',345,420,55,65)
shape('a4','arrow',700,325,70,25)
shape('a5','arrow',700,490,70,-80)
shape('a6','arrow',965,470,0,27)
json.dump({'type':'excalidraw','version':2,'source':'https://excalidraw.com','elements':els,'appState':{'viewBackgroundColor':'#ffffff','gridSize':None},'files':{}},open(R/'figures/diagram.excalidraw','w'),indent=2)
