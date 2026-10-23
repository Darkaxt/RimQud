"""Native red coverage and foreground-neck exports, independent of body RGB."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'local/limbless-pilot-v1/equipment/closed-shoulder-fits-v1'
out=[]
def s(method,**params): return dict(method=method,params=params)
for job in json.loads((P/'controls.json').read_text()):
    key=job['variant']; tmp=Path('D:/Temp/rimqud-stage1-material-fits-20261023/closed-shoulders')/key; dst=P/job['item']/key
    steps=[]; files=[]
    for f in ('south','east','north'):
        gear=tmp/(('gear-v3-' if job['item']=='cloth-robe' else 'gear-')+f+'.png')
        name='ownership-'+f+'.png'; files.append(name)
        steps += [s('doc.open',path=str(gear)),dict(command='layer.layerStyle.colorOverlay',params=dict(color='#ff0000',opacity=100,blend='normal',add=False)),s('doc.save',path=str(tmp/name)),s('doc.close')]
        pts=job.get('foreground_neck',{}).get(f)
        if pts:
            steps += [s('doc.open',path=str(tmp/('body-'+f+'.png'))),dict(command='layer.vectorMask.add',params=dict(path=dict(subpaths=[dict(closed=True,knots=[dict(anchor=p,**{'in':p,'out':p}) for p in pts])],fillRule='nonzero'))),s('doc.save',path=str(tmp/('foreground-neck-'+f+'.png'))),dict(command='layer.layerStyle.colorOverlay',params=dict(color='#ff0000',opacity=100,blend='normal',add=False)),s('doc.save',path=str(tmp/('foreground-neck-red-'+f+'.png'))),s('doc.close')]
            files += ['foreground-neck-'+f+'.png','foreground-neck-red-'+f+'.png']
    out.append(dict(id='closed-ownership-'+key,method='batch',params=dict(steps=steps,stopOnError=True)))
    for name in files: out.append(dict(id=key+'-deliver-'+name,**s('workflow.deliver',source=str(tmp/name),destination=str(dst/name))))
(P/'native-ownership-recipe.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out))
