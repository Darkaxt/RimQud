"""Native proof assembly for remaining Stage1 unchanged-source comparisons."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'local/limbless-pilot-v1/equipment'
TMP=Path('D:/Temp/rimqud-stage1-material-fits-20261023')
out=[]
def s(method,**params): return dict(method=method,params=params)
def batch(key,steps): out.append(dict(id=key,method='batch',params=dict(steps=steps,stopOnError=True)))
def deliver(src,dst): out.append(dict(id='final-'+str(len(out)),**s('workflow.deliver',source=str(src),destination=str(dst))))
for key in ('dromad-male-standard','dromad-male-fat'):
    tmp=TMP/'closed-shoulders'/key; dst=BASE/'closed-shoulder-fits-v1/cloth-robe'/key
    steps=[s('doc.new',width=1536,height=576,background='transparent',name=key+' full neck and robe')]
    for i,f in enumerate(('south','east','north')): steps += [s('doc.place',path=str(tmp/('composition-v3-'+f+'.png')),fit=False,center=[256+512*i,192])]
    steps += [s('doc.save',path=str(tmp/'three-views-final.png')),s('doc.render',path=str(tmp/'small-views-final.png'),maxSide=448),s('doc.close')]
    batch(key+'-unclipped-sheet',steps)
    for f in ('three-views-final.png','small-views-final.png'): deliver(tmp/f,dst/f)
key='human-male-standard'; item='steel-war-hammer-two-handed'
tmp=TMP/'current-weapons'/key/item; dst=BASE/'current-weapon-fits-v2'/key/item
steps=[s('doc.new',width=4096,height=2048,background='transparent',name='Complete two-hand fixture, fixed frame')]
for row,p in enumerate(('idle','combat')):
    for col,f in enumerate(('south','east','north','west')): steps += [s('doc.place',path=str(tmp/(p+'-'+f+'.png')),fit=False,center=[512+1024*col,512+1024*row])]
steps += [dict(command='image.imageSize',params=dict(width=2048,height=1024,resample='lanczos')),s('doc.save',path=str(tmp/'pose-views-full.png')),s('doc.render',path=str(tmp/'small-poses-full.png'),maxSide=640),s('doc.close')]
batch('unclipped-two-hand-sheet',steps)
for f in ('pose-views-full.png','small-poses-full.png'): deliver(tmp/f,dst/f)
dst=BASE/'current-sandal-fits-v1'; dst.mkdir(exist_ok=True)
for ent in json.loads((ROOT/'art/pilot/limbless-v1/equipment/sandals/model-index-v2.json').read_text()):
    rec=json.loads((ROOT/ent['path']).read_text()); key=rec['variant']
    tmp=TMP/'sandals'/key; tmp.mkdir(parents=True,exist_ok=True); dest=dst/key; dest.mkdir(exist_ok=True)
    for f in ('south','east','north'):
        for label,src in [('body',ROOT/f'local/limbless-pilot-v1/bodies/human-fixtures/{key}/body-{f}.png'),('gear',ROOT/next(x for x in rec['renders'] if x['facing']==f)['visible']['path'])]:
            out.append(dict(id='sandal-'+key+'-'+f+'-'+label,**s('workflow.stage',source=str(src),destination=str(tmp/(label+'-'+f+'.png')))))
    steps=[]
    for f in ('south','east','north'):
        steps += [s('doc.new',width=512,height=768,background='transparent',name=key+' sandals '+f),s('doc.place',path=str(tmp/('body-'+f+'.png')),fit=False,center=[256,384]),dict(command='layer.setProps',params=dict(name='Original restored headless adult body')),s('doc.place',path=str(tmp/('gear-'+f+'.png')),fit=False,center=[256,384]),dict(command='layer.setProps',params=dict(name='Separate source sandals, no added feet')),s('doc.save',path=str(tmp/('composition-'+f+'.psd'))),s('doc.save',path=str(tmp/('composition-'+f+'.png'))),s('doc.close'),s('doc.open',path=str(tmp/('composition-'+f+'.psd'))),s('doc.save',path=str(tmp/('reopened-'+f+'.png'))),s('doc.close')]
    steps += [s('doc.new',width=1536,height=512,background='transparent',name=key+' sandal facings')]
    for i,f in enumerate(('south','east','north')): steps += [s('doc.place',path=str(tmp/('composition-'+f+'.png')),fit=False,center=[256+i*512,128])]
    steps += [s('doc.save',path=str(tmp/'three-views.png')),s('doc.render',path=str(tmp/'small-views.png'),maxSide=448),s('doc.close')]
    batch('sandals-'+key,steps)
    for name in ['composition-'+f+'.'+e for f in ('south','east','north') for e in ('png','psd')]+['three-views.png','small-views.png']: deliver(tmp/name,dest/name)
(BASE/'stage1-final-proof-recipe.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out))
