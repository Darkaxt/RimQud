"""Render raw geometry passes (normal, depth, occlusion) of a body mesh in four cardinal views.

Run through the Coordinator Blender gate. The drawing itself is made by compose_toon.py, so line
weight and shading can be tuned without rendering again. The mesh is never edited.
  blender --background --factory-startup --python tools/toon_passes.py -- --mesh M.glb|M.npz --out DIR [--front-azimuth 270]
"""
import argparse, json, math, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector

p = argparse.ArgumentParser()
p.add_argument('--mesh', required=True)
p.add_argument('--out', required=True)
p.add_argument('--front-azimuth', type=float, default=270)
p.add_argument('--size', type=int, default=1536)
a = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
os.makedirs(a.out, exist_ok=True)

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
if a.mesh.endswith('.npz'):
    z = np.load(a.mesh)
    data = bpy.data.meshes.new('body')
    data.from_pydata(z['v'].tolist(), [], z['f'].tolist())
    bpy.context.scene.collection.objects.link(bpy.data.objects.new('body', data))
else:
    bpy.ops.import_scene.gltf(filepath=a.mesh)
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
bpy.context.view_layer.update()
pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
lo = Vector([min(q[i] for q in pts) for i in range(3)])
hi = Vector([max(q[i] for q in pts) for i in range(3)])
fit = Matrix.Scale(2 / max(hi - lo), 4) @ Matrix.Translation(-(lo + hi) / 2)
for o in meshes:
    o.matrix_world = fit @ o.matrix_world
    o.data.shade_smooth()

scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.use_denoising = False
scene.cycles.pixel_filter_type = 'BOX'
scene.cycles.filter_width = 0.01
scene.render.threads_mode = 'FIXED'
scene.render.threads = 8
scene.render.resolution_x = scene.render.resolution_y = a.size
scene.render.resolution_percentage = 100
scene.render.film_transparent = True
scene.view_settings.view_transform = 'Raw'
scene.render.image_settings.file_format = 'OPEN_EXR'
scene.render.image_settings.color_mode = 'RGBA'
scene.render.image_settings.color_depth = '32'

def material(kind):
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
        ao = t.nodes.new('ShaderNodeAmbientOcclusion')
        ao.samples = 16
        ao.inputs['Distance'].default_value = .25
        t.links.new(ao.outputs['AO'], em.inputs[0])
    return m

mats = {k: material(k) for k in ('normal', 'depth', 'ao')}
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.type = 'ORTHO'
cam.data.ortho_scale = 2.4
# The camera walks round the body: seeing its right-hand profile means the actor faces east on screen.
views = {'south': 0, 'west': 90, 'north': 180, 'east': 270}
for view, turn in views.items():
    r = math.radians(a.front_azimuth + turn)
    cam.location = Vector((5 * math.cos(r), 5 * math.sin(r), 0))
    cam.rotation_euler = (-cam.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.view_layer.update()
    to_camera = np.array(cam.matrix_world.to_3x3(), np.float32)  # columns: right, up, towards the viewer
    data = {}
    for kind, mat in mats.items():
        for o in meshes:
            o.data.materials.clear()
            o.data.materials.append(mat)
        scene.cycles.samples = 4 if kind == 'ao' else 1
        path = os.path.join(a.out, f'{view}-{kind}.exr')
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(path)
        px = np.empty(a.size * a.size * 4, np.float32)
        img.pixels.foreach_get(px)
        data[kind] = px.reshape(a.size, a.size, 4)[::-1]
        bpy.data.images.remove(img)
        os.remove(path)
    np.savez_compressed(os.path.join(a.out, f'{view}.npz'), normal=((data['normal'][..., :3] * 2 - 1) @ to_camera).astype(np.float16),
                        depth=data['depth'][..., 0], ao=data['ao'][..., 0].astype(np.float16), mask=data['normal'][..., 3] > .5)
json.dump({'mesh': a.mesh, 'views': views, 'front_azimuth': a.front_azimuth, 'ortho_scale': 2.4, 'size': a.size},
          open(os.path.join(a.out, 'passes.json'), 'w'), indent=1)
