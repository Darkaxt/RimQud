"""Verify the seven remaining torso edits and publish all sixteen body sets."""
import copy
import html
import json
import math
import os

import numpy as np
from PIL import Image
from scipy.ndimage import label

from build_photocraft_body_fit_review import ROOT, ROUND, read, save, ref, rgba, same_visible

OUT = ROUND / 'photocraft-lean-v2'
PRIOR = ROUND / 'photocraft-lean-v1'
BASE = ROUND / 'photocraft-fit-v3'


def href(path):
    return html.escape(os.path.relpath(path, OUT).replace('\\', '/'))


def rotated_socket(point, selection):
    x, y = point
    cx, cy = selection['center']
    rx, ry = selection['radii']
    def smooth(t):
        t = max(0, min(1, t))
        return t*t*(3-2*t)
    radius = math.hypot((x-cx)/rx, (y-cy)/ry)
    weight = smooth((1.6-radius)/.6)
    if 'lower_taper_y' in selection:
        weight *= (1-smooth((y-540)/35))*smooth((x-210)/35)
    angle = math.radians(13)*weight
    px, py = selection['pivot']
    return [round(px+math.cos(angle)*(x-px)-math.sin(angle)*(y-py), 3),
            round(py+math.sin(angle)*(x-px)+math.cos(angle)*(y-py), 3)]


def main():
    construction = read(OUT / 'native-construction.json')
    previous = read(PRIOR / 'verification.json')
    changes = {c['variant']: copy.deepcopy(c) for c in previous['views']}
    # Accepted outputs are retained byte-for-byte, including their inspected proofs.
    for item in changes.values():
        for name in ['body', 'editable', 'before']:
            assert ref(ROOT / item[name]['path'])['sha256'] == item[name]['sha256']
    new_checks = []
    for record in construction['records']:
        job = record['job']
        key = job['variant']
        source = ROOT / job['source']['path']
        assert ref(source)['sha256'] == job['source']['sha256']
        png = OUT / key / 'body-east.png'
        old, pixels = rgba(source), rgba(png)
        assert np.array_equal(pixels, rgba(OUT / 'verification' / f'{key}-reopened.png'))
        assert same_visible(old, rgba(OUT / 'verification' / f'{key}-original.png'))
        assert same_visible(old[615:], pixels[615:]), (key, 'knees altered')
        assert same_visible(old[:, :153], pixels[:, :153]), (key, 'rear altered')
        components, _ = label(pixels[:, :, 3] > 128)
        assert (np.bincount(components.ravel())[1:] > 8).sum() == 1
        box = Image.open(png).getchannel('A').getbbox()
        assert box[3] == Image.open(source).getchannel('A').getbbox()[3]
        assert min(box[:2]) > 1 and max(box[2:]) < 767
        item = dict(variant=key, before=job['source'], body=ref(png),
                    editable=ref(png.with_suffix('.psd')), operation=record['selection'],
                    reopened_rgba_exact=True, hidden_original_visible_pixels_exact=True,
                    rear_and_lowest_knee_pixels_exact=True, contact_preserved=True,
                    connected=True, unclipped=True)
        new_checks.append(item)
        changes[key] = item
    assert len(changes) == 16 and len(new_checks) == 7
    models = read(BASE / 'body-review-index.json')
    coverage = read(BASE / 'coverage.json')
    original_facings = 0
    for model in models:
        key = model['key']
        item = changes[key]
        for face, view in model['views'].items():
            assert ref(ROOT / view['body']['path'])['sha256'] == view['body']['sha256']
            original_facings += 1
        entry = next(e for e in coverage['variants'] if e['canonical_variant'] == key)
        original_model = read(ROOT / entry['current_model']['path'])
        view = model['views']['east']
        before = copy.deepcopy(view)
        socket = view.get('authored_neck_socket', original_model.get('neck', [384, 330]))
        if key.startswith('dromad'):
            a,b,c,d,e,f = item['operation']['matrix']
            socket = [round(a*socket[0]+c*socket[1]+e, 3),
                      round(b*socket[0]+d*socket[1]+f+item['operation']['registration_y'], 3)]
        else:
            selection = dict(item['operation'])
            if key == 'sheeptaur-female-standard':
                selection['pivot'] = read(PRIOR / 'sheeptaur-construction.json')['job']['pivot']
            socket = rotated_socket(socket, selection)
        view.update(body=item['body'], editable=item['editable'], previous_body=before['body'],
                    authored_neck_socket=socket, socket_method='Analytic control transform; engine placement remains untested',
                    method='Native PhotoCraft 13-degree forward pose; whole dromad / soft human-region sheep',
                    pose_source=item['before'])
        original_model.update(views=model['views'], previous_model=entry['current_model'],
                              native_acceptance=False, production_eligible=False,
                              body_pose_round='photocraft-lean-v2')
        folder = OUT / key
        folder.mkdir(exist_ok=True)
        save(folder / 'model.json', original_model)
        entry['current_model'] = ref(folder / 'model.json')
        entry['views']['east'] = dict(body=item['body'], editable=item['editable'],
                                      status='FORWARD POSE — REVIEWED AUTHORING', previous_state=entry['views']['east'])
    assert original_facings == 48
    coverage.update(scope='Completed body-pose round: 16 updated east views and 32 retained south/north views',
                    selected_facings=48, complete_variants=16, native_acceptance=False)
    save(OUT / 'coverage.json', coverage)
    save(OUT / 'body-review-index.json', models)
    save(OUT / 'verification.json', dict(status='PASS', scope=coverage['scope'],
         new_views=new_checks, accepted_prior_outputs_preserved=9, previous_pngs_preserved=48,
         current_variants=16, current_facings=48, native_acceptance=False))
    order = {'thin':0, 'standard':1, 'hulk':2, 'fat':3}
    models.sort(key=lambda m:(m['key'].split('-')[0], {'male':0,'female':1}[m['key'].split('-')[1]], order[m['key'].split('-')[2]]))
    groups = {}
    for model in models:
        key = model['key']
        family, sex, build = key.split('-')
        item = changes[key]
        after, before = href(ROOT / item['body']['path']), href(ROOT / item['before']['path'])
        width = 384 if family == 'sheeptaur' else 256
        cards = [f'<figure><h3>{build.title()}</h3><div class="frame"><a href="{after}"><img width="{width}" height="384" src="{after}" data-after="{after}" data-before="{before}" alt="{model["label"]} east"></a></div><figcaption><a href="{after}">PNG</a> · <a href="{href(ROOT / item["editable"]["path"])}">PSD layers</a></figcaption><details><summary>Front / rear</summary>']
        for face in ['south','north']:
            image = href(ROOT / model['views'][face]['body']['path'])
            cards.append(f'<a href="{image}"><img class="retained" src="{image}" alt="{model["label"]} {face}, unchanged"></a>')
        cards.append('</details></figure>')
        groups.setdefault((family,sex),[]).append(''.join(cards))
    sections = ''.join(f'<section id="{f}-{s}"><h2>{f.title()} · {s.title()}</h2><div class="grid">'+''.join(cards)+'</div></section>' for (f,s),cards in groups.items())
    page = '''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Completed body poses · PhotoCraft</title><style>:root{color-scheme:dark;font:17px Georgia,serif;background:#152b24;color:#e9e8d5}*{box-sizing:border-box}body{max-width:1240px;margin:24px auto;padding:0 24px}h1,h2{font-weight:400}h1{font-size:32px}h2{margin-top:30px}h3{font:16px Georgia,serif;margin:14px}p{line-height:1.55}a,summary{color:#ffe62b}button{font:inherit;background:#253c32;color:inherit;border:1px solid #668071;padding:8px;cursor:pointer}.controls{position:sticky;top:0;background:#152b24;padding:12px 0;z-index:2;display:flex;flex-wrap:wrap;gap:14px;align-items:center}nav{display:flex;flex-wrap:wrap;gap:16px;margin:20px 0}.grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}figure{margin:0;background:#203b31;border:1px solid #526b5d;min-width:0;text-align:center}.frame{height:384px;position:relative;overflow:hidden}.frame a{display:block;width:100%;height:384px}.frame img{display:block;width:100%;height:384px;object-fit:contain}figcaption{padding:12px;font:13px monospace;line-height:1.8}details{margin:16px 8px;line-height:1.6}summary{cursor:pointer}.retained{height:190px;width:auto;max-width:100%;object-fit:contain}footer{border-top:1px solid #526b5d;margin:24px 0;padding-top:14px}.small .frame,.small .frame a{height:180px}.small .frame img{height:180px;width:100%;object-fit:contain}@media(max-width:850px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}}@media(max-width:480px){body{padding:0 12px}.grid{grid-template-columns:1fr}}</style><h1>Completed body poses</h1><p>All eight dromads and all eight sheeptaurs now have the forward side pose. Dromads use the accepted 13° complete-body rotation; sheeptaurs use the accepted softly blended human-region rotation, fitted to each build.</p><p>16 complete body sets · 48 views: 16 updated east views and 32 retained front/rear views. Body authoring only; equipment and game integration remain separate.</p><nav><a href="#dromad-male">Dromad · Male</a><a href="#dromad-female">Dromad · Female</a><a href="#sheeptaur-male">Sheeptaur · Male</a><a href="#sheeptaur-female">Sheeptaur · Female</a></nav><div class="controls"><button id="compare" aria-pressed="false">Show before</button><button id="size" aria-pressed="false">Small preview</button><span id="mode" role="status">Showing completed side poses</span></div>SECTIONS<details><summary>Source and verification evidence</summary><p><a href="verification.json">Pixel and preservation checks</a> · <a href="review.json">Independent structural review</a> · <a href="native-construction.json">Seven new native transformations</a> · <a href="coverage.json">Current 48-view selection</a> · <a href="../photocraft-lean-v1/index.html">Accepted inclination trial and donor guides</a></p><p>The previous nine accepted PSD/PNG pairs retain their hashes. The seven new PSDs reopened and reproduce the exported PNGs exactly; hidden originals remain recoverable. Lowest knees/contact and rear pixels remain unchanged in the seven new bodies. No ImageGen, head or hand additions, or edits to front/rear source PNGs.</p></details><footer>Versioned body-art delivery · PhotoCraft lean v2 · <a href="body-review-index.json">Selected body assets</a></footer><script>document.getElementById('compare').onclick=function(){let before=this.getAttribute('aria-pressed')!=='true';this.setAttribute('aria-pressed',String(before));this.textContent=before?'Show completed':'Show before';document.querySelectorAll('img[data-after]').forEach(i=>i.src=before?i.dataset.before:i.dataset.after);document.getElementById('mode').textContent=before?'Showing previous side poses':'Showing completed side poses'};document.getElementById('size').onclick=function(){this.setAttribute('aria-pressed',String(document.body.classList.toggle('small')))}</script></html>'''.replace('SECTIONS', sections)
    (OUT / 'index.html').write_text(page, encoding='utf8')
    save(ROUND / 'current-authoring.json', dict(version='photocraft-lean-v2',
         scope='Body authoring; runtime acceptance pending', coverage=ref(OUT / 'coverage.json'),
         selected_assets=ref(OUT / 'body-review-index.json'), report=ref(OUT / 'index.html')))
    print('PASS: all 16 completed side poses / 48 facings selected; 7 new PSDs reopen exactly, 9 accepted pairs and 48 previous PNGs unchanged.')


if __name__ == '__main__':
    main()
