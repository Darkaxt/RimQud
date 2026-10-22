"""Verify nine native side-pose trials and build a source-bound visual report."""
import hashlib
import html
import json
import math
import os
from pathlib import Path
import shutil

import numpy as np
from PIL import Image
from scipy.ndimage import label

from build_photocraft_body_fit_review import ROOT, ROUND, read, save, ref, rgba, same_visible

OUT = ROUND / 'photocraft-lean-v1'


def href(path):
    return html.escape(os.path.relpath(path, OUT).replace('\\', '/'))


def main():
    estimate = read(OUT / 'inclination-estimate.json')
    dromads = read(OUT / 'dromad-construction.json')['records']
    sheep = read(OUT / 'sheeptaur-construction.json')
    ground = {c['variant']: c['dy'] for c in read(OUT / 'ground-registration.json')['corrections']}
    checks = []
    for record in dromads + [sheep]:
        job = record['job']
        key = job['variant']
        source = ROOT / job['source']['path']
        if 'sha256' in job['source']:
            assert ref(source)['sha256'] == job['source']['sha256']
        png = OUT / key / 'body-east.png'
        pixels = rgba(png)
        old = rgba(source)
        assert np.array_equal(pixels, rgba(OUT / 'verification' / f'{key}-reopened.png'))
        assert same_visible(old, rgba(OUT / 'verification' / f'{key}-original.png'))
        components, _ = label(pixels[:, :, 3] > 128)
        assert (np.bincount(components.ravel())[1:] > 8).sum() == 1, key
        box = Image.open(png).getchannel('A').getbbox()
        original_box = Image.open(source).getchannel('A').getbbox()
        assert box[0] > 1 and box[1] > 1 and box[2] < pixels.shape[1]-1 and box[3] < pixels.shape[0]-1
        assert box[3] == original_box[3], (key, 'contact changed')
        if key.startswith('dromad'):
            matrix = next(c['params']['matrix'] for c in record['commands'] if c['id'] == 'edit.transform')
            assert abs(math.degrees(math.atan2(matrix[1], matrix[0]))-13) < 1e-9
            assert abs(matrix[0]*matrix[3]-matrix[1]*matrix[2]-1) < 1e-9
            operation = dict(kind='Whole side-body rotation', degrees=13, matrix=matrix,
                             pivot=job['pivot'], registration_y=ground[key], scale=1)
        else:
            assert same_visible(pixels[614:], old[614:]), 'Sheep knee/contact pixels changed'
            assert same_visible(pixels[:, :210], old[:, :210]), 'Rear barrel changed'
            operation = dict(kind='Human-area circular blended rotation', **record['selection'])
        checks.append(dict(variant=key, before=ref(source), body=ref(png), editable=ref(png.with_suffix('.psd')),
                           operation=operation, reopened_rgba_exact=True,
                           hidden_original_visible_pixels_exact=True, connected=True,
                           unclipped=True, contact_preserved=True, output_box=box))
    # Prove the broader accepted selection has not been overwritten by this trial.
    baseline = read(ROUND / 'photocraft-fit-v3/body-review-index.json')
    for model in baseline:
        for view in model['views'].values():
            assert ref(ROOT / view['body']['path'])['sha256'] == view['body']['sha256']
    save(OUT / 'verification.json', dict(status='PASS', scope='Eight dromad east poses and one sheeptaur test',
         degrees=13, estimate=estimate, views=checks, baseline_views_preserved=48,
         native_acceptance=False, user_visual_acceptance='Pending'))
    save(OUT / 'outputs.json', checks)
    groups = []
    order = ['thin', 'standard', 'hulk', 'fat']
    for sex in ['male', 'female']:
        cards = []
        for build in order:
            item = next(c for c in checks if c['variant'] == f'dromad-{sex}-{build}')
            after, before = href(ROOT / item['body']['path']), href(ROOT / item['before']['path'])
            cards.append(f'<figure><h3>{build.title()}</h3><a class="art" href="{after}"><img src="{after}" data-after="{after}" data-before="{before}" width="256" height="384" alt="Dromad {sex} {build} east"></a><figcaption><a href="{after}">PNG</a> · <a href="{href(ROOT / item["editable"]["path"])}">Editable PSD</a></figcaption></figure>')
        groups.append(f'<section id="dromad-{sex}"><h2>Dromad · {sex.title()}</h2><div class="grid">'+''.join(cards)+'</div></section>')
    item = checks[-1]
    after, before = href(ROOT / item['body']['path']), href(ROOT / item['before']['path'])
    groups.append(f'<section id="sheeptaur"><h2>Sheeptaur · Female Standard · one test</h2><p>The human region rotates through a soft elliptical falloff into the wool. The rear barrel and rounded knee/contact region retain their source pixels.</p><figure class="sheep"><div class="sheep-art"><a href="{after}"><img width="576" height="576" src="{after}" data-after="{after}" data-before="{before}" alt="Sheeptaur female Standard east torso rotation"></a><svg id="region" viewBox="0 0 768 768" aria-hidden="true"><ellipse cx="375" cy="395" rx="95" ry="110"/><ellipse class="falloff" cx="375" cy="395" rx="152" ry="176"/><circle cx="365" cy="480" r="5"/></svg></div><figcaption><a href="{after}">PNG</a> · <a href="{href(ROOT / item["editable"]["path"])}">Editable PSD</a> · <button id="circle" aria-pressed="false">Show human region</button></figcaption></figure></section>')
    donor_folder = OUT / 'donor-references'
    donor_folder.mkdir(exist_ok=True)
    donor_root = Path('D:/Steam/steamapps/common/RimWorld/Mods/ChanfanaMali/Textures/Things/Pawn/Humanlike/Bodies')
    donors = []
    for m in estimate['measurements']:
        source = donor_root / (m['donor']+'_east.png')
        target = donor_folder / source.name
        if not target.exists():
            shutil.copy2(source, target)
        assert hashlib.sha256(source.read_bytes()).hexdigest() == ref(target)['sha256']
        x1,y1 = m['neck']; x2,y2 = m['base']
        donors.append(f'<figure><h3>{m["donor"].replace("_", " ")} · {m["degrees_from_vertical"]:.1f}°</h3><div class="donor"><img width="320" height="320" src="{href(target)}" alt="Original donor with measured pose axis"><svg viewBox="0 0 640 640" aria-hidden="true"><line x1="{x2}" y1="{y2}" x2="{x1}" y2="{y1}"/><line class="vertical" x1="{x2}" y1="{y2}" x2="{x2}" y2="{y1}"/></svg></div></figure>')
    page = '''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Forward lean · PhotoCraft trial</title><style>:root{color-scheme:dark;font:17px Georgia,serif;background:#152b24;color:#e9e8d5}*{box-sizing:border-box}body{max-width:1240px;margin:24px auto;padding:0 24px}h1,h2{font-weight:400}h1{font-size:32px}h2{margin-top:32px}h3{font:16px Georgia,serif;margin:14px}p{line-height:1.55}a,summary{color:#ffe62b}button{font:inherit;background:#253c32;color:inherit;border:1px solid #668071;padding:8px;cursor:pointer}.controls{position:sticky;top:0;background:#152b24;padding:12px 0;z-index:2;display:flex;gap:16px;align-items:center}.grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}figure{margin:0;background:#203b31;border:1px solid #526b5d;min-width:0;text-align:center}.art{display:block;height:384px;overflow:hidden}.art img{max-width:none;width:256px;height:384px;object-fit:contain}.sheep{max-width:660px}.sheep-art{position:relative;width:min(100%,576px);margin:auto}.sheep img{display:block;width:100%;height:auto}.sheep svg{display:none;position:absolute;inset:0;width:100%;height:100%;pointer-events:none;fill:none;stroke:#ffcc32;stroke-width:2}.sheep svg.on{display:block}.falloff{stroke-dasharray:8 6;opacity:.6}figcaption{padding:12px;font:13px monospace;line-height:1.8}.donors{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}.donor{position:relative}.donor img{max-width:100%;height:auto}.donor svg{position:absolute;inset:0;width:100%;height:100%;stroke:#d72e1f;stroke-width:3}.vertical{stroke:#0783ac;stroke-dasharray:8 6}details{margin-top:32px;line-height:1.6}summary{cursor:pointer}footer{border-top:1px solid #526b5d;margin:24px 0;padding-top:14px}.small .art,.small .art img{height:180px}.small .art img{width:120px}.small .sheep-art{width:300px}@media(max-width:850px){.grid,.donors{grid-template-columns:repeat(2,minmax(0,1fr))}}@media(max-width:480px){body{padding:0 12px}.grid,.donors{grid-template-columns:1fr}}</style><h1>Forward lean · 13° trial</h1><p>Eight dromad east views rotated forward as complete bodies, followed by one sheeptaur human-region transformation. Original files and other facings are preserved.</p><p>Hand-inspected donor axes suggest 10–15° from vertical; the median is about 12.7°. This trial applies a common <strong>13° clockwise rotation</strong> to the current poses. It is an added rotation, rather than a claim that each pre-existing body axis was perfectly vertical.</p><div class="controls"><button id="compare" aria-pressed="false">Show before</button><button id="size" aria-pressed="false">Small preview</button><span id="mode" role="status">Showing 13° trial</span></div>SECTIONS<details><summary>Source inclination estimate and verification</summary><p>Red lines join hand-inspected neck openings and lower-body centreline landmarks; blue lines indicate vertical. These are visual estimates, not anatomical joint coordinates. Fat donors were excluded because their neck opening is obscured.</p><div class="donors">DONORS</div><p><a href="inclination-estimate.json">Landmarks and angle estimates</a> · <a href="verification.json">Reopened files and preservation checks</a> · <a href="review.json">Structural review</a> · <a href="dromad-construction.json">Dromad transforms</a> · <a href="ground-registration.json">Contact registration</a> · <a href="sheeptaur-construction.json">Circular torso transformation</a></p><p>All nine PSD composites reproduce their PNGs exactly. Original layers remain recoverable. Dromad rotation preserves scale and original bottom contact. The sheep’s rear barrel and lowest knee/contact pixels remain unchanged. These are body-authoring trials; game validation remains pending.</p></details><footer><a href="../photocraft-fit-v3/index.html">Previous body report</a> · Versioned editable trial; other sheeptaurs have not been changed.</footer><script>document.getElementById('compare').onclick=function(){let before=this.getAttribute('aria-pressed')!=='true';this.setAttribute('aria-pressed',String(before));this.textContent=before?'Show trial':'Show before';document.querySelectorAll('img[data-after]').forEach(i=>i.src=before?i.dataset.before:i.dataset.after);document.getElementById('mode').textContent=before?'Showing original poses':'Showing 13° trial'};document.getElementById('size').onclick=function(){this.setAttribute('aria-pressed',String(document.body.classList.toggle('small')))};document.getElementById('circle').onclick=function(){this.setAttribute('aria-pressed',String(document.getElementById('region').classList.toggle('on')))}</script></html>'''.replace('SECTIONS',''.join(groups)).replace('DONORS',''.join(donors))
    (OUT / 'index.html').write_text(page, encoding='utf8')
    print('PASS: 8 dromad rotations + 1 softly blended sheep torso; reopened composites/source recovery exact; contact and all 48 preceding PNGs preserved.')


if __name__ == '__main__':
    main()
