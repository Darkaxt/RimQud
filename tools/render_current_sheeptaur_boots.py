"""Fit the existing editable fore-boot pair to the current female sources."""
from pathlib import Path
import hashlib, json, sys
import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import build_pilot_human_tunics as material

BASE = ROOT / 'art/pilot/limbless-v1/equipment/leather-boots'
OUT = ROOT / 'local/limbless-pilot-v1/equipment/current-boot-fits-v1'


def ref(p):
    return dict(path=p.relative_to(ROOT).as_posix(), sha256=hashlib.sha256(p.read_bytes()).hexdigest())


def geometry(obj):
    if obj.type == 'MESH':
        values = [tuple(v.co) for v in obj.data.vertices]
    else:
        values = [(tuple(v.co), tuple(v.handle_left), tuple(v.handle_right))
                  for s in obj.data.splines for v in s.bezier_points]
    return hashlib.sha256(repr(values).encode()).hexdigest()


def main():
    source = json.loads((BASE / 'sheeptaur-male-standard/blender-v3/receipt.json').read_text())
    source_controls = json.loads((ROOT / source['controls']['path']).read_text())
    source_scene = ROOT / source['blend']['path']
    assert ref(source_scene) == source['blend']
    configs = {
        'standard': dict(radius=[.115, .115], south=[335, 435], east=[353, 402],
                         east_bottom=[660, 654]),
        'fat': dict(radius=[.142, .140], south=[303, 465], east=[361, 416],
                    east_bottom=[660, 650]),
    }
    index = []
    for build, cfg in configs.items():
        bpy.ops.wm.open_mainfile(filepath=str(source_scene))
        bpy.context.preferences.filepaths.save_version = 0
        scene = bpy.context.scene
        scene.render.threads_mode = 'FIXED'
        scene.render.threads = 4
        scene.cycles.samples = 12
        scene.cycles.use_denoising = False
        roots = [bpy.data.objects['Fore boot root ' + str(i)] for i in range(2)]
        items = [o for o in scene.objects if o.parent in roots and o.type in ('MESH', 'CURVE')
                 and 'PROXY' not in o.name]
        assert len(items) == 12, [o.name for o in items]
        before = {o.name: geometry(o) for o in items}
        for obj in scene.objects:
            if obj.type in ('MESH', 'CURVE'):
                obj.hide_render = obj not in items
        for root in roots:
            root.scale = (cfg['radius'][0] / source_controls['boot_radius_x'],
                          cfg['radius'][1] / source_controls['boot_radius_y'], 1)
        anchors = {
            'south': [[(x - 384) / 330, .10, 0] for x in cfg['south']],
            'east': [[(cfg['south'][i] - 384) / 330, (384 - x) / 330,
                      (660 - cfg['east_bottom'][i]) / 330]
                     for i, x in enumerate(cfg['east'])],
            'north': [[(x - 384) / 330, .10, 30 / 330] for x in cfg['south']],
        }
        originals = {o.name: o.data.materials[0] for o in items}
        white = material.emission('Current boot role coverage', 1)
        black = material.emission('Other boot role zero', 0)
        key = 'sheeptaur-female-' + build
        dest = OUT / key
        dest.mkdir(parents=True, exist_ok=True)
        views = []
        for face in ('south', 'east', 'north'):
            scene.camera = bpy.data.objects['CAMERA_' + face]
            for root, xyz in zip(roots, anchors[face]):
                root.location = xyz
            record = dict(facing=face, anchors=anchors[face])
            for role in ('image', 'primary', 'detail'):
                semantic = role != 'image'
                scene.render.use_freestyle = not semantic
                scene.view_settings.view_transform = 'Raw' if semantic else 'Standard'
                scene.render.dither_intensity = 0 if semantic else 1
                scene.cycles.samples = 1 if semantic else 12
                for obj in items:
                    obj.data.materials[0] = ((white if obj.get('role') == role else black)
                                             if semantic else originals[obj.name])
                p = dest / (face + '.png' if role == 'image' else role + '-' + face + '.png')
                scene.render.filepath = str(p)
                bpy.ops.render.render(write_still=True)
                record[role] = ref(p)
            views.append(record)
        for obj in items:
            obj.data.materials[0] = originals[obj.name]
        assert before == {o.name: geometry(o) for o in items}
        for root, xyz in zip(roots, anchors['south']):
            root.location = xyz
        scene.camera = bpy.data.objects['CAMERA_south']
        scene.render.use_freestyle = True
        scene.view_settings.view_transform = 'Standard'
        blend = dest / 'leather-boots.blend'
        bpy.ops.wm.save_as_mainfile(filepath=str(blend))
        bpy.ops.wm.open_mainfile(filepath=str(blend))
        assert before == {name: geometry(bpy.data.objects[name]) for name in before}
        controls = dict(variant=key, source_scene=source['blend'], source_packet=source_controls['source_packet'],
                        source_views={f: ref(ROOT / f'local/limbless-pilot-v1/bodies/sheeptaur/female/{build}/body-{f}.png')
                                      for f in ('south', 'east', 'north')},
                        boot_radii=cfg['radius'], anchors=anchors, world_pixels=330, canvas=[768, 768],
                        fit_authority='Authored contacts on existing fore-knee ends. Root scale fixed per build; only stance translations vary across facings.',
                        abstraction='Same abbreviated closed leather pair, no added feet or lower legs; hind pair stays bare.',
                        ownership='South/east fore caps above source knee ends; north fore pair behind unchanged hind wool. Full pair retained separately.',
                        west='Mirror east for the symmetric fore pair; no additional equipped hind pair.')
        cp = dest / 'controls.json'
        cp.write_text(json.dumps(controls, indent=2) + '\n')
        receipt = dict(variant=key, blend=ref(blend), controls=ref(cp), script=ref(Path(__file__)),
                       resumed_from=source['blend'], source_geometry_unchanged=before,
                       renders=views, boot_count=2, body_unchanged=True,
                       material_mask_contract='Role coverage is red channel multiplied by alpha; primary/detail remain separate.',
                       native_acceptance=False, status='Actual source-body composition review pending')
        rp = dest / 'receipt.json'
        rp.write_text(json.dumps(receipt, indent=2) + '\n')
        index.append(ref(rp))
        print('CURRENT_FORE_BOOT_PAIR', key, flush=True)
    (OUT / 'model-index.json').write_text(json.dumps(index, indent=2) + '\n')


if __name__ == '__main__':
    main()
