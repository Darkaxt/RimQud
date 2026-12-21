"""Bend a cleaned body mesh until its front and side outlines match the Mali drawings.

Generator specks are smoothed first. The front drawing drives width, the side drawing drives depth. The bend is
deliberately coarse (lean, length, large masses): chasing the outline to 99% crushes the anatomy inside it, so
judge the drawn views, never the overlap number alone.
  python tools/fit_body_to_drawings.py --mesh clean.npz --south S.png --east E.png --out fitted.npz
"""
import argparse, json
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.sparse import coo_matrix, diags

H, W = 400, 1000  # raster used for outlines; the body is always H tall

def outline_target(path):
    i = Image.open(path).convert('RGBA')
    i = i.crop(i.getchannel('A').point(lambda v: 255 * (v > 60)).getbbox())
    i = i.resize((round(i.width * H / i.height), H))
    m = np.zeros((H + 200, W), bool)
    x = (W - i.width) // 2
    m[100:100 + H, x:x + i.width] = np.array(i.getchannel('A')) > 60
    return m

def raster(u, r):
    m = np.zeros((H + 200, W), bool)
    m[np.clip(r.round().astype(int), 0, H + 199), np.clip(u.round().astype(int), 0, W - 1)] = True
    return nd.binary_fill_holes(nd.binary_closing(m, iterations=3))

def edge(m): return m & ~nd.binary_erosion(m)
def iou(a, b): return float((a & b).sum() / (a | b).sum())

def register(u, r, target, horizontal_only, steps=((110, 10), (60, 10), (40, 6))):
    """Move raster points (u right, r down) so that their outline meets the target outline."""
    te = edge(target)
    near = nd.distance_transform_edt(~te, return_distances=False, return_indices=True)
    for sigma, count in steps:
        for _ in range(count):
            m = raster(u, r)
            e = edge(m)
            y, x = np.where(e)
            dy, dx = near[0][y, x] - y, near[1][y, x] - x
            cap = sigma * .6
            weight, fx, fy = (np.zeros(e.shape) for _ in range(3))
            weight[y, x] = 1
            fx[y, x], fy[y, x] = np.clip(dx, -cap, cap), np.clip(dy, -cap, cap)
            k = nd.gaussian_filter(weight, sigma) + 1e-9
            gx, gy = nd.gaussian_filter(fx, sigma) / k, nd.gaussian_filter(fy, sigma) / k
            at = np.stack([r, u])
            u = u + .7 * nd.map_coordinates(gx, at, order=1, mode='nearest')
            if not horizontal_only:
                r = r + .7 * nd.map_coordinates(gy, at, order=1, mode='nearest')
    return u, r, iou(raster(u, r), target)

def smoother(v, f):
    """Return step(points, amount): move each point towards the mean of its neighbours."""
    i = np.concatenate([f[:, 0], f[:, 1], f[:, 2], f[:, 1], f[:, 2], f[:, 0]])
    j = np.concatenate([f[:, 1], f[:, 2], f[:, 0], f[:, 0], f[:, 1], f[:, 2]])
    A = coo_matrix((np.ones(len(i)), (i, j)), shape=(len(v),) * 2).tocsr()
    A.data[:] = 1
    M = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
    return lambda q, amount: q + amount * (M @ q - q)

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for n in ('mesh', 'south', 'east', 'out'): p.add_argument('--' + n, required=True)
    p.add_argument('--despeckle', type=int, default=20, help='shrink-free smoothing passes')
    p.add_argument('--iron-back', default='', help='top,bottom as fractions of height: flatten texture on the rear there')
    a = p.parse_args()
    z = np.load(a.mesh)
    v = z['v'].astype(np.float64)
    step = smoother(v, z['f'])
    for _ in range(a.despeckle):
        v = step(step(v, .5), -.53)
    if a.iron_back:
        top, bottom = map(float, a.iron_back.split(','))
        lo, hi = v.min(0), v.max(0)
        h = (hi[2] - v[:, 2]) / (hi[2] - lo[2])
        body = h < bottom
        middle = np.median(v[body, 1])
        w = np.clip((h - top) / .04, 0, 1) * np.clip((bottom - h) / .05, 0, 1) * np.clip((v[:, 1] - middle) / .05, 0, 1)
        for _ in range(500):
            v = v + w[:, None] * (step(v, .6) - v)
    lo, hi = v.min(0), v.max(0)
    k = H / (hi[2] - lo[2])
    row = 100 + (hi[2] - v[:, 2]) * k
    front = W / 2 + (v[:, 0] - (lo[0] + hi[0]) / 2) * k
    side = W / 2 - (v[:, 1] - (lo[1] + hi[1]) / 2) * k  # facing east: the front (-Y) is on the right
    ts, te = outline_target(a.south), outline_target(a.east)
    log = {'south_before': iou(raster(front, row), ts), 'east_before': iou(raster(side, row), te)}
    # Start the side from the drawing's overall length, then let the fields find the lean.
    cols = np.where(te.any(0))[0]
    side = W / 2 + (side - W / 2) * (cols[-1] - cols[0]) / (side.max() - side.min())
    side, row2, log['east_after'] = register(side, row, te, False)
    front, _, log['south_after'] = register(front, row2, ts, True)
    out = np.stack([(front - W / 2) / k, -(side - W / 2) / k, -(row2 - 100 - H / 2) / k], -1)
    np.savez_compressed(a.out, v=out.astype(np.float32), f=z['f'])
    print(json.dumps({q: round(w, 3) for q, w in log.items()}))
