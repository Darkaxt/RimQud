"""Native proof correction: original foreground neck owns depth above the robe."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'local/limbless-pilot-v1/equipment/closed-shoulder-fits-v1'
jobs=json.loads((P/'controls.json').read_text())
old=json.loads((P/'native-recipe.json').read_text())
out=[]
for j in jobs[4:]:
    key=j['variant']
    tmp=Path('D:/Temp/rimqud-stage1-material-fits-20261023/closed-shoulders')/key
    dest=P/j['item']/key
    for f in ('south','east','north'):
        out.append(dict(id=key+'-gear-v3-'+f,method='workflow.stage',params=dict(source=str(dest/(f+'.png')),destination=str(tmp/('gear-v3-'+f+'.png')))))
    b=next(x for x in old if x['id']=='compose-closed-'+key)
    b=json.loads(json.dumps(b).replace('composition-','composition-v3-').replace('reopened-','reopened-v3-').replace('three-views.png','three-views-v3.png').replace('small-views.png','small-views-v3.png').replace('gear-','gear-v3-'))
    b['id']+='-v3'
    steps=[]
    for s in b['params']['steps']:
        if s.get('method')=='doc.save' and s['params']['path'].endswith('.psd'):
            f=Path(s['params']['path']).stem.split('-')[-1]
            pts=j['foreground_neck'].get(f)
            if pts:
                steps += [dict(method='doc.place',params=dict(path=str(tmp/('body-'+f+'.png')),fit=False,center=[256,384])),
                          dict(command='layer.setProps',params=dict(name='Original foreground long neck; independent body ownership')),
                          dict(command='layer.vectorMask.add',params=dict(path=dict(subpaths=[dict(closed=True,knots=[dict(anchor=q,**{'in':q,'out':q}) for q in pts])],fillRule='nonzero')))]
        steps.append(s)
    b['params']['steps']=steps
    out.append(b)
    for f in ['composition-v3-'+f+'.'+e for f in ('south','east','north') for e in ('png','psd')]+['three-views-v3.png','small-views-v3.png']:
        out.append(dict(id=key+'-deliver-v3-'+f,method='workflow.deliver',params=dict(source=str(tmp/f),destination=str(dest/f))))
(P/'native-robe-correction-recipe.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out))
