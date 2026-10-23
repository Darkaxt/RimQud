"""Bind closed-shoulder corrections to current immutable donor sprites."""
from pathlib import Path
import json, hashlib
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'local/limbless-pilot-v1/equipment/closed-shoulder-fits-v1'


def ref(p):
    return dict(path=p.relative_to(ROOT).as_posix(), sha256=hashlib.sha256(p.read_bytes()).hexdigest())


def read(p):
    return json.loads(p.read_text())


def main():
    OUT.mkdir(exist_ok=True)
    jobs = []
    for ent in read(ROOT / 'art/pilot/limbless-v1/equipment/woven-tunic/model-index-v3.json'):
        p = ROOT / ent['path']
        rec = read(p)
        c = read(ROOT / rec['controls']['path'])
        key = rec['variant']
        views = {f: ref(ROOT / f'local/limbless-pilot-v1/bodies/human-fixtures/{key}/body-{f}.png')
                 for f in ('south', 'east', 'north')}
        jobs.append(dict(item='woven-tunic', variant=key, source_receipt=ref(p),
                         source_controls=c, source_views=views, resumed_from=rec['blend'],
                         rings=c['garment_rings'], canvas=[512, 768], world_pixels=330,
                         source_body_unchanged=True,
                         correction='Remove hollow sleeve caps/cuff rims; retain the same loose torso, collar, rope and hem.'))
    for key, old in (('dromad-male-standard', 'dromad-standard'), ('dromad-male-fat', 'dromad-stocky')):
        p = ROOT / f'art/pilot/limbless-v1/equipment/cloth-robe/{old}/blender-v5/receipt.json'
        rec = read(p)
        c = read(ROOT / rec['controls']['path'])
        proxy = read(ROOT / c['fit_proxy']['path'])
        fc = read(ROOT / proxy['controls']['path'])
        build = 'fat' if key.endswith('fat') else 'standard'
        views = {f: ref(ROOT / f'local/limbless-pilot-v1/bodies/dromad/male/{build}/body-{f}.png')
                 for f in ('south', 'east', 'north')}
        alpha = {f: np.array(Image.open(ROOT / x['path']).convert('RGBA'))[:, :, 3]
                 for f, x in views.items()}
        runs = {}
        for y in range(768):
            xx = np.flatnonzero(alpha['east'][y] > 128)
            spans = [(int(z[0]), int(z[-1]))
                     for z in np.split(xx, np.flatnonzero(np.diff(xx) > 1) + 1) if len(z) > 3]
            if spans:
                runs[y] = spans
        isolated_hump = [(y, s[0]) for y, s in runs.items() if 280 <= y < 340 and len(s) >= 2]
        assert isolated_hump
        profile = []
        for row in fc['garment_rings']:
            y = row['row']
            # The robe hem extends below the source body; continue the nearest
            # real endpoint before applying the existing loose-skirt envelope.
            sp = runs[min(runs, key=lambda a: abs(a-y))]
            left, right = sp[0] if y >= isolated_hump[0][0] else isolated_hump[0][1]
            profile.append([-(left+right-512)/660, (right-left+1)/660])
        profile = gaussian_filter1d(np.array(profile), 1, axis=0, mode='nearest')
        new = [dict(row, center_y=float(a[0]), radius_y=float(a[1]))
               for row, a in zip(fc['garment_rings'], profile)]
        # Isolated upper-neck rows establish its own axis, independent of the
        # posterior hump. Do not turn a combined neck+hump width into a neck.
        samples = [[y, sum(runs[y][-1])/2, (runs[y][-1][1]-runs[y][-1][0]+1)/2]
                   for y in range(255, 331) if y in runs]
        fit = np.polyfit(np.array(samples)[:, 0], np.array(samples)[:, 1], 1)
        half = float(np.median(np.array(samples)[:, 2]))
        front = []
        for f in ('south', 'north'):
            for y in range(260, 291):
                xx = np.flatnonzero(alpha[f][y] > 128)
                if len(xx):
                    front.append((xx[-1]-xx[0]+1)/2)
        rx = (float(np.median(front))+2.5)/330
        neck = [dict(row=y, z=(660-y)/330, center_x=0,
                     center_y=-(float(np.polyval(fit, y))-256)/330,
                     radius_x=rx, radius_y=(half+2.5)/330) for y in range(200, 451, 4)]
        jobs.append(dict(item='cloth-robe', variant=key, source_receipt=ref(p),
                         source_controls=c, fit_controls=fc, source_views=views,
                         resumed_from=rec['blend'], old_rings=fc['garment_rings'],
                         rings=new, neck_rings=neck, canvas=[512, 768], world_pixels=330,
                         foreground_neck={
                             'south': [[228,236],[284,236],[289,315],[300,370],[312,396],[256,415],[199,395],[213,365],[226,315]],
                             'east': [[330,240],[374,263],[344,429],[316,438],[291,396],[292,352],[307,299]],
                             'north': None},
                         source_body_unchanged=True,
                         correction='Remove sleeve tubes/rims. Retain wool, hump guards and panel/hem roles; fit current profile and separate long-neck opening.'))
    (OUT/'controls.json').write_text(json.dumps(jobs, indent=2)+'\n')
    print('CURRENT_CLOSED_SHOULDER_CONTROLS', [(x['item'], x['variant']) for x in jobs])


if __name__ == '__main__':
    main()
