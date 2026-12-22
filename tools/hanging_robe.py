"""A belted robe that hangs from a fitting form, built as one clean sheet.

  python tools/hanging_robe.py --form form-south.npz --out scene.npz --top 0.84 [--neck 0.42 -0.15] [--west]

The robe is a radius for each direction and height. Going down, the cloth rests on the body where the body is widest and hangs
from there; hollows are bridged. The belt pulls it in, and below the belt it opens into a few folds that grow towards the hem.
Tightness, flare and fold depth are plain numbers, so the same robe can be made for every body. The recipe also says where the
fold lines are (gear_line: above zero is ink), so nothing has to be guessed from the picture.
"""
import argparse
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from ease_surface import solid

ROBE, BELT, TRIM = 20, 21, 22
N, STEP = 360, .01

def slices(grid, lo, step, heights):
    """Centre line and radius of the body for each height and direction. Direction 0 is the front (-Y)."""
    t = np.linspace(0, 2 * np.pi, N, endpoint=False)
    out = np.stack([np.sin(t), -np.cos(t)], -1)
    layers = [np.argwhere(grid[:, :, k]) * step + lo[:2] for k in range(grid.shape[2])]
    zs = lo[2] + (np.arange(grid.shape[2]) + .5) * step
    good = np.array([len(q) > 20 for q in layers])
    middle = np.array([(q.min(0) + q.max(0)) / 2 if g else (0, 0) for q, g in zip(layers, good)], float)
    middle = np.stack([nd.gaussian_filter1d(np.interp(zs, zs[good], middle[good, i]), 12) for i in (0, 1)], -1)
    r = np.zeros((len(zs), N))
    for k, q in enumerate(layers):
        if good[k]:
            d = q - middle[k]
            a = np.arctan2(d[:, 0], -d[:, 1]) % (2 * np.pi)
            b = (a / (2 * np.pi) * N).astype(int) % N
            np.maximum.at(r[k], b, np.hypot(d[:, 0], d[:, 1]))
            hole = r[k] == 0
            if hole.any():
                r[k][hole] = np.interp(np.where(hole)[0], np.where(~hole)[0], r[k][~hole], period=N)
    raw = nd.maximum_filter(r, (3, 9), mode=('nearest', 'wrap')) + step
    r = nd.gaussian_filter(r, (1.5, 4), mode=('nearest', 'wrap'))
    at = lambda table: np.stack([np.interp(heights, zs, table[:, i]) for i in range(table.shape[1])], -1)
    return at(middle), at(r), at(raw), out

def hang(body, skin, z, belt, hem, ease, flare, folds, seed, pull):
    rng = np.random.default_rng(seed)
    r = np.zeros_like(body)
    bridge = lambda q: nd.gaussian_filter1d(nd.maximum_filter1d(q, 21, mode='wrap'), 9, mode='wrap')
    for i in range(len(z)):  # z runs from the top down
        rest = body[i] + ease
        if i == 0:
            r[i] = rest
            continue
        r[i] = np.maximum(rest, r[i - 1] + (-pull if z[i] > belt else flare) * STEP)
        r[i] = np.maximum(r[i], .985 * bridge(rest))
        if abs(z[i] - belt) < STEP:  # start again from the waist
            r[i] = np.maximum(body[i], .96 * bridge(body[i])) + .5 * ease
    # Above the belt the cloth bags a little over it.
    waist = r[np.argmin(abs(z - belt))]
    near = np.clip((z - belt) / .30, 0, 1)[:, None]
    r = np.where((z > belt)[:, None], waist + (r - waist) * near * near * (3 - 2 * near), r)
    # Folds: rounded ridges with narrow valleys, uneven in spacing and depth.
    t = np.linspace(0, 1, N, endpoint=False)
    knots = np.sort((np.arange(folds) + rng.uniform(-.28, .28, folds)) / folds)
    depth = rng.uniform(.6, 1.25, folds)
    d = np.abs((t[:, None] - knots + .5) % 1 - .5) * folds
    valley = (depth * np.exp(-(d / .17) ** 2)).sum(1) - .35 * (depth * np.exp(-((d - .42) / .2) ** 2)).sum(1)
    low = np.clip((belt - z) / (belt - hem), 0, 1)[:, None] ** .7
    line = np.full_like(r, -1.0)
    reach = np.clip((belt - z - .05) / (belt - hem), 0, 1)[:, None]
    for k in range(folds):  # thin at the belt, heavier towards the hem; shallow folds start lower
        start = .10 + .35 * (1.25 - depth[k])
        width = .0105 * depth[k] * np.clip((reach - start) / .45, 0, 1) ** .7
        line = np.maximum(line, np.where(reach > start, width - d[None, :, k] / folds * 2 * np.pi * r, -1))
    r = r + .060 * low * (1.05 - valley)  # push the cloth out between folds instead of cutting into the body
    # Short creases where the belt gathers the cloth.
    gather = np.clip(1 - np.abs(z - belt) / .22, 0, 1)[:, None] ** 1.5
    r = r - .022 * gather * np.roll(valley, N // (2 * folds)) * (np.abs(z - belt) > .03)[:, None]
    # Drag folds: from each shoulder down towards the middle of the belt, front and back.
    top = z[np.argmax(body.max(1))]
    down = np.clip((top - z) / (top - belt), 0, 1)
    for start, end, size in ((.17, .05, 1), (.83, .95, 1), (.33, .45, .8), (.67, .55, .8), (.13, .10, .6), (.87, .92, .6)):
        path = start + (end - start) * down
        away = np.abs((t[None] - path[:, None] + .5) % 1 - .5)
        hold = (np.sin(np.pi * down) ** .7 * (z > belt))[:, None]
        width = .0095 * size * np.sin(np.pi * np.clip((down - .12) / .72, 0, 1))[:, None]
        line = np.maximum(line, np.where(width > .001, width - away * 2 * np.pi * r, -1))
        r = r + .030 * size * hold * (np.exp(-(away / .040) ** 2) - np.exp(-(away / .014) ** 2))
    return line, np.maximum(r, nd.gaussian_filter(skin, (1, 3), mode=('nearest', 'wrap')))  # never inside the body

def sheet(centre, r, out, z, closed_top):
    v = np.concatenate([centre[:, None] + r[..., None] * out[None], np.repeat(z[:, None, None], N, 1)], -1)
    m = len(z)
    i, j = np.mgrid[:m - 1, :N]
    a, b = i * N + j, i * N + (j + 1) % N
    f = np.concatenate([np.stack([a, a + N, b], -1).reshape(-1, 3), np.stack([b, a + N, b + N], -1).reshape(-1, 3)])
    v = v.reshape(-1, 3)
    if closed_top:
        v = np.concatenate([v, [[*centre[0], z[0]]]])
        k = np.arange(N)
        f = np.concatenate([f, np.stack([np.full(N, len(v) - 1), k, (k + 1) % N], -1)])
    return v, f

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--form', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--top', type=float, required=True)
    p.add_argument('--hem', type=float, default=-1.03)
    p.add_argument('--belt', type=float, default=-.38)
    p.add_argument('--ease', type=float, default=.035)
    p.add_argument('--pull', type=float, default=.45, help='how fast the cloth above the belt falls back to the body')
    p.add_argument('--flare', type=float, default=.07)
    p.add_argument('--folds', type=int, default=9)
    p.add_argument('--seed', type=int, default=3)
    p.add_argument('--neck', type=float, nargs=2, help='leave out the form above this height and in front of this depth')
    p.add_argument('--collar', type=float, default=.10, help='width of the collar round a free neck')
    p.add_argument('--west', action='store_true')
    a = p.parse_args()
    data = np.load(a.form)
    v, f = data['v'].astype(float), data['f']
    part = np.zeros(len(v), int)
    keep = f
    if a.neck:
        c = v[f].mean(1)
        keep = f[~((c[:, 2] > a.neck[0]) & (c[:, 1] < a.neck[1]))]
    grid, lo, step = solid(v, keep, part, [0])
    z = np.arange(a.top, a.hem - STEP / 2, -STEP)
    centre, body, skin, out = slices(grid, lo, step, z)
    line, r = hang(body, skin, z, a.belt, a.hem, a.ease, a.flare, a.folds, a.seed, a.pull)
    V, F, P, L = [], [], [], []

    def add(q, t, number, ink=-1.0):
        F.append(t + sum(map(len, V)))
        V.append(q)
        P.append(np.broadcast_to(number, len(q)))
        L.append(np.broadcast_to(ink, len(q)))

    q, t = sheet(centre, r, out, z, bool(a.neck))
    number = np.full(len(q), ROBE)
    row = np.minimum(np.arange(len(q)) // N, len(z) - 1)
    number[z[row] < a.hem + .045] = TRIM
    if a.neck:
        number[-1] = ROBE
        neck = v[np.unique(f[(c[:, 2] > a.neck[0]) & (c[:, 1] < a.neck[1])])]  # a collar follows the neck it leaves free
        number[cKDTree(neck).query(q)[0] < a.collar] = TRIM
    else:
        number[z[row] > a.top - .045] = TRIM
    ink = np.append(line.ravel(), -1.0)[:len(q)] if a.neck else line.ravel()
    add(q, t, number, np.where(number == ROBE, ink, -1.0))
    near = np.abs(z - a.belt) <= .035
    belt = nd.gaussian_filter1d(r[near].max(0), 6, mode='wrap') + .012
    add(*sheet(centre[near], np.repeat(belt[None], near.sum(), 0), out, z[near], False), BELT)
    if a.west:
        for q in V:
            q[:, 0] *= -1
        v[:, 0] *= -1
    np.savez_compressed(a.out, form_v=v.astype(np.float32), form_f=f, form_part=part, gear_v=np.concatenate(V).astype(np.float32),
                        gear_f=np.concatenate(F).astype(np.int32), gear_part=np.concatenate(P).astype(np.int32),
                        gear_line=np.concatenate(L).astype(np.float32))
