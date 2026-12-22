"""Plain test gear for the projection proof: shell, collar, girth, hanging tab and one mark per side. Not game art.

  python tools/proof_gear.py --form sheeptaur-built.npz --out gear.npz [--west]

--west prepares the west view: form and shell are mirrored so the near leg matches the mirrored drawing, while the two
side marks stay on their true sides (round on the actor's right, square on the left).
"""
import argparse
import numpy as np
from build_sheeptaur_body import K, MID_ROW, MID_U, BODY, ellipsoid
from ease_surface import solid, surface

SHELL, COLLAR, GIRTH, TAB, MARK_RIGHT, MARK_LEFT = 10, 11, 12, 13, 14, 15
RIGHT = -1  # an actor facing south (-Y) has its right side at -X

def box(u, row, x, du, drow, dx):
    q = np.array([[i, j, k] for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)], float)
    v = np.stack([(x + q[:, 0] * dx) / K, -(u + q[:, 1] * du - MID_U) / K, -(row + q[:, 2] * drow - MID_ROW) / K], -1)
    f = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]
    return v, np.array(f)

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--form', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--ease', type=float, default=.03)
    p.add_argument('--west', action='store_true')
    a = p.parse_args()
    z = np.load(a.form)
    v, f, part = z['v'].astype(float), z['f'], z['part']
    V, F, P = [], [], []
    def add(w, g, number):
        F.append(np.asarray(g) + sum(map(len, V)))
        V.append(np.asarray(w, float))
        P.append(np.full(len(w), number))
    grid = solid(v, f, part, [0, BODY])
    w, g = surface(*grid, a.ease)
    top = np.interp(w[:, 1], [-1.1, -.3], [.80, .88])  # neck opening, a little lower in front
    cut = lambda q, keep: (lambda used, back: (q[used], back.reshape(-1, 3)))(*np.unique(g[keep[g].all(1)], return_inverse=True))
    add(*cut(w, w[:, 2] < top), SHELL)
    w2, g = surface(*grid, a.ease + .03)
    top2 = np.interp(w2[:, 1], [-1.1, -.3], [.80, .88])
    add(*cut(w2, (w2[:, 2] < top2 + .04) & (w2[:, 2] > top2 - .05)), COLLAR)
    # Girth: a ring round the chest at the front leg, so the near leg must hide it.
    t = np.linspace(0, 2 * np.pi, 97)[:-1]
    ring = [np.stack([86 * np.cos(t) / K, np.full(96, -(268 + du - MID_U) / K), -(222 + 80 * np.sin(t) - MID_ROW) / K], -1) for du in (-7, 7)]
    i = np.arange(96)
    j = (i + 1) % 96
    add(np.concatenate(ring), np.concatenate([np.stack([i, j, i + 96], -1), np.stack([j, j + 96, i + 96], -1)]), GIRTH)
    add(*box(316, 303, 0, 6, 24, 6), TAB)  # hangs on the centre line, in front of the far leg
    if a.west:
        for w in V:
            w[:, 0] *= -1
        v[:, 0] *= -1
    add(*ellipsoid(150, 215, RIGHT * 80, 13, 13, 9), MARK_RIGHT)
    add(*box(150, 215, -RIGHT * 82, 12, 12, 8), MARK_LEFT)
    np.savez_compressed(a.out, form_v=v.astype(np.float32), form_f=f, form_part=part, gear_v=np.concatenate(V).astype(np.float32),
                        gear_f=np.concatenate(F).astype(np.int32), gear_part=np.concatenate(P).astype(np.int32))
