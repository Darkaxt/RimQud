"""Verify and present native PhotoCraft fit corrections; never edit raster pixels."""
from pathlib import Path
import copy
import hashlib
import html
import json
import os

import numpy as np
from PIL import Image
from scipy.ndimage import label

ROOT = Path(__file__).resolve().parents[1]
ROUND = ROOT / 'local/limbless-pilot-v1/body-round-20261022'
OUT = ROUND / 'photocraft-fit-v2'
FACES = ['south', 'east', 'north']


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def save(path, value):
    path.write_text(json.dumps(value, indent=2) + '\n', encoding='utf8')


def ref(path):
    return dict(path=path.relative_to(ROOT).as_posix(),
                sha256=hashlib.sha256(path.read_bytes()).hexdigest())


def rgba(path):
    return np.array(Image.open(path).convert('RGBA'))


def same_visible(a, b):
    visible = (a[:, :, 3] > 0) | (b[:, :, 3] > 0)
    return (np.array_equal(a[:, :, 3], b[:, :, 3]) and
            np.array_equal(a[:, :, :3][visible], b[:, :, :3][visible]))


def link(path):
    return html.escape(os.path.relpath(path, OUT).replace('\\', '/'))


def main():
    previous = read(OUT / 'previous-models.json')
    models = copy.deepcopy(previous)
    old = {m['key']: m for m in previous}
    audit = read(OUT / 'fit-audit.json')
    outputs = read(OUT / 'outputs.json')
    protected = read(OUT / 'preserved-inputs.json')
    for path, digest in protected.items():
        assert ref(ROOT / path)['sha256'] == digest, path
    assert len(protected) == 48 and len(outputs) == 9
    checks, replacements = [], {}
    reopened = {(r['variant'], r['face']): r for r in audit['reopened']}
    for item in outputs:
        variant, face = item['variant'], item['face']
        png = ROOT / item['path']
        assert ref(png)['sha256'] == item['sha256'], png
        psd = png.with_suffix('.psd')
        assert psd.exists()
        state = reopened[(variant, face)]['state']
        assert len(state['layers']) >= 3
        a = rgba(png)
        b = rgba(ROOT / old[variant]['views'][face]['body']['path'])
        prefix = OUT / 'verification' / f'{variant}-{face}'
        assert np.array_equal(a, rgba(Path(str(prefix) + '-reopened.png'))), (variant, face, 'reopen')
        assert same_visible(b, rgba(Path(str(prefix) + '-original.png'))), (variant, face, 'original')
        components, _ = label(a[:, :, 3] > 128)
        assert (np.bincount(components.ravel())[1:] > 8).sum() == 1
        box = Image.open(png).getchannel('A').getbbox()
        assert box[0] > 1 and box[1] > 1 and box[2] < a.shape[1]-1 and box[3] < a.shape[0]-1
        if variant.startswith('dromad'):
            assert same_visible(a[550:], b[550:]), (variant, face, 'lower body altered')
        else:
            assert same_visible(a[:450], b[:450]), (variant, face, 'upper torso altered')
        check = dict(variant=variant, face=face, body=ref(png), editable=ref(psd),
                     previous=old[variant]['views'][face]['body'], reopened_rgba_exact=True,
                     previous_hidden_layer_exact=True, preserved_torso_or_lower_body=True,
                     connected=True, unclipped=True, editable_layers=len(state['layers']))
        checks.append(check)
        replacements[(variant, face)] = check
    measurements = []
    for entry in audit['sheeptaur_builds']:
        width = entry['torsoFront'] - entry['torsoBack']
        before = entry['torsoBack'] - entry['rump']
        after = before - entry['delta']
        if entry['delta']:
            assert abs(after / width - 1.2) < .01
        measurements.append(dict(variant=entry['variant'], torso_width=width,
                                 barrel_before=before, barrel_after=after,
                                 ratio_before=round(before / width, 3), ratio_after=round(after / width, 3),
                                 rear_translation_x=entry['delta'], scale_y=1))
    verification = dict(status='PASS', scope='Native PhotoCraft body fit v2',
                        preserved_previous_pngs=len(protected), corrected_views=checks,
                        measurements=measurements, measurement_rule=audit['sheeptaur_measurement_rule'],
                        independent_review=audit['review'], native_acceptance=False)
    save(OUT / 'verification.json', verification)
    coverage = copy.deepcopy(read(ROUND / 'photocraft-patches-v1/coverage.json'))
    for model in models:
        key = model['key']
        if not any(k[0] == key for k in replacements):
            continue
        entry = next(e for e in coverage['variants'] if e['canonical_variant'] == key)
        prior = read(ROOT / entry['current_model']['path'])
        current = copy.deepcopy(prior)
        for face in FACES:
            change = replacements.get((key, face))
            if not change:
                continue
            view = copy.deepcopy(model['views'][face])
            view.update(body=change['body'], editable=change['editable'],
                        previous_body=change['previous'], method='Native PhotoCraft fit correction',
                        verification=ref(OUT / 'verification.json'))
            if key.startswith('dromad'):
                view['authored_neck_socket'] = [256, 258]
            model['views'][face] = view
            current['views'][face] = view
            entry['views'][face] = dict(body=change['body'], editable=change['editable'],
                                        status='PHOTOCRAFT FIT V2 — REVIEWED AUTHORING',
                                        previous_state=entry['views'][face])
        current.update(variant=key, views=model['views'], native_acceptance=False,
                       production_eligible=False, verification=ref(OUT / 'verification.json'),
                       previous_model=entry['current_model'])
        if key.startswith('dromad'):
            current.update(neck=[256, 258], physical_pixel_height=402)
        path = OUT / key / 'model.json'
        save(path, current)
        entry['current_model'] = ref(path)
    coverage.update(scope='39 retained views plus nine body-fit corrections; body authoring only',
                    native_acceptance=False)
    save(OUT / 'coverage.json', coverage)
    save(OUT / 'body-review-index.json', models)
    groups = {}
    builds = {'thin': 0, 'standard': 1, 'hulk': 2, 'fat': 3}
    ordered = sorted(models, key=lambda m: (m['key'].split('-')[0],
                     {'male': 0, 'female': 1}[m['key'].split('-')[1]], builds[m['key'].split('-')[2]]))
    for model in ordered:
        key = model['key']
        family, sex, build = key.split('-')
        affected = any(k[0] == key for k in replacements)
        cards = []
        for face in FACES:
            view = model['views'][face]
            image = link(ROOT / view['body']['path'])
            change = replacements.get((key, face))
            oldimage = link(ROOT / old[key]['views'][face]['body']['path'])
            width = 420 if family == 'sheeptaur' else 280
            editable = f' · <a href="{link(ROOT / change["editable"]["path"])}">PSD</a>' if change else ''
            cards.append(f'<figure><div class="frame"><a href="{image}"><img width="{width}" height="420" src="{image}" data-after="{image}" data-before="{oldimage}" alt="{model["label"]} {face}" loading="lazy"></a></div><figcaption>{face.upper()} · {"Revised" if change else "Unchanged"}<br><a href="{image}">PNG</a>{editable}</figcaption></figure>')
        section = f'<section id="{key}"><h3>{build.title()}</h3><div class="views">'+''.join(cards)+'</div></section>'
        if not affected:
            section = f'<details><summary>{build.title()} · unchanged</summary>{section}</details>'
        groups.setdefault((family, sex), []).append(section)
    sections = ''.join(f'<section id="{family}-{sex}"><h2>{family.title()} · {sex.title()}</h2>'+''.join(cards)+'</section>' for (family, sex), cards in groups.items())
    rows = ''.join(f'<tr><td>{m["variant"].replace("-", " ").title()}</td><td>{m["ratio_before"]:.3f}</td><td>{m["ratio_after"]:.3f}</td><td>{m["rear_translation_x"]} px</td></tr>' for m in measurements)
    page = '''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Body fit · PhotoCraft v2</title>
<style>:root{color-scheme:dark;font:17px Georgia,serif;background:#152b24;color:#e9e8d5}*{box-sizing:border-box}body{max-width:1240px;margin:24px auto;padding:0 24px}h1{font-size:32px;font-weight:400}h2{font-size:24px;font-weight:400;margin-top:30px}a,summary{color:#ffe62b}p{line-height:1.5}nav,.controls{display:flex;flex-wrap:wrap;gap:12px;margin:20px 0}.controls{position:sticky;top:0;background:#152b24;padding:12px 0;z-index:2}button{font:inherit;background:#253c32;color:inherit;border:1px solid #668071;padding:8px;cursor:pointer}.views{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}figure{margin:0;background:#203b31;border:1px solid #526b5d;min-width:0}.frame{height:420px;position:relative;overflow:hidden}.frame a{position:absolute;left:50%;transform:translateX(-50%);height:420px;display:block}img{display:block;max-width:none;height:420px;object-fit:fill}figcaption{padding:12px;line-height:1.8;font:13px monospace;color:#ffe62b}details{margin:24px 0;line-height:1.6}summary{cursor:pointer}.small .frame,.small .frame a{height:170px}.small img{height:170px;width:auto}table{border-collapse:collapse}td,th{padding:8px;border-bottom:1px solid #526b5d;text-align:left}footer{margin:24px 0;border-top:1px solid #526b5d;padding-top:12px}@media(max-width:650px){body{padding:0 12px}.views{grid-template-columns:1fr}}</style>
<h1>Body fit · PhotoCraft v2</h1><p>Female Thin and Standard dromads: neck modules lowered 18 pixels; humps narrowed 15%. Three long sheeptaur belly spans shortened toward Standard Male’s compact profile. Torso and thigh shapes retained. Heads remain separate.</p><p>Five affected sets shown below; all 16 sets / 48 views remain available. Unchanged builds are collapsed.</p><nav><a href="#dromad-male">Dromad · Male</a><a href="#dromad-female">Dromad · Female</a><a href="#sheeptaur-male">Sheeptaur · Male</a><a href="#sheeptaur-female">Sheeptaur · Female</a></nav><div class="controls"><button id="compare" aria-pressed="false">Show before</button><button id="size" aria-pressed="false">Small preview</button><span id="mode" role="status">Showing revised views</span></div>
SECTIONS
<details><summary>Proportion measurements and verification</summary><p>Ratio: exposed rear barrel behind the upright torso / torso profile width, using hand-inspected landmarks. Standard Male is 185/155 = 1.194. Only excess belly length was shortened; already compact heavy builds were retained.</p><table><thead><tr><th>Sheeptaur</th><th>Before</th><th>After</th><th>Rear moved</th></tr></thead><tbody>ROWS</tbody></table><p><a href="verification.json">Pixel and preservation checks</a> · <a href="fit-audit.json">Native edits and independent review</a> · <a href="coverage.json">Current 48-view selection</a></p><p>All nine editable PSDs reopened and reproduce their PNGs exactly. Each hidden previous composite recovers its original pixels. All 48 previous selected PNGs retain their hashes. Independent review found no must-fix structural defect; two minor coherent joins remain documented. Body authoring candidates; game validation remains pending.</p></details><footer>Versioned local delivery · originals preserved · <a href="../photocraft-patches-v1/index.html">Previous report</a></footer>
<script>document.getElementById('compare').onclick=function(){const before=this.getAttribute('aria-pressed')!=='true';this.setAttribute('aria-pressed',String(before));this.textContent=before?'Show revised':'Show before';document.querySelectorAll('img[data-after]').forEach(i=>{i.src=before?i.dataset.before:i.dataset.after});document.getElementById('mode').textContent=before?'Showing previous views':'Showing revised views'};document.getElementById('size').onclick=function(){this.setAttribute('aria-pressed',String(document.body.classList.toggle('small')))}</script></html>'''.replace('SECTIONS', sections).replace('ROWS', rows)
    (OUT / 'index.html').write_text(page, encoding='utf8')
    print('PASS: 9 reopened PSD/PNG pairs, original recovery exact, 48 previous PNGs preserved; 16 sets / 48 views.')


if __name__ == '__main__':
    main()
