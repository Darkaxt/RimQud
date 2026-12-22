"""Build the hidden sheeptaur fitting form: a repaired human torso on a smooth four-legged body.

Used only to fit armour and clothes. The original 2D drawing, with its wool, is the body shown in the game.

  python tools/build_sheeptaur_body.py --torso sheeptaur-fit.npz --out sheeptaur-built.npz

Shapes are placed in pixels of the 393x340 Mali side drawing (u right, row down) so they can be checked against it.
The side drawings show a slight stride, the front and back drawings do not, so there are two poses of one form.
"""
import argparse
import numpy as np

K, MID_U, MID_ROW = 170.0, 196.5, 170.0
TORSO, BODY, TAIL, LEGS = 0, 1, 2, 3  # part numbers; legs are 3 to 6

def ellipsoid(u, row, x, ru, rrow, rx, tilt=0, n=72):
    """Centre (u, row) and radii in drawing pixels; x and rx are sideways, in the same pixels."""
    a, b = np.meshgrid(np.linspace(0, 2 * np.pi, n, endpoint=False), np.linspace(0, np.pi, n // 2 + 1))
    p = np.stack([rx * np.sin(b) * np.cos(a), ru * np.sin(b) * np.sin(a), rrow * np.cos(b)], -1).reshape(-1, 3)
    c, s = np.cos(np.radians(tilt)), np.sin(np.radians(tilt))
    p[:, 1], p[:, 2] = c * p[:, 1] - s * p[:, 2], s * p[:, 1] + c * p[:, 2]
    v = p / K + [x / K, -(u - MID_U) / K, -(row - MID_ROW) / K]
    f = []
    for i in range(n // 2):
        for j in range(n):
            q, w = i * n + j, i * n + (j + 1) % n
            f += [(q, q + n, w), (w, q + n, w + n)]
    return v, np.array(f)

SHAPES = [
    # part, centre u, row, sideways, radii u, row, sideways, tilt
    (BODY, 170, 236, 0, 118, 76, 74, 0),     # barrel
    (BODY, 92, 226, 0, 62, 66, 78, 0),       # rump
    (BODY, 278, 222, 0, 60, 66, 76, 0),      # chest
    (BODY, 262, 172, 0, 46, 40, 58, 0),      # wool collar over the waist
    (BODY, 304, 172, 0, 46, 50, 62, 0),      # belly between chest and collar
]
def legs(stride):
    # The actor's right side (-X) is the near side in the east drawing.
    out = [(TAIL, 24, 208, 0, 24, 26, 22, 0) if stride else (TAIL, 24, 230, 0, 24, 23, 21, 0)]
    for side, hind, front in ((-1, 105, 265), (1, 64, 316)) if stride else ((-1, 84, 290), (1, 84, 290)):
        leg = LEGS + (0 if side < 0 else 2)
        out += [
            (leg, hind + 2, 252, side * 44, 40, 52, 34, 0), (leg, hind, 304, side * 43, 33, 34, 31, 0),
            (leg + 1, front, 254, side * 58, 38, 52, 32, 0), (leg + 1, front, 304, side * 60, 32, 34, 32, 0),
        ]
    return out

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--torso', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--even-legs', action='store_true', help='pose for the front and back drawings')
    p.add_argument('--waist', type=float, default=.15, help='height where the torso is cut; the collar covers the seam')
    a = p.parse_args()
    z = np.load(a.torso)
    v, f = z['v'].astype(float), z['f']
    f = f[(v[f][:, :, 2] > a.waist).all(1)]
    used, f = np.unique(f, return_inverse=True)
    V, F, P = [v[used]], [f.reshape(-1, 3)], [np.full(len(used), TORSO)]
    for part, *shape in SHAPES + legs(not a.even_legs):
        w, g = ellipsoid(*shape)
        F.append(g + sum(map(len, V)))
        V.append(w)
        P.append(np.full(len(w), part))
    np.savez_compressed(a.out, v=np.concatenate(V).astype(np.float32), f=np.concatenate(F).astype(np.int32),
                        part=np.concatenate(P).astype(np.int32))
    print({'verts': sum(map(len, V)), 'legs': 4})
