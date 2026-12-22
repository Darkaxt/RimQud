"""Lay 3D-rendered gear on an original 2D body drawing and check it against hand-marked regions.

  python tools/projection_proof.py --passes DIR --bodies DIR --marks marks.json --out DIR
The drawing's pixels are never changed; gear is only placed over them.
"""
import argparse, json, os
import numpy as np
from PIL import Image
from scipy import ndimage as nd

def edges(mask, sigma):
    """Left and right border per row, smoothed; rows without pixels take the nearest row."""
    rows = np.where(mask.any(1))[0]
    left = np.array([np.argmax(mask[r]) for r in rows], float)
    right = np.array([mask.shape[1] - 1 - np.argmax(mask[r][::-1]) for r in rows], float)
    y = np.arange(mask.shape[0])
    return [nd.gaussian_filter1d(np.interp(y, rows, e), sigma) for e in (left, right)]

def adjustment(form, drawing, sigma, limit):
    """Horizontal, row by row and non-folding: where to read the passes for each canvas pixel."""
    fl, fr = edges(form, sigma)
    dl, dr = edges(drawing, sigma)
    scale = np.clip((fr - fl) / np.maximum(dr - dl, 1), 1 / limit, limit)
    y, x = np.mgrid[:form.shape[0], :form.shape[1]].astype(np.float32)
    return y, (fl + fr)[:, None] / 2 + (x - (dl + dr)[:, None] / 2) * scale[:, None]

def read(a, at, empty):
    y, x = (np.rint(q).astype(int) for q in at)
    ok = (x >= 0) & (x < a.shape[1])
    out = a[y, np.clip(x, 0, a.shape[1] - 1)]
    out[~ok] = empty
    return out

COLOUR = {10: (126, 140, 152), 11: (96, 72, 52), 12: (140, 96, 58), 13: (140, 96, 58), 14: (196, 52, 44), 15: (50, 92, 190), 20: (176, 158, 124), 21: (96, 72, 52), 22: (132, 108, 78)}

DETAIL = (11, 12, 13, 21, 22)  # collar, straps, belt and trim take the item's second colour

def compose(z, body, over, adjust=0, shift=(0, 0), detail=1):
    drawing = np.array(body.getchannel('A')) > 60
    big = np.kron(drawing, np.ones((over, over), bool))
    form = z['form_part'] >= 0
    y, x = np.mgrid[:form.shape[0], :form.shape[1]].astype(np.float32)
    at = adjustment(form, big, 9 * over, adjust) if adjust else (y, x)
    at = (np.clip(at[0] - shift[1] * over, 0, form.shape[0] - 1), at[1] - shift[0] * over)
    g = {q: read(z['gear_' + q], at, e) for q, e in (('part', -1), ('depth', np.inf), ('normal', 0))}
    front = read(z['form_depth'], at, np.inf)
    there = g['part'] >= 0
    shown = there & (g['depth'] < front + .035)  # cloth resting on the body wins against small bumps
    light = np.array((-.45, .55, .70)) / np.linalg.norm((-.45, .55, .70))
    # The clothing art we follow is nearly all flat colour, so shadow is kept to a few large, clean shapes.
    lit = np.where(there, g['normal'].astype(np.float32) @ light, 0)
    dark = nd.gaussian_filter(lit, 7 * over) / (nd.gaussian_filter(there.astype(np.float32), 7 * over) + 1e-6) < .22
    rgb = np.zeros(there.shape + (4,), np.uint8)
    for number, c in COLOUR.items():
        rgb[g['part'] == number] = (*c, 255)
    rgb[dark & there, :3] = (rgb[dark & there, :3] * .72).astype(np.uint8)
    rgb[~shown] = 0
    label = np.where(shown, g['part'], -1)
    ink = nd.maximum_filter(label, 3) != nd.minimum_filter(label, 3)
    ink = nd.binary_dilation(ink, iterations=max(1, over * 3 // 4))
    seen = label >= 0  # the outline is heavier than the lines inside, as on the bodies
    ink |= nd.binary_dilation(seen, iterations=over) & ~nd.binary_erosion(seen, iterations=over * 2)
    if 'gear_line' in z:  # the garment recipe knows its own fold lines
        ink |= shown & (read(z['gear_line'], at, -1) > 0)
        inner_lines = False
    else:
        inner_lines = True
    # Otherwise: where the surface turns inward sharply. Short scraps are dropped.
    n = g['normal'].astype(np.float32) * there[..., None]
    weight = nd.gaussian_filter(there.astype(np.float32), 2 * over) + 1e-6
    nx, ny = (nd.gaussian_filter(n[..., i], 2 * over) / weight for i in (0, 1))
    turn = (np.gradient(ny, axis=0) - np.gradient(nx, axis=1)) * over
    wide = 9 * over
    inner = shown & (nd.maximum_filter(label, wide) == nd.minimum_filter(label, wide))  # away from part edges
    lab, count = nd.label((turn > .030) & inner, np.ones((3, 3)))
    strong = np.zeros(count + 1, bool)
    strong[np.unique(lab[(turn > .055) & inner])] = True
    strong &= nd.sum(np.ones_like(lab), lab, range(count + 1)) > 150 * over ** 2
    strong[0] = False
    ridge = turn > .72 * nd.maximum_filter(turn, 7 * over)  # only the middle of a fold, so lines stay thin
    if inner_lines:
        ink |= strong[lab] & ridge
    rgb[ink & nd.binary_dilation(shown, iterations=over)] = (12, 12, 12, 255)
    size = (body.width * detail, body.height * detail)
    layer = Image.fromarray(rgb).resize(size, Image.Resampling.BOX)
    picture = body.resize(size, Image.Resampling.LANCZOS) if detail > 1 else body.copy()
    picture.alpha_composite(layer)
    # Game files: white cloth with grey shadow and black ink, and a mask. Red takes the item's main colour, green its detail.
    visible = rgb[..., 3] > 0
    line_art = visible & (rgb[..., :3].max(-1) <= 12)
    white = np.where(visible[..., None], 255, 0).repeat(4, -1).astype(np.uint8)
    white[dark & visible, :3] = 184
    white[line_art, :3] = 12
    mask = np.zeros_like(white)
    mask[..., 3] = white[..., 3]
    detail_part = np.isin(g['part'], DETAIL)
    mask[visible & ~line_art & ~detail_part, 0] = 255
    mask[visible & ~line_art & detail_part, 1] = 255
    picture.info['files'] = [Image.fromarray(q).resize(size, Image.Resampling.BOX) for q in (white, mask)]
    small = lambda m: m.reshape(m.shape[0] // over, over, -1, over).mean((1, 3))
    return picture, small(shown), small(there), small(form if not adjust else read(z['form_part'], at, -1) >= 0), drawing

def check(shown, there, regions):
    y, x = np.mgrid[:shown.shape[0], :shown.shape[1]]
    rows = []
    for name, rule, cx, cy, radius in regions:
        spot = (x - cx) ** 2 + (y - cy) ** 2 <= radius ** 2
        wrong = float((shown[spot] < .99).mean() if rule == 'cover' else (shown[spot] > .01).mean())
        tested = bool(there[spot].any()) if rule != 'cover' else True
        rows.append({'region': name, 'rule': rule, 'wrong': round(wrong, 3), 'gear_present': tested})
    return rows

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for n in ('passes', 'bodies', 'marks', 'out'):
        p.add_argument('--' + n, required=True)
    p.add_argument('--detail', type=int, default=1, help='output size as a multiple of the drawing')
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)
    marks = json.load(open(a.marks))
    report = {}
    for view in ('south', 'east', 'north', 'west'):
        body = Image.open(f'{a.bodies}/body-{"east" if view == "west" else view}.png').convert('RGBA')
        regions = marks['east' if view == 'west' else view]
        if view == 'west':
            body = body.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            regions = [(n, r, body.width - 1 - x, y, s) for n, r, x, y, s in regions]
        z = np.load(f'{a.passes}/{view}.npz')
        z = {q: z[q] for q in z.files}
        over = z['form_part'].shape[0] // body.height
        entry = {}
        chosen = marks.get('adjust', {}).get('east' if view == 'west' else view, 0)  # largest width change allowed; 0 is none
        for name, adjust in (('plain', 0), ('chosen', chosen)):
            picture, shown, there, form, drawing = compose(z, body, over, adjust, detail=a.detail)
            entry[name] = {'outline_match': round(float(((form > .5) & drawing).sum() / ((form > .5) | drawing).sum()), 3),
                           'regions': check(shown, there, regions)}
            entry[name]['wrong'] = [q['region'] for q in entry[name]['regions'] if q['wrong'] > 0]
            entry[name]['untested'] = [q['region'] for q in entry[name]['regions'] if not q['gear_present']]
            picture.save(f'{a.out}/{view}-{name}.png')
            for q, kind in zip(picture.info['files'], ('gear', 'mask')):
                if name == 'chosen':
                    q.save(f'{a.out}/{view}-{kind}.png')
        # Each check has to be able to fail: push the gear in several directions and see which regions object.
        caught = set()
        for shift in ((60, 0), (-60, 0), (0, 60), (0, -60), (110, 0), (-110, 0), (0, 110), (0, -110)):
            _, shown, there, _, _ = compose(z, body, over, chosen, shift)
            caught |= {q['region'] for q in check(shown, there, regions) if q['wrong'] > 0}
        entry['never_fails'] = [r[0] for r in regions if r[0] not in caught]
        report[view] = entry
        print(view, {n: (entry[n]['outline_match'], 'wrong', entry[n]['wrong'], 'untested', entry[n]['untested']) for n in ('plain', 'chosen')},
              'never fails', entry['never_fails'])
    json.dump(report, open(a.out + '/report.json', 'w'), indent=1)
