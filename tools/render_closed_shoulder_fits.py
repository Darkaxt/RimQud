"""Resume source garments, replace hollow sleeve construction with closed torsos."""
from pathlib import Path
import json, hashlib, math, sys
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
import build_pilot_human_tunics as shape
OUT = ROOT/'local/limbless-pilot-v1/equipment/closed-shoulder-fits-v1'


def ref(p):
    return dict(path=p.relative_to(ROOT).as_posix(), sha256=hashlib.sha256(p.read_bytes()).hexdigest())


def interp(rows, y, key):
    if y <= rows[0]['row']:
        return rows[0][key]
    if y >= rows[-1]['row']:
        return rows[-1][key]
    for a, b in zip(rows, rows[1:]):
        if a['row'] <= y <= b['row']:
            t = (y-a['row'])/(b['row']-a['row'])
            return a[key]*(1-t)+b[key]*t


def main():
    selected = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    index = []
    for job in json.loads((OUT/'controls.json').read_text()):
        if selected and job['item'] not in selected:
            continue
        source = ROOT/job['resumed_from']['path']
        assert ref(source) == job['resumed_from']
        bpy.ops.wm.open_mainfile(filepath=str(source))
        bpy.context.preferences.filepaths.save_version = 0
        scene = bpy.context.scene
        scene.render.threads_mode = 'FIXED'
        scene.render.threads = 4
        scene.cycles.samples = 12
        scene.cycles.use_denoising = False
        visible = [o for o in scene.objects if o.type in ('MESH', 'CURVE') and not o.hide_render]
        prefix = 'Complete source-bound woven tunic' if job['item']=='woven-tunic' else 'Complete source-bound wool robe'
        old = next(o for o in visible if o.type=='MESH' and o.name.startswith(prefix))
        mat = old.data.materials[0]
        items = [o for o in visible if o != old and 'cuff' not in o.name.lower() and 'shoulder cap' not in o.name.lower()]
        for obj in scene.objects:
            if obj.type in ('MESH', 'CURVE'):
                obj.hide_render = obj not in items
        c = job['source_controls']
        clear = c.get('cloth_clearance', c.get('garment_clearance_pixels', 6)/330)*330
        cloth = shape.loft('Closed armless '+job['item'], job['rings'], mat, True, clear)
        for col in old.users_collection:
            if cloth.name not in col.objects:
                col.objects.link(cloth)
        if job['item']=='woven-tunic':
            for k, row in enumerate(job['rings']):
                fade = max(0, 1-(row['row']-330)/60)
                for j in range(64):
                    cloth.data.vertices[k*64+j].co.z -= c['collar_front_drop_pixels']/330*fade*max(0, -math.sin(2*math.pi*j/64))
            row = job['rings'][0]
            for j in range(64):
                v = cloth.data.vertices[j].co
                for axis, center, radius in [('x', 'center_x', 'radius_x'), ('y', 'center_y', 'radius_y')]:
                    value = getattr(v, axis)
                    setattr(v, axis, row[center]+(value-row[center])*min(1, c['collar_radius_cap_world']/(row[radius]+clear/330)))
            cloth.data.update()
        else:
            fc = job['fit_controls']
            for k, row in enumerate(job['rings']):
                t = min(1, max(.006, (row['row']-fc['hump_first_row'])/fc['rounded_hump_cap_pixels']))
                factor = math.sqrt(1-(1-t)**2)
                guard = fc['hump_silhouette_guards'][k]
                lower = [r for r in job['rings'] if 515<=r['row']<=640]
                rx = max((row['radius_x']+clear/330)*factor, guard['rx']) if row['row']<=425 else row['radius_x']+clear/330
                if row['row']>=515:
                    rx = max(row['radius_x'],max(r['radius_x'] for r in lower)*.94)+clear/330
                for j in range(64):
                    v = cloth.data.vertices[k*64+j].co
                    v.x = row['center_x']+rx*math.cos(2*math.pi*j/64)
                    if factor < 1:
                        v.y = row['center_y']+(v.y-row['center_y'])*factor
            vertices = [tuple(v.co) for v in cloth.data.vertices]
            faces = [tuple(p.vertices) for p in cloth.data.polygons]+[tuple(range(64))]
            cloth.data.clear_geometry()
            cloth.data.from_pydata(vertices, [], faces)
            cloth.data.update()
            for p in cloth.data.polygons:
                p.use_smooth = True
            bpy.context.view_layer.objects.active = cloth
            for modifier in list(cloth.modifiers):
                bpy.ops.object.modifier_apply(modifier=modifier.name)
            cutter = shape.loft('Separate actual long-neck opening', job['neck_rings'], mat)
            modifier = cloth.modifiers.new('Actual neck clearance only', 'BOOLEAN')
            modifier.operation = 'DIFFERENCE'
            modifier.solver = 'EXACT'
            modifier.object = cutter
            bpy.context.view_layer.objects.active = cloth
            bpy.ops.object.modifier_apply(modifier=modifier.name)
            cutter.hide_render = True
            # Carry source seam/hem/particulate objects with the corrected depth.
            def mapped(v):
                y = 660-v.z*330
                oc = interp(job['old_rings'], y, 'center_y')
                nc = interp(job['rings'], y, 'center_y')
                old_r = interp(job['old_rings'], y, 'radius_y')
                new_r = interp(job['rings'], y, 'radius_y')
                if y >= 515:
                    old_r = max(old_r, .94*max(r['radius_y'] for r in job['old_rings'] if 515<=r['row']<=640))
                    new_r = max(new_r, .94*max(r['radius_y'] for r in job['rings'] if 515<=r['row']<=640))
                return Vector((v.x, nc+(v.y-oc)*(new_r+clear/330)/(old_r+clear/330), v.z))
            for obj in items:
                if obj.type=='MESH':
                    for v in obj.data.vertices:
                        v.co = mapped(v.co)
                    obj.data.update()
                else:
                    for spline in obj.data.splines:
                        for p in spline.bezier_points:
                            p.co = mapped(p.co)
                            p.handle_left = mapped(p.handle_left)
                            p.handle_right = mapped(p.handle_right)
        items.append(cloth)
        originals = {o.name: o.data.materials[0] for o in items}
        white = shape.emission('Closed garment role coverage', 1)
        black = shape.emission('Other garment role zero', 0)
        dest = OUT/job['item']/job['variant']
        dest.mkdir(parents=True, exist_ok=True)
        views = []
        for face in ('south', 'east', 'north'):
            scene.camera = bpy.data.objects['CAMERA_'+face]
            view = dict(facing=face)
            for role in ('image', 'primary', 'detail'):
                semantic = role!='image'
                scene.render.use_freestyle = not semantic
                scene.view_settings.view_transform = 'Raw' if semantic else 'Standard'
                scene.render.dither_intensity = 0 if semantic else 1
                scene.cycles.samples = 1 if semantic else 12
                for obj in items:
                    obj.data.materials[0] = ((white if obj.get('role')==role else black) if semantic else originals[obj.name])
                p = dest/(face+'.png' if role=='image' else role+'-'+face+'.png')
                scene.render.filepath = str(p)
                bpy.ops.render.render(write_still=True)
                view[role] = ref(p)
            views.append(view)
        for obj in items:
            obj.data.materials[0] = originals[obj.name]
        scene.view_settings.view_transform = 'Standard'
        scene.render.use_freestyle = True
        scene.cycles.samples = 12
        p = dest/(job['item']+'.blend')
        bpy.ops.wm.save_as_mainfile(filepath=str(p))
        bpy.ops.wm.open_mainfile(filepath=str(p))
        assert not any(o for o in bpy.context.scene.objects if not o.hide_render and ('cuff' in o.name.lower() or 'shoulder cap' in o.name.lower()))
        cp = dest/'controls.json'
        cp.write_text(json.dumps(job, indent=2)+'\n')
        rp = dest/'receipt.json'
        rp.write_text(json.dumps(dict(item=job['item'], variant=job['variant'], blend=ref(p),
                                     controls=ref(cp), script=ref(Path(__file__)), resumed_from=job['resumed_from'],
                                     renders=views, body_unchanged=True, world_pixels=330,
                                     mask_contract='Role coverage is red multiplied by alpha.',
                                     native_acceptance=False, status='Closed-shoulder source-body review pending'), indent=2)+'\n')
        index.append(ref(rp))
        print('CLOSED_SHOULDER_GARMENT', job['item'], job['variant'], flush=True)
    (OUT/('model-index-'+selected[0]+'.json' if selected else 'model-index.json')).write_text(json.dumps(index, indent=2)+'\n')


if __name__ == '__main__':
    main()
