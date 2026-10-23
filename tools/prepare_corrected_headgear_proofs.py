"""Prepare native PhotoCraft compositions of corrected hats on immutable heads."""
from pathlib import Path
import json,sys
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'local/limbless-pilot-v1/equipment/current-head-fits-v5'
TMP=Path('D:/Temp/rimqud-stage1-review-fixes-20261023/headgear-v5')
def s(method,**params):return dict(method=method,params=params)
def cmd(command,**params):return dict(command=command,params=params)
requests=[]
for r in json.loads((BASE/'receipt.json').read_text()):
    key=r['head']['key'];tmp=TMP/key;tmp.mkdir(parents=True,exist_ok=True)
    dest=BASE/'wide-brimmed-hat'/key
    for f in ['south','east','north']:
        v=r['head']['views'][f];p=ROOT/v['source']['path'];w,h=Image.open(p).size
        for label,src in [('head',p),('full',dest/(f+'.png')),('visible',dest/('visible-'+f+'.png'))]:
            requests.append(dict(id=key+'-'+f+'-'+label,**s('workflow.stage',source=str(src),destination=str(tmp/(label+'-'+f+'.png')))))
        steps=[s('doc.new',width=512,height=512,background='transparent',name=key+' hat '+f),s('doc.place',path=str(tmp/('full-'+f+'.png')),fit=False,center=[256,256]),cmd('layer.setProps',name='Complete fitted hat behind head'),s('doc.place',path=str(tmp/('head-'+f+'.png')),fit=False,center=[w/2,h/2]),cmd('layer.setProps',name='Exact unchanged destination head'),cmd('edit.transform',matrix=[v['scale'],0,0,v['scale'],*v['translation']],interpolation='bicubic'),s('doc.place',path=str(tmp/('visible-'+f+'.png')),fit=False,center=[256,256]),cmd('layer.setProps',name='Actual fitted front hat visibility'),s('doc.save',path=str(tmp/('composition-'+f+'.psd'))),s('doc.save',path=str(tmp/('composition-'+f+'.png'))),s('doc.close'),s('doc.open',path=str(tmp/('composition-'+f+'.psd'))),s('doc.save',path=str(tmp/('reopened-'+f+'.png'))),s('doc.close')]
        requests.append(dict(id=key+'-'+f+'-compose',method='batch',params=dict(steps=steps,stopOnError=True)))
        for name in ['composition-'+f+'.png','composition-'+f+'.psd','reopened-'+f+'.png']:
            requests.append(dict(id=key+'-deliver-'+name,**s('workflow.deliver',source=str(tmp/name),destination=str(dest/name))))
    steps=[s('doc.new',width=1536,height=512,background='transparent',name=key+' hat all views')]
    for i,f in enumerate(['south','east','north']):steps.append(s('doc.place',path=str(tmp/('composition-'+f+'.png')),fit=False,center=[256+512*i,256]))
    steps += [s('doc.save',path=str(tmp/'three-views.png')),s('doc.render',path=str(tmp/'small-views.png'),maxSide=750),s('doc.close')]
    requests.append(dict(id=key+'-sheet',method='batch',params=dict(steps=steps,stopOnError=True)))
    for name in ['three-views.png','small-views.png']:
        requests.append(dict(id=key+'-deliver-'+name,**s('workflow.deliver',source=str(tmp/name),destination=str(dest/name))))
(BASE/'native-recipe.json').write_text(json.dumps(requests,indent=2)+'\n')
print('\n'.join(json.dumps(r,separators=(',',':')) for r in requests))
if '--close-workflow' in sys.argv:
    print(json.dumps(dict(id='headgear-documents',method='session.list',params={})))
    print(json.dumps(dict(id='headgear-jobs',method='jobs.list',params={})))
    print(json.dumps(dict(id='headgear-end',method='workflow.end',params={})))
