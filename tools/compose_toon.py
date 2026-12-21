"""Turn toon_passes.py output into a drawing: two flat tones plus black outlines and form lines.

  python tools/compose_toon.py --passes DIR --out DIR [--height 335]
"""
import argparse, os
import numpy as np
from PIL import Image
from scipy import ndimage as nd

def drawing(z, line=1.0, height=335, light=(-.45, .55, .70), shade_at=.30, crease=.030, smooth=5, wool_from=None):
    """Return an RGBA uint8 drawing. Widths are fractions of the body height, so they survive rescaling."""
    m = z['mask']
    ys = np.where(m.any(1))[0]
    H = ys[-1] - ys[0] + 1
    n, d, ao = z['normal'].astype(np.float32), z['depth'].astype(np.float32), z['ao'].astype(np.float32)
    w = nd.gaussian_filter(m.astype(np.float32), smooth) + 1e-6
    def soft(x, s=smooth):
        k = nd.gaussian_filter(m.astype(np.float32), s) + 1e-6
        return nd.gaussian_filter(np.where(m, x, 0), s) / k
    ns = np.stack([soft(n[..., i]) for i in range(3)], -1)
    ns /= np.linalg.norm(ns, axis=-1, keepdims=True) + 1e-6
    L = np.array(light) / np.linalg.norm(light)
    lit = (ns @ L) * .8 + soft(ao, smooth * 2) * .35 - .15
    shade = nd.median_filter((lit < shade_at).astype(np.uint8), 9).astype(bool) & m
    # Overlap lines: a jump in depth between neighbouring pixels inside the body.
    far = np.where(m, d, d[m].max() + 1)
    jump = nd.maximum_filter(far, 3) - nd.minimum_filter(far, 3)
    overlap = (jump > .035) & nd.binary_erosion(m, iterations=2)
    # Fold lines: the smoothed surface turns inward (normals converge).
    conv = -(np.gradient(ns[..., 0], axis=1) - np.gradient(ns[..., 1], axis=0))
    strong, weak = conv > crease, conv > crease * .55
    lab, k = nd.label(weak, np.ones((3, 3)))
    size = nd.sum(weak, lab, range(k + 1))
    keep = np.zeros(k + 1, bool)
    keep[np.unique(lab[strong])] = True
    keep &= size > (H * .035) ** 2 * .35
    keep[0] = False
    fold = keep[lab] & nd.binary_erosion(m, iterations=3)
    # Wool: below this height creases become grey tufts; only the outline and overlapping legs stay black.
    if wool_from is not None:
        wool = np.zeros_like(m)
        wool[ys[0] + int(H * wool_from):] = True
        tuft = nd.binary_dilation(fold & wool, iterations=max(1, round(H * .003)))
        shade = np.where(wool, nd.binary_opening(tuft, iterations=2) | (shade & (ao < .55)), shade) & m
        fold &= ~wool
        near = nd.binary_dilation(jump > .12, iterations=2)
        overlap &= ~wool | near
    r = lambda f: max(1, int(round(H * f * line)))
    disk = lambda q: np.hypot(*np.mgrid[-q:q + 1, -q:q + 1]) <= q + .3
    outer = nd.binary_dilation(m, disk(r(.0085))) & ~nd.binary_erosion(m, disk(r(.003)))
    ink = outer | nd.binary_dilation(overlap, disk(r(.0035))) | fold
    out = np.zeros(m.shape + (4,), np.uint8)
    out[m] = (247, 246, 243, 255)
    out[shade] = (188, 187, 185, 255)
    out[ink] = (12, 12, 12, 255)
    im = Image.fromarray(out)
    im = im.resize((round(im.width * height / H), round(im.height * height / H)), Image.Resampling.LANCZOS)
    return im.crop(im.getchannel('A').point(lambda v: 255 * (v > 8)).getbbox())

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--passes', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--height', type=int, default=335)
    p.add_argument('--wool-from', type=float)
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for v in ('south', 'east', 'north', 'west'):
        drawing(np.load(f'{a.passes}/{v}.npz'), height=a.height, wool_from=a.wool_from).save(f'{a.out}/{v}.png')
