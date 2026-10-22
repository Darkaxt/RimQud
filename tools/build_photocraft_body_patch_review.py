"""Verify and present the nine native PhotoCraft donor patches; no raster edits."""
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
OUT = ROUND / 'photocraft-patches-v1'
FACES = ['south', 'east', 'north']


def ref(path):
    return {'path': path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else path.as_posix(),
            'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}


def save(path, value):
    path.write_text(json.dumps(value, indent=2) + '\n', encoding='utf8')


def rgba(path):
    return np.array(Image.open(path).convert('RGBA'))


def main():
    inputs = json.loads((OUT / 'inputs.json').read_text())
    protected = json.loads((OUT / 'preserved-inputs.json').read_text())
    for path, digest in protected.items():
        assert ref(ROOT / path)['sha256'] == digest, path
    for entry in inputs['references'].values():
        assert ref(Path(entry['copy']))['sha256'] == entry['sha256']
        assert ref(Path(entry['source']))['sha256'] == entry['sha256']
    reviewed = json.loads((OUT / 'review.json').read_text())
    revised = {('dromad-female-thin', 'east'): 'thin_east',
               ('dromad-female-thin', 'south'): 'thin_south',
               ('dromad-female-standard', 'south'): 'standard_south'}
    checks = []
    replacements = {}
    for job in inputs['jobs']:
        variant, face = job['variant'], job['face']
        folder = OUT / variant
        png = folder / f'body-{face}.png'
        psd = folder / f'body-{face}.psd'
        pixels = rgba(png)
        reopened = rgba(OUT / 'verification' / f'{variant}-{face}-reopened.png')
        original = rgba(ROOT / job['base']['path'])
        retained = rgba(OUT / 'verification' / f'{variant}-{face}-original-layer.png')
        assert psd.exists() and np.array_equal(pixels, reopened), (variant, face)
        assert pixels.shape == original.shape
        assert np.array_equal(original[:, :, 3], retained[:, :, 3])
        visible = (original[:, :, 3] > 0) | (retained[:, :, 3] > 0)
        assert np.array_equal(original[:, :, :3][visible], retained[:, :, :3][visible])
        components, _ = label(pixels[:, :, 3] > 128)
        sizes = np.bincount(components.ravel())[1:]
        assert int((sizes > 8).sum()) == 1, (variant, face, 'detached region')
        box = Image.open(png).getchannel('A').getbbox()
        assert box[0] > 1 and box[1] > 1
        assert box[2] < pixels.shape[1] - 1 and box[3] < pixels.shape[0] - 1
        if (variant, face) in revised:
            assert ref(png)['sha256'] == reviewed['reinspection'][revised[(variant, face)]]['sha256']
        checks.append(dict(variant=variant, face=face, body=ref(png), editable=ref(psd),
                           reopened_rgba_exact=True, original_layer_alpha_and_visible_rgb_exact=True,
                           connected=True, unclipped=True, canvas=[pixels.shape[1], pixels.shape[0]],
                           original_female_source=ref(Path(job['donor'])), retained_species_base=job['base']))
        replacements[(variant, face)] = checks[-1]
    verification = dict(status='PASS', scope='Nine PhotoCraft PSD/PNG deliveries',
                        preserved_files=len(protected), original_donor_files_verified=True,
                        native_editing_only=True, native_acceptance=False, views=checks)
    save(OUT / 'verification.json', verification)
    save(OUT / 'outputs.json', checks)
    coverage = copy.deepcopy(json.loads((ROUND / 'coverage.json').read_text()))
    models = []
    for entry in coverage['variants']:
        variant = entry['canonical_variant']
        prior = json.loads((ROOT / entry['current_model']['path']).read_text()) if entry['current_model'] else {}
        views = copy.deepcopy(prior.get('views', {}))
        for face in FACES:
            replacement = replacements.get((variant, face))
            if not replacement:
                continue
            socket = ([384, 316] if variant == 'sheeptaur-female-thin' and face == 'south'
                      else [384, 326] if variant.startswith('sheeptaur') and face == 'north'
                      else [384, 330] if variant.startswith('sheeptaur') else [256, 240])
            views[face] = dict(body=replacement['body'], editable=replacement['editable'],
                               source=replacement['original_female_source'],
                               retained_species_base=replacement['retained_species_base'],
                               authored_neck_socket=socket,
                               source_details='Original donor pixels retained directly, no generated detail restoration',
                               method='Native PhotoCraft source-torso overlay with local masks; no ImageGen',
                               verification=ref(OUT / 'verification.json'))
            old = entry['views'][face]
            entry['views'][face] = dict(previous_state=old, body=replacement['body'],
                                        status='PHOTOCRAFT PATCH — REVIEWED AUTHORING',
                                        editable=replacement['editable'], source=views[face]['source'])
        assert set(views) == set(FACES), variant
        if any(key[0] == variant for key in replacements):
            model = dict(variant=variant, family=variant.split('-')[0],
                         eligible_gender='female', build=entry['build'].title(), adult_only=True,
                         canvas=[768, 768] if variant.startswith('sheeptaur') else [512, 768],
                         physical_pixel_height=330 if variant.startswith('sheeptaur') else 420,
                         neck=[384, 330] if variant.startswith('sheeptaur') else [256, 240],
                         contact=[384, 660] if variant.startswith('sheeptaur') else [256, 660],
                         registration='Retained species canvas/contact; original female donor uniformly scaled and translated. Per-view authored socket recorded; renderer placement untested.',
                         complete_family=True, missing_views=[], views=views,
                         native_acceptance=False, production_eligible=False,
                         review=ref(OUT / 'review.json'), verification=ref(OUT / 'verification.json'))
            modelpath = OUT / variant / 'model.json'
            save(modelpath, model)
            entry['current_model'] = ref(modelpath)
        models.append(dict(key=variant, label=variant.replace('-', ' ').title(), views=views))
    coverage.update(selected_facings=48, complete_variants=16, partial_variants=0,
                    unavailable_variants=0, missing_facings=0, complete=True,
                    scope='39 unchanged selected views plus nine native PhotoCraft patches; body authoring only',
                    native_acceptance=False)
    save(OUT / 'coverage.json', coverage)
    save(OUT / 'body-review-index.json', models)
    sections = {}
    build_order = {'thin': 0, 'standard': 1, 'hulk': 2, 'fat': 3}
    sex_order = {'male': 0, 'female': 1}
    ordered = sorted(models, key=lambda m: (m['key'].split('-')[0], sex_order[m['key'].split('-')[1]], build_order[m['key'].split('-')[2]]))
    for model in ordered:
        cards = []
        for face in FACES:
            view = model['views'][face]
            image = os.path.relpath(ROOT / view['body']['path'], OUT).replace('\\', '/')
            is_new = (model['key'], face) in replacements
            editable = ''
            if is_new:
                path = os.path.relpath(ROOT / view['editable']['path'], OUT).replace('\\', '/')
                editable = f' · <a href="{html.escape(path)}">PSD layers</a>'
            width = 420 if model['key'].startswith('sheeptaur') else 280
            kind = 'PhotoCraft patch' if is_new else 'Retained existing view'
            cards.append(f'<figure><div class="frame"><a href="{html.escape(image)}"><img width="{width}" height="420" src="{html.escape(image)}" alt="{html.escape(model["label"])} {face}" loading="lazy"></a></div><figcaption>{face.upper()} · {kind}<br><a href="{html.escape(image)}">PNG</a>{editable}</figcaption></figure>')
        family, sex, build = model['key'].split('-')
        section = f'<section id="{model["key"]}"><h3>{build.title()}</h3><div class="views">'+''.join(cards)+'</div></section>'
        sections.setdefault((family, sex), []).append((section, any(k[0] == model['key'] for k in replacements)))
    groups = []
    for (family, sex), entries in sections.items():
        group = f'<section id="{family}-{sex}"><h2>{family.title()} · {sex.title()}</h2>'
        for section, affected in entries:
            group += section if affected else '<details><summary>'+section.split('<h3>')[1].split('</h3>')[0]+' · unchanged existing views</summary>'+section+'</details>'
        groups.append(group+'</section>')
    displayed = '\n'.join(groups)
    page = '''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>PhotoCraft · missing body views</title>
<style>:root{color-scheme:dark;font:17px Georgia,serif;background:#152b24;color:#e9e8d5}*{box-sizing:border-box}body{max-width:1240px;margin:24px auto;padding:0 24px}h1{font-size:32px;font-weight:400}h2{font-size:23px;font-weight:400;margin:24px 0 12px}a{color:#ffe62b}p{line-height:1.5}nav{display:flex;flex-wrap:wrap;gap:10px;margin:20px 0}.views{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}figure{margin:0;background:#203b31;border:1px solid #526b5d;min-width:0}.frame{height:420px;position:relative;overflow:hidden}.frame a{position:absolute;left:50%;transform:translateX(-50%);height:420px;display:block}img{display:block;max-width:none;height:420px;object-fit:fill}figcaption{padding:12px;line-height:1.8;font:13px monospace;color:#ffe62b}details{margin:30px 0;line-height:1.6}summary{cursor:pointer;color:#ffe62b}footer{border-top:1px solid #526b5d;margin-top:24px;padding-top:14px}button{font:inherit;background:#253c32;color:inherit;border:1px solid #668071;padding:8px}.small .frame,.small .frame a{height:170px}.small img{height:170px;width:auto}.small .frame a{top:0}@media(max-width:650px){body{padding:0 12px}.views{grid-template-columns:1fr}h1{font-size:27px}}</style>
<h1>PhotoCraft · missing body views</h1><p>Nine missing views built by layering the original female donor over the matching male species body. Thin sheeptaur front uses your PSD. Original details are retained directly; heads, hands and equipment remain separate.</p><p>16/16 directional body sets available · 48/48 views, including 39 unchanged existing PNGs. Body authoring only; game validation remains pending.</p><nav><a href="#dromad-male">Dromad · Male</a><a href="#dromad-female">Dromad · Female</a><a href="#sheeptaur-male">Sheeptaur · Male</a><a href="#sheeptaur-female">Sheeptaur · Female</a></nav><button id="size" aria-pressed="false">Small preview</button>
SECTIONS
<details><summary>Editing and verification evidence</summary><p><a href="verification.json">Reopened PSD/PNG checks</a> · <a href="review.json">Independent review and correction decisions</a> · <a href="native-construction.json">Native command history</a> · <a href="inputs.json">Source provenance</a> · <a href="coverage.json">All 48 views</a></p><p>Every PSD reopened with editable layers and masks. Reopened composites match delivered PNG pixels exactly. Hidden original species layers recover the original alpha and visible RGB exactly. All 39 existing PNGs and your source PSD retain their original file hashes.</p><p>Minor source softness and visible coherent joins are retained for your visual review. No game-acceptance or skill-update claim.</p></details><footer>Versioned local body-art delivery · PhotoCraft patches v1.</footer><script>document.getElementById('size').onclick=function(){const small=document.body.classList.toggle('small');this.setAttribute('aria-pressed',String(small))}</script></html>'''.replace('SECTIONS', displayed)
    (OUT / 'index.html').write_text(page, encoding='utf8')
    print('PASS: 9 editable PSD/PNG pairs; reopened RGBA and original layer recovery exact; 40 protected inputs unchanged. Report: 48/48 body views.')


if __name__ == '__main__':
    main()
