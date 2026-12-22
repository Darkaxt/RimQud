"""Look at a fitting form through a view's camera and move its 3D parts until the outline meets the 2D template.

  python tools/fit_form_to_view.py --form form.npz --template body-south.png --view south --origin 383.5 490 --out form-south.npz

Every part (torso, body shapes, tail, each leg) is moved and stretched on its own, using only the stretch of outline that
belongs to it, so widening the haunches does not drag the front legs along. Legs drawn in front of the body have lines inside
the outline; those are given as a few traced points per leg (--contours) and the leg follows them instead. A part may only
move and stretch a little, and the best round is kept. Depth away from the camera is never changed.
"""
import argparse, json
import numpy as np
from PIL import Image
from scipy import ndimage as nd

SCREEN = {'south': (0, 1), 'north': (0, -1), 'east': (1, -1)}  # which axis runs right on screen, and its sign

def fill(x, y, size):
    m = np.zeros(size, bool)
    m[np.clip(y.round().astype(int), 0, size[0] - 1), np.clip(x.round().astype(int), 0, size[1] - 1)] = True
    return nd.binary_fill_holes(nd.binary_closing(m, iterations=4))

def border(m):
    return m & ~nd.binary_erosion(m)

def iou(a, b):
    return float((a & b).sum() / (a | b).sum())

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for n in ('form', 'template', 'view', 'out'):
        p.add_argument('--' + n, required=True)
    p.add_argument('--origin', type=float, nargs=2, required=True)
    p.add_argument('--scale', type=float, default=170)
    p.add_argument('--rounds', type=int, default=30)
    p.add_argument('--contours', help='marks file with leg_lines per view')
    p.add_argument('--move', type=float, default=22, help='largest shift of a part in template pixels')
    a = p.parse_args()
    z = np.load(a.form)
    v = z['v'].astype(float)
    part = z['part'] if 'part' in z.files else np.zeros(len(v), int)  # a plain generated body is one part
    target = np.array(Image.open(a.template).convert('RGBA').getchannel('A')) > 60
    target = nd.binary_opening(nd.binary_closing(target, iterations=5), iterations=5)  # ignore single tufts
    size = target.shape
    axis, sign = SCREEN[a.view]
    x = a.origin[0] + sign * v[:, axis] * a.scale
    y = a.origin[1] - v[:, 2] * a.scale
    # Shapes with the same part number are separate pieces; split them by their vertex runs.
    piece = np.zeros(len(v), int)
    runs = np.where(np.diff(part) != 0)[0] + 1
    piece[runs] = 1
    size_of_shape = 72 * 37
    piece = np.cumsum(piece)
    if part.any():
        first = np.where(part != 0)[0][0]
        piece[first:] = 1 + (np.arange(len(v) - first) // size_of_shape)
    lines = json.load(open(a.contours)).get('leg_lines', {}).get(a.view, {}) if a.contours else {}
    lines = {int(k): np.array(q, float) for k, q in lines.items()}
    for number in np.unique(part[part >= 3]):  # thigh and foot move together
        piece[part == number] = 1000 + number
    ids = np.unique(piece)
    near = nd.distance_transform_edt(~border(target), return_distances=False, return_indices=True)
    x0, y0 = x.copy(), y.copy()
    state = {i: np.array([1., 0, 1., 0]) for i in ids}  # stretch and shift, right and down
    draw = lambda: {i: fill(x[piece == i], y[piece == i], size) for i in ids}
    masks = draw()
    before = iou(np.any(list(masks.values()), 0), target)
    best = (before, x.copy(), y.copy())
    for step in range(a.rounds):
        rim = border(np.any(list(masks.values()), 0))
        for i in ids:
            mine, own = piece == i, border(masks[i])
            if i - 1000 in lines:  # follow the traced leg line
                t = lines[i - 1000]
                oy, ox = np.where(own)
                k = np.argmin((t[:, :1] - ox) ** 2 + (t[:, 1:] - oy) ** 2, 1)
                ex, ey, dx, dy = ox[k], oy[k], t[:, 0] - ox[k], t[:, 1] - oy[k]
                trust = 1
            else:
                ey, ex = np.where(rim & nd.binary_dilation(own))
                if len(ey) < 12:
                    continue
                dx, dy = near[1][ey, ex] - ex, near[0][ey, ex] - ey
                ok = np.hypot(dx, dy) < 40
                if ok.sum() < 12:
                    continue
                ex, ey, dx, dy = ex[ok], ey[ok], dx[ok], dy[ok]
                trust = min(1, 3 * ok.sum() / own.sum())  # little visible outline, little say
            for k, (q0, e, d) in enumerate(((x0, ex, dx), (y0, ey, dy))):
                if k == 1 and i == 0 and len(ids) > 1:
                    continue  # the torso keeps its height
                c, half = q0[mine].mean(), np.ptp(q0[mine]) / 2 + 1e-6
                t = (e - c - state[i][2 * k + 1]) / half
                A = np.stack([t, np.ones(len(t))], 1)
                g, b = np.linalg.solve(A.T @ A + np.diag([.4, .05]) * len(t), A.T @ d)
                state[i][2 * k] = np.clip(state[i][2 * k] + .5 * trust * g / half, .8, 1.4)
                state[i][2 * k + 1] = np.clip(state[i][2 * k + 1] + .5 * trust * b, -a.move, a.move)
            for k, (q, q0) in enumerate(((x, x0), (y, y0))):
                c = q0[mine].mean()
                q[mine] = c + (q0[mine] - c) * state[i][2 * k] + state[i][2 * k + 1]
        masks = draw()
        now = iou(np.any(list(masks.values()), 0), target)
        if now > best[0] or step == 0 and lines:
            best = (now, x.copy(), y.copy())
    after, x, y = best
    v[:, axis] = sign * (x - a.origin[0]) / a.scale
    v[:, 2] = (a.origin[1] - y) / a.scale
    np.savez_compressed(a.out, v=v.astype(np.float32), f=z['f'], part=part)
    print(json.dumps({'view': a.view, 'outline_before': round(before, 3), 'outline_after': round(after, 3)}))
