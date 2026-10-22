"""Verify native organic-body candidates and publish their versioned comparison."""
import copy
import hashlib
import html
import json
import os
from pathlib import Path
import re

import numpy as np
from PIL import Image
from scipy.ndimage import label

from build_photocraft_body_fit_review import ROOT, ROUND, read, save, ref, rgba, same_visible

OLD = ROUND / 'photocraft-fit-v2'
OUT = ROUND / 'photocraft-fit-v3'


def main():
    construction = read(OUT / 'native-construction-final.json')
    reopened = {r['variant']: r['state'] for r in read(OUT / 'reopened-final.json')}
    current = read(OLD / 'body-review-index.json')
    coverage = read(OLD / 'coverage.json')
    protected = read(OLD / 'preserved-inputs.json')
    for path, digest in protected.items():
        assert ref(ROOT / path)['sha256'] == digest
    checks = []
    for record in construction['records']:
        cfg = record['cfg']
        key = cfg['variant']
        png = OUT / key / 'body-east.png'
        source = rgba(ROOT / cfg['source'])
        result = rgba(png)
        assert np.array_equal(result, rgba(OUT / 'verification' / f'{key}-reopened.png'))
        assert same_visible(source, rgba(OUT / 'verification' / f'{key}-original.png'))
        assert same_visible(source[:450], result[:450]), key
        assert len(reopened[key]['layers']) == 3
        components, _ = label(result[:, :, 3] > 128)
        assert (np.bincount(components.ravel())[1:] > 8).sum() == 1
        before = Image.open(ROOT / cfg['source']).getchannel('A').getbbox()
        after = Image.open(png).getchannel('A').getbbox()
        assert after[3] == before[3] and after[0] > 1 and after[2] < 767
        warp = next(c['params'] for c in record['commands'] if c['id'] == 'edit.transform.warp')
        points = np.array(warp['mesh']['points']).reshape(10, 10, 2)
        # Last row is the fully applied, continuous lower-body mapping.
        xs = points[-1, :, 0]
        ratios = [(xs[3]-xs[0])/cfg['left'],
                  (xs[6]-xs[3])/(cfg['right']-cfg['left']),
                  (xs[9]-xs[6])/(768-cfg['right'])]
        assert np.allclose(ratios, [.85, .75, .85]) and np.all(np.diff(xs) > 0)
        item = dict(variant=key, body=ref(png), editable=ref(png.with_suffix('.psd')),
                    source=ref(ROOT / cfg['source']), reopened_rgba_exact=True,
                    hidden_original_recoverable=True, upper_torso_visible_pixels_exact=True,
                    connected=True, source_contact_y=before[3], result_contact_y=after[3],
                    source_middle_span=cfg['right']-cfg['left'],
                    final_middle_span=.75*(cfg['right']-cfg['left']), retention=ratios)
        checks.append(item)
        model = next(m for m in current if m['key'] == key)
        entry = next(e for e in coverage['variants'] if e['canonical_variant'] == key)
        previous = copy.deepcopy(model['views']['east'])
        model['views']['east'].update(body=item['body'], editable=item['editable'],
                                     previous_body=previous['body'],
                                     method='Native PhotoCraft continuous distributed warp; no belly strip deletion')
        entry['views']['east'] = dict(body=item['body'], editable=item['editable'],
                                      status='ORGANIC V3 — CANDIDATE', previous_state=entry['views']['east'])
        native_model = read(ROOT / entry['current_model']['path'])
        native_model.update(views=model['views'], previous_model=entry['current_model'],
                            native_acceptance=False, production_eligible=False)
        save(OUT / key / 'model.json', native_model)
        entry['current_model'] = ref(OUT / key / 'model.json')
    for model in current:
        for view in model['views'].values():
            assert ref(ROOT / view['body']['path'])['sha256'] == view['body']['sha256']
    verification = dict(status='PASS', scope='Three organic sheep side-profile candidates',
                        rule=construction['rule'], variants=checks, original_pngs_preserved=48,
                        current_views=48, native_acceptance=False,
                        user_acceptance='Pending visual judgment; v2 sheep shortening rejected')
    save(OUT / 'verification.json', verification)
    save(OUT / 'body-review-index.json', current)
    save(OUT / 'coverage.json', coverage)
    page = (OLD / 'index.html').read_text(encoding='utf8')
    changed = {c['variant'] for c in checks}
    # Rebase the preceding version's local links; preserve source paths and anchors.
    def rebase(match):
        attr, value = match.groups()
        if value.startswith(('#', 'http:')):
            return match.group(0)
        path = (OLD / html.unescape(value)).resolve()
        if any(path == OLD / key / f'body-east.{ext}' for key in changed for ext in ['png', 'psd']):
            path = OUT / path.relative_to(OLD)
        elif path.parent == OLD and path.name in ['verification.json', 'coverage.json']:
            path = OUT / path.name
        return f'{attr}="{html.escape(os.path.relpath(path, OUT).replace(chr(92), "/"))}"'
    page = re.sub(r'(href|src|data-after|data-before)="([^"]+)"', rebase, page)
    page = page.replace('Body fit · PhotoCraft v2', 'Organic body fit · PhotoCraft v3')
    start = page.index('<h1>')
    end = page.index('<nav>', start)
    page = page[:start] + '<h1>Organic body fit · PhotoCraft v3</h1><p>Three sheep side profiles rebuilt from their unshortened originals. The middle belly retains 75% of its source span; the rest of the sheep lower body retains 85% of its horizontal lengths. Human torso pixels above the join and ground height are preserved.</p><p>These are review candidates. The 75% floor is an initial implementation choice; visual proportion takes priority over forcing the earlier 120% interpretation. Dromad v2 corrections are retained.</p>' + page[end:]
    page = page.replace('<button id="compare" aria-pressed="false">Show before</button>', '<label>Compare <select id="compare"><option value="after">V3 organic</option><option value="v2">V2 (sheep rejected)</option><option value="before">Original</option></select></label>')
    for key in changed:
        path = f'{key}/body-east.png'
        page = page.replace(f'data-after="{path}"', f'data-after="{path}" data-v2="../photocraft-fit-v2/{path}"')
    details = page.index('<details><summary>Proportion measurements')
    footer = page.index('<footer>', details)
    page = page[:details] + '<details><summary>Editing and verification evidence</summary><p><a href="verification.json">Pixel, mesh and preservation checks</a> · <a href="native-construction-final.json">Final native mesh and layers</a> · <a href="review.json">Structural review</a> · <a href="coverage.json">All 48 selected views</a></p><p>The previous attempt caused a raised rump edge by compressing x movement into a narrow height band. The final mesh moves the full rump consistently, blending spatially toward the protected torso. The belly remains continuous; no strip was deleted.</p></details>' + page[footer:]
    page = page.replace('Versioned local delivery · originals preserved', 'Versioned v3 body-art candidates · originals preserved')
    page = re.sub(r'<script>.*?</script>', '''<script>document.getElementById('compare').onchange=function(){document.querySelectorAll('img[data-after]').forEach(i=>{i.src=this.value==='v2'?(i.dataset.v2||i.dataset.after):i.dataset[this.value]});document.getElementById('mode').textContent=this.options[this.selectedIndex].text};document.getElementById('size').onclick=function(){this.setAttribute('aria-pressed',String(document.body.classList.toggle('small')))}</script>''', page, flags=re.S)
    (OUT / 'index.html').write_text(page, encoding='utf8')
    print('PASS: three native organic candidates; 75/85% mesh ratios, upper torso/contact preserved, reopened outputs exact; 48-view selection intact.')


if __name__ == '__main__':
    main()
