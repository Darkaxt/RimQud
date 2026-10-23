"""Fixed-world-scale native body-only sheets for final source-fidelity review."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'local/limbless-pilot-v1'
P=BASE/'stage1-authoring-v1'; P.mkdir(exist_ok=True)
TMP=Path('D:/Temp/rimqud-stage1-material-fits-20261023/body-source-review'); TMP.mkdir(exist_ok=True)
out=[]
groups={}
for b in json.loads((BASE/'equipment/current-fits-v1/bodies.json').read_text()):
    group='human-fixtures' if b['family']=='human' else b['family']+'-'+b['sex']
    groups.setdefault(group,[]).append(b)
for group,bodies in groups.items():
    steps=[dict(method='doc.new',params=dict(width=3072,height=1536,background='transparent',name=group+' same world scale body views'))]
    for col,b in enumerate(bodies):
        assert b['world_pixels']==330
        for row,f in enumerate(('south','east','north')):
            path=TMP/(b['key']+'-'+f+'.png')
            out.append(dict(id='body-sheet-'+b['key']+'-'+f,method='workflow.stage',params=dict(source=str(ROOT/b['views'][f]['body']['path']),destination=str(path))))
            steps.append(dict(method='doc.place',params=dict(path=str(path),fit=False,center=[384+768*col,184+512*row])))
    steps += [dict(method='doc.save',params=dict(path=str(TMP/(group+'.png')))),dict(method='doc.render',params=dict(path=str(TMP/(group+'-small.png')),maxSide=768)),dict(method='doc.close',params={})]
    out.append(dict(id='body-sheet-'+group,method='batch',params=dict(steps=steps,stopOnError=True)))
    for f in (group+'.png',group+'-small.png'): out.append(dict(id='deliver-body-sheet-'+f,method='workflow.deliver',params=dict(source=str(TMP/f),destination=str(P/f))))
(P/'body-sheet-recipe.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out))
