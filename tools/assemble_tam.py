"""First complete Tam: original body drawing, baked robe, camel head, hands and Shillelagh, in Qud's colours.

  python tools/assemble_tam.py --robe DIR --out DIR
DIR holds the white VIEW-gear.png and its VIEW-mask.png at twice the drawing size (projection_proof.py --detail 2). Offline preview: in the
game, head, hands and staff stay separate parts.
"""
import argparse, os
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd

ROOT = Path(__file__).resolve().parents[1]
K, PAD = 2, 260
SKIN, CLOTH = (152, 135, 95), (177, 201, 195)  # Qud colours w and y, from Tam and his Cloth Robe
TRIM = (118, 104, 80)  # placeholder: the robe has no detail colour of its own
FLIP = Image.Transpose.FLIP_LEFT_RIGHT
# Head art: (last row kept, point of the art that sits on the neck), then where that point goes on the body drawing.
HEAD = {'south': (262, (305, 250), (256, 260)), 'east': (250, (284, 240), (356, 272)), 'north': (268, (207, 262), (256, 262))}
HEAD_SCALE = .50
# Staff hand, free hand, staff mirrored, staff behind the body.
HANDS = {'south': ((136, 520), (376, 520), True, False), 'east': ((318, 512), None, False, False),
         'north': ((376, 520), (136, 520), False, True), 'west': ((178, 512), (232, 520), True, True)}
STAFF_SCALE = 1.25

def tint(im, colour, base=(255, 255, 255)):
    a = np.array(im.convert('RGBA')).astype(float)
    a[..., :3] = np.clip(a[..., :3] * np.array(colour) / np.array(base), 0, 255)
    return Image.fromarray(a.astype(np.uint8))

def put(canvas, im, at, pivot, scale):
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.Resampling.LANCZOS)
    canvas.alpha_composite(im, (PAD + round(at[0] * K - pivot[0] * scale), PAD + round(at[1] * K - pivot[1] * scale)))

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--robe', required=True)
    p.add_argument('--out', required=True)
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)
    def seat(head, last):
        # Round off the cut at the bottom of the head, smooth out its notches and close the outline over the neck.
        q = np.array(head.crop((0, 0, head.width, last)).convert('RGBA'))
        q = np.pad(q, ((0, 40), (0, 0), (0, 0)))
        cols = np.where(q[last - 1, :, 3] > 128)[0]
        for c, u in zip(cols, np.linspace(-1, 1, len(cols))):
            q[int(last - 22 * (1 - np.sqrt(max(0, 1 - u * u)))):, c, 3] = 0
        shape = q[..., 3] > 128
        disk = np.hypot(*np.mgrid[-13:14, -13:14]) <= 13
        low = np.arange(q.shape[0])[:, None] > last - 60
        shape = np.where(low, nd.binary_opening(nd.binary_closing(shape, disk), disk[4:-4, 4:-4]), shape)
        new = shape & (q[..., 3] <= 128)
        q[new, :3] = np.median(q[(q[..., 3] > 128) & (q[..., :3].min(-1) > 150), :3], 0)
        rim = shape & ~nd.binary_erosion(shape, iterations=11) & low
        q[rim, :3] = 12
        q[..., 3] = np.where(low, 255 * shape, q[..., 3])
        return Image.fromarray(q)
    art = ROOT / 'art/pilot/limbless-v1'
    staff = tint(Image.open(art / 'weapons/shillelagh/blender-v4/source-south.png'), SKIN)
    for view in ('south', 'east', 'north', 'west'):
        source = 'east' if view == 'west' else view
        body = Image.open(ROOT / f'local/limbless-pilot-v1/bodies/dromad/male/standard/body-{source}.png').convert('RGBA')
        if view == 'west':
            body = body.transpose(FLIP)
        body = body.resize((body.width * K, body.height * K), Image.Resampling.LANCZOS)
        gear = np.array(Image.open(f'{a.robe}/{view}-gear.png').convert('RGBA')).astype(float)
        mask = np.array(Image.open(f'{a.robe}/{view}-mask.png').convert('RGBA')).astype(float)[..., :2] / 255
        colour = mask[..., :1] * np.array(CLOTH) + mask[..., 1:] * np.array(TRIM) + (1 - mask.sum(-1, keepdims=True)) * 255
        gear[..., :3] *= colour / 255
        robe = Image.fromarray(gear.clip(0, 255).astype(np.uint8))
        hold, free, mirrored, behind = HANDS[view]
        hand = tint(Image.open(art / f'hands/floating-palm-v1/{source}.png'), SKIN)
        club = staff.transpose(FLIP) if mirrored else staff
        pivot = (staff.width - 192 if mirrored else 192, 192)
        out = Image.new('RGBA', (body.width + 2 * PAD, body.height + 2 * PAD))
        def weapon():
            put(out, club, hold, pivot, STAFF_SCALE * K)
            put(out, hand, hold, (192, 192), 1.5 * K)
        if behind:
            weapon()
        out.alpha_composite(tint(body, SKIN), (PAD, PAD))
        out.alpha_composite(robe, (PAD, PAD))
        last, on, at = HEAD[source]
        head = Image.open(ROOT / f'art/dromad/layered/head-{source}.png').convert('RGBA')
        head = seat(head, last)
        # The head art has heavier ink than the bodies: thin it from both sides.
        q = np.array(head)
        solid = q[..., 3] > 128
        q[..., :3] = np.where(solid[..., None], nd.grey_dilation(np.where(solid[..., None], q[..., :3], 0), size=(5, 5, 1)), q[..., :3])
        q[..., 3] = np.minimum(q[..., 3], 255 * nd.binary_erosion(solid, iterations=3))
        head = Image.fromarray(q)
        if view == 'west':
            head, on, at = head.transpose(FLIP), (head.width - 1 - on[0], on[1]), (511 - at[0], at[1])
        put(out, tint(head, SKIN), at, on, HEAD_SCALE * K)
        if not behind:
            weapon()
        if free:
            put(out, hand, free, (192, 192), 1.5 * K)
        out.save(f'{a.out}/{view}.png')
