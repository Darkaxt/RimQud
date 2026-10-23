"""Prepare native PhotoCraft commands; never edit raster pixels here."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'local/limbless-pilot-v1/equipment/closed-shoulder-fits-v1'
TMP = Path('D:/Temp/rimqud-stage1-material-fits-20261023/closed-shoulders')


def main():
    requests = []
    def step(method, **params):
        return dict(method=method, params=params)
    for job in json.loads((OUT/'controls.json').read_text()):
        key = job['variant']
        dst = OUT/job['item']/key
        tmp = TMP/key
        tmp.mkdir(parents=True, exist_ok=True)
        for face, body in job['source_views'].items():
            for label, source in [('body', ROOT/body['path']), ('gear', dst/(face+'.png'))]:
                requests.append(dict(id=f'stage-closed-{key}-{face}-{label}', **step('workflow.stage', source=str(source), destination=str(tmp/f'{label}-{face}.png'))))
        steps = []
        for face in ('south', 'east', 'north'):
            steps += [step('doc.new', width=512, height=768, background='transparent', name=f'{key} closed garment {face}'),
                      step('doc.place', path=str(tmp/f'body-{face}.png'), fit=False, center=[256,384]),
                      dict(command='layer.setProps', params=dict(name='Unchanged restored source body')),
                      step('doc.place', path=str(tmp/f'gear-{face}.png'), fit=False, center=[256,384]),
                      dict(command='layer.setProps', params=dict(name='Separate closed shoulder garment')),
                      step('doc.save', path=str(tmp/f'composition-{face}.psd')),
                      step('doc.save', path=str(tmp/f'composition-{face}.png')),
                      step('doc.close'), step('doc.open', path=str(tmp/f'composition-{face}.psd')),
                      step('doc.save', path=str(tmp/f'reopened-{face}.png')), step('doc.close')]
        steps += [step('doc.new', width=1536, height=512, background='transparent', name=key+' closed garment views')]
        for i, face in enumerate(('south','east','north')):
            steps += [step('doc.place', path=str(tmp/f'composition-{face}.png'), fit=False, center=[256+512*i,128])]
        steps += [step('doc.save', path=str(tmp/'three-views.png')), step('doc.render', path=str(tmp/'small-views.png'), maxSide=448), step('doc.close')]
        requests.append(dict(id='compose-closed-'+key, method='batch', params=dict(steps=steps, stopOnError=True)))
        for name in [f'composition-{f}.{ext}' for f in ('south','east','north') for ext in ('psd','png')]+['three-views.png','small-views.png']:
            requests.append(dict(id='deliver-closed-'+key+'-'+name.replace('.','-'), **step('workflow.deliver', source=str(tmp/name), destination=str(dst/name))))
    (OUT/'native-recipe.json').write_text(json.dumps(requests, indent=2)+'\n')
    print(json.dumps(requests))


if __name__ == '__main__':
    main()
