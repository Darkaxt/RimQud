"""One smooth closed surface at a chosen distance from a fitting form. The distance is the garment's ease."""
import numpy as np
from scipy import ndimage as nd

def solid(v, f, parts, wanted, step=.014, pad=.3):
    """Fill the chosen parts of a form as one solid on a grid."""
    keep = f[np.isin(parts[f[:, 0]], wanted)]
    lo = v[np.unique(keep)].min(0) - pad
    size = np.ceil((v[np.unique(keep)].max(0) + pad - lo) / step).astype(int)
    grid = np.zeros(size, bool)
    for part in wanted:
        one = np.zeros(size, bool)
        a, b, c = (v[f[parts[f[:, 0]] == part][:, i]] for i in range(3))
        for i in np.linspace(0, 1, 7):
            for j in np.linspace(0, 1 - i, 7):
                q = ((a + i * (b - a) + j * (c - a) - lo) / step).astype(int)
                one[q[:, 0], q[:, 1], q[:, 2]] = True
        one = nd.binary_closing(one, iterations=2)
        for z in range(size[2]):  # slices close even where the torso was cut open
            one[:, :, z] = nd.binary_fill_holes(one[:, :, z])
        grid |= one
    return grid, lo, step

def surface(grid, lo, step, ease, smooth=2.0):
    """Surface nets on the smoothed distance field; returns vertices and outward triangles."""
    d = (nd.distance_transform_edt(~grid) - nd.distance_transform_edt(grid)) * step
    if callable(ease):  # ease may change with height: snug shoulders, loose hem
        ease = ease(lo[2] + np.arange(grid.shape[2]) * step)
    d = nd.gaussian_filter(d, smooth) - ease
    inside = d < 0
    n = np.array(d.shape) - 1
    total, count = np.zeros((*n, 3)), np.zeros(n)
    corner = lambda o: tuple(slice(o[i], o[i] + n[i]) for i in range(3))
    base = np.stack(np.mgrid[:n[0], :n[1], :n[2]], -1).astype(float)
    corners = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    for o in corners:
        for axis in range(3):
            if o[axis] == 0:
                e = tuple(1 if i == axis else o[i] for i in range(3))
                p, q = d[corner(o)], d[corner(e)]
                cross = (p < 0) != (q < 0)
                t = np.where(cross, p / np.where(cross, p - q, 1), 0)
                at = base + np.array(o)
                at[..., axis] += t
                total += at * cross[..., None]
                count += cross
    used = count > 0
    number = np.full(n, -1)
    number[used] = np.arange(used.sum())
    v = total[used] / count[used][:, None] * step + lo
    f = []
    for axis in range(3):
        u, w = (axis + 1) % 3, (axis + 2) % 3
        s0, s1 = [slice(1, -1)] * 3, [slice(1, -1)] * 3
        s0[axis], s1[axis] = slice(0, -1), slice(1, None)
        p, q = inside[tuple(s0)], inside[tuple(s1)]
        for flip, hit in ((False, p & ~q), (True, q & ~p)):
            c = np.argwhere(hit) + 1
            c[:, axis] -= 1
            quad = []
            for du, dw in ((0, 0), (-1, 0), (-1, -1), (0, -1)):
                k = c.copy()
                k[:, u] += du
                k[:, w] += dw
                quad.append(number[k[:, 0], k[:, 1], k[:, 2]])
            a, b, g, h = quad
            f += [np.stack([a, b, g], -1), np.stack([a, g, h], -1)] if not flip else [np.stack([a, g, b], -1), np.stack([a, h, g], -1)]
    f = np.concatenate(f)
    return v, f[(f >= 0).all(1)]
