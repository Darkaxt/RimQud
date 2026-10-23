"""Correct only the far fore-pair's north stance; retain accepted front/profile art."""
from pathlib import Path
import json, hashlib, sys
import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import build_pilot_human_tunics as mat
OUT = ROOT / 'local/limbless-pilot-v1/equipment/current-boot-fits-v1'


def ref(p):
    return dict(path=p.relative_to(ROOT).as_posix(), sha256=hashlib.sha256(p.read_bytes()).hexdigest())


def main():
    for key in ('sheeptaur-female-standard', 'sheeptaur-female-fat'):
        dest = OUT / key
        source = json.loads((dest / 'receipt.json').read_text())
        bpy.ops.wm.open_mainfile(filepath=str(ROOT / source['blend']['path']))
        bpy.context.preferences.filepaths.save_version = 0
        scene = bpy.context.scene
        scene.render.threads_mode = 'FIXED'
        scene.render.threads = 4
        scene.cycles.use_denoising = False
        items = [o for o in scene.objects if o.type in ('MESH', 'CURVE') and not o.hide_render]
        originals = {o.name: o.data.materials[0] for o in items}
        white = mat.emission('North fitted boot coverage', 1)
        black = mat.emission('Other north material role', 0)
        anchors = [[-.15, .10, 30/330], [.15, .10, 30/330]]
        for i, xyz in enumerate(anchors):
            bpy.data.objects['Fore boot root ' + str(i)].location = xyz
        scene.camera = bpy.data.objects['CAMERA_north']
        north = dict(facing='north', anchors=anchors)
        for role in ('image', 'primary', 'detail'):
            semantic = role != 'image'
            scene.render.use_freestyle = not semantic
            scene.view_settings.view_transform = 'Raw' if semantic else 'Standard'
            scene.cycles.samples = 1 if semantic else 12
            scene.render.dither_intensity = 0 if semantic else 1
            for obj in items:
                obj.data.materials[0] = ((white if obj.get('role') == role else black)
                                         if semantic else originals[obj.name])
            p = dest / (role + '-north-fit.png')
            scene.render.filepath = str(p)
            bpy.ops.render.render(write_still=True)
            north[role] = ref(p)
        for obj in items:
            obj.data.materials[0] = originals[obj.name]
        scene.render.use_freestyle = True
        scene.view_settings.view_transform = 'Standard'
        scene.cycles.samples = 12
        p = dest / 'leather-boots-north-fit.blend'
        bpy.ops.wm.save_as_mainfile(filepath=str(p))
        bpy.ops.wm.open_mainfile(filepath=str(p))
        assert all(abs(bpy.data.objects['Fore boot root '+str(i)].location.x - a[0]) < 1e-6
                   for i, a in enumerate(anchors))
        c = json.loads((ROOT / source['controls']['path']).read_text())
        c['anchors']['north'] = anchors
        c['north_fit_correction'] = 'Far fore roots lie inside the original hind-knee occlusion. Do not treat front-view spacing as a complete north-view fit.'
        cp = dest / 'controls-north-fit.json'
        cp.write_text(json.dumps(c, indent=2)+'\n')
        source.update(blend=ref(p), controls=ref(cp), resumed_from=ref(dest/'receipt.json'),
                      north_fit_script=ref(Path(__file__)),
                      renders=[north if x['facing']=='north' else x for x in source['renders']],
                      status='North placement corrected; new source-body review pending')
        (dest/'receipt-north-fit.json').write_text(json.dumps(source, indent=2)+'\n')
        print('NORTH_FORE_BOOT_FIT_CORRECTED', key, flush=True)


if __name__ == '__main__':
    main()
