"""Render form and gear separately on a drawing's own canvas. Gear is never cut by the form here.

  blender --background --factory-startup --python tools/canvas_passes.py -- --job job.json
job: {"out": DIR, "canvas": [w, h], "pixels_per_unit": k, "over": 2,
      "views": {"south": {"scene": "x.npz", "origin": [cx, cy]}, ...}}
origin is where the form's zero point lies on the canvas. Output: VIEW.npz with depth, part and camera-space normal for each.
"""
import json, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector

job = json.load(open(sys.argv[sys.argv.index('--job') + 1]))
W, H = job['canvas']
over, k = job.get('over', 2), job['pixels_per_unit']
os.makedirs(job['out'], exist_ok=True)
S = bpy.context.scene
S.render.engine = 'CYCLES'
S.cycles.device, S.cycles.samples, S.cycles.use_denoising = 'CPU', 1, False
S.cycles.pixel_filter_type, S.cycles.filter_width = 'BOX', .01
S.render.threads_mode, S.render.threads = 'FIXED', 8
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = W * over, H * over, 100
S.render.film_transparent = True
S.view_settings.view_transform = 'Raw'
S.render.image_settings.file_format = 'OPEN_EXR'
S.render.image_settings.color_mode, S.render.image_settings.color_depth = 'RGBA', '32'
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
S.collection.objects.link(cam)
S.camera = cam
cam.data.type, cam.data.ortho_scale = 'ORTHO', max(W, H) / k
# Screen right for each facing; the actor's front is -Y.
RIGHT = {'south': Vector((1, 0, 0)), 'east': Vector((0, -1, 0)), 'north': Vector((-1, 0, 0)), 'west': Vector((0, 1, 0))}

def shader(kind):
    m = bpy.data.materials.new(kind)
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    out, em = t.nodes.new('ShaderNodeOutputMaterial'), t.nodes.new('ShaderNodeEmission')
    t.links.new(em.outputs[0], out.inputs[0])
    if kind == 'normal':
        geo, mad = t.nodes.new('ShaderNodeNewGeometry'), t.nodes.new('ShaderNodeVectorMath')
        mad.operation = 'MULTIPLY_ADD'
        mad.inputs[1].default_value = mad.inputs[2].default_value = (.5, .5, .5)
        t.links.new(geo.outputs['Normal'], mad.inputs[0])
        t.links.new(mad.outputs[0], em.inputs[0])
    elif kind == 'depth':
        t.links.new(t.nodes.new('ShaderNodeCameraData').outputs['View Z Depth'], em.inputs[0])
    else:
        at = t.nodes.new('ShaderNodeAttribute')
        at.attribute_name = kind
        t.links.new(at.outputs['Fac'], em.inputs[0])
    return m

shaders = {q: shader(q) for q in ('normal', 'depth', 'part', 'line')}

def load(z, name):
    d = bpy.data.meshes.new(name)
    d.from_pydata(z[name + '_v'].tolist(), [], z[name + '_f'].tolist())
    d.attributes.new('part', 'FLOAT', 'POINT').data.foreach_set('value', z[name + '_part'].astype(np.float32))
    if name + '_line' in z.files:
        d.attributes.new('line', 'FLOAT', 'POINT').data.foreach_set('value', z[name + '_line'])
    d.shade_smooth()
    o = bpy.data.objects.new(name, d)
    S.collection.objects.link(o)
    return o

for o in list(S.objects):
    if o.type == 'MESH':
        bpy.data.objects.remove(o)
for view, spec in job['views'].items():
    z = np.load(spec['scene'])
    things = {q: load(z, q) for q in ('form', 'gear')}
    right, up = RIGHT[view], Vector((0, 0, 1))
    back = right.cross(up)
    cx, cy = spec['origin']
    at = back * 8 + right * ((W / 2 - cx) / k) + up * ((cy - H / 2) / k)
    cam.matrix_world = Matrix.Translation(at) @ Matrix((right, up, back)).transposed().to_4x4()
    bpy.context.view_layer.update()
    axes = np.array((right, up, back), np.float32).T
    result = {}
    for name, thing in things.items():
        for q in things.values():
            q.hide_render = q is not thing
        for kind, mat in shaders.items():
            if kind == 'line' and 'line' not in thing.data.attributes:
                continue
            thing.data.materials.clear()
            thing.data.materials.append(mat)
            path = os.path.join(job['out'], 'tmp.exr')
            S.render.filepath = path
            bpy.ops.render.render(write_still=True)
            i = bpy.data.images.load(path)
            px = np.empty(W * H * over * over * 4, np.float32)
            i.pixels.foreach_get(px)
            px = px.reshape(H * over, W * over, 4)[::-1]
            bpy.data.images.remove(i)
            os.remove(path)
            seen = px[..., 3] > .5
            if kind == 'depth':
                result[name + '_depth'] = np.where(seen, px[..., 0], np.inf)
            elif kind == 'line':
                result[name + '_line'] = np.where(seen, px[..., 0], -1).astype(np.float32)
            elif kind == 'part':
                result[name + '_part'] = np.where(seen, px[..., 0].round(), -1).astype(np.int8)
            else:
                result[name + '_normal'] = ((px[..., :3] * 2 - 1) @ axes).astype(np.float16)
    np.savez_compressed(os.path.join(job['out'], view + '.npz'), **result)
    for q in things.values():
        bpy.data.objects.remove(q)
