"""A plain loose robe on an upright fitting form: snug at the shoulders, wider at the hem. First cut, no folds yet.

  python tools/proof_robe.py --form form-south.npz --out scene.npz [--neck 0.42 -0.15] [--west]

--neck Z Y leaves out the form above height Z and in front of depth Y, so a dromad's neck stays free while the robe goes over
the hump. A ring round the hump passes behind the neck to test that order. On short necks --back-collar does the same.
"""
import argparse
import numpy as np
from ease_surface import solid, surface

ROBE, BELT, RING, MARK_RIGHT, MARK_LEFT = 20, 21, 12, 14, 15

def band(a, b, z0, z1, y=0.0):
    t = np.linspace(0, 2 * np.pi, 97)[:-1]
    r = [np.stack([a * np.cos(t), y + b * np.sin(t), np.full(96, z)], -1) for z in (z0, z1)]
    i, j = np.arange(96), (np.arange(96) + 1) % 96
    return np.concatenate(r), np.concatenate([np.stack([i, j, i + 96], -1), np.stack([j, j + 96, i + 96], -1)])

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--form', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--neck', type=float, nargs=2)
    p.add_argument('--shoulder', type=float, default=.3)
    p.add_argument('--hem', type=float, default=-1.03)
    p.add_argument('--ease', type=float, nargs=2, default=(.025, .11), help='at the shoulder and at the hem')
    p.add_argument('--top', type=float, help='cut the garment here to leave a short neck free')
    p.add_argument('--back-collar', type=float, nargs=4, help='half ring behind the neck: half width, depth, bottom, top')
    p.add_argument('--west', action='store_true')
    a = p.parse_args()
    z = np.load(a.form)
    v, f = z['v'].astype(float), z['f']
    part = np.zeros(len(v), int)
    keep = f
    if a.neck:
        c = v[f].mean(1)
        keep = f[~((c[:, 2] > a.neck[0]) & (c[:, 1] < a.neck[1]))]
    ease = lambda h: np.interp(h, [a.hem, a.shoulder], a.ease[::-1])
    grid = solid(v, keep, part, [0])
    w, g = surface(*grid, ease, 3.0)
    V, F, P = [], [], []
    def add(q, t, number):
        F.append(t + sum(map(len, V)))
        V.append(q)
        P.append(np.full(len(q), number))
    def cut(q, t, ok):
        used, back = np.unique(t[ok[t].all(1)], return_inverse=True)
        return q[used], back.reshape(-1, 3)
    add(*cut(w, g, (w[:, 2] > a.hem) & (w[:, 2] < (a.top or 9))), ROBE)
    w2, g2 = surface(*grid, lambda h: ease(h) + .02, 3.0)
    add(*cut(w2, g2, abs(w2[:, 2] + .42) < .035), BELT)
    if a.neck:
        add(*band(.27, .25, .56, .62, .02), RING)
    if a.back_collar:
        q, t = band(*a.back_collar, -.02)
        add(*cut(q, t, q[:, 1] > -.03), RING)
    if a.west:
        for q in V:
            q[:, 0] *= -1
        v[:, 0] *= -1
    from build_sheeptaur_body import ellipsoid
    for side, number in ((-1, MARK_RIGHT), (1, MARK_LEFT)):  # the actor's right is -X
        q, t = ellipsoid(0, 0, 0, 7, 7, 5)
        q = q - q.mean(0)
        x = abs(w[abs(w[:, 2]) < .05][:, 0]).max()
        add(q + [side * (x + .01), .05, 0.0], t, number)
    np.savez_compressed(a.out, form_v=v.astype(np.float32), form_f=f, form_part=part, gear_v=np.concatenate(V).astype(np.float32),
                        gear_f=np.concatenate(F).astype(np.int32), gear_part=np.concatenate(P).astype(np.int32))
