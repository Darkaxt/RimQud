"""Blender background proof renders; run only through installed blender-gate."""
from pathlib import Path
import argparse
import hashlib
import json
import math
import sys
import bpy
from mathutils import Vector, Matrix


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--artifact',type=Path,required=True)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    artifact = args.artifact
    record = json.loads((artifact/'worker.json').read_text())
    mesh_path = artifact/'mesh.glb'
    out = artifact/'proof'
    out.mkdir(exist_ok=True)
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    bpy.ops.import_scene.gltf(filepath=str(mesh_path))
    meshes = [o for o in bpy.context.scene.objects if o.type=='MESH']
    if not meshes: raise RuntimeError('No mesh imported')
    # glTF importer maps Y-up to Blender Z-up. TripoSR emits raw Z-up data.
    if record['candidate']=='triposr':
        rotation = Matrix.Rotation(-math.pi/2,4,'X')
        for ob in meshes:
            ob.matrix_world = rotation@ob.matrix_world
    bpy.context.view_layer.update()
    bounds = [o.matrix_world@Vector(c) for o in meshes for c in o.bound_box]
    lo = Vector(tuple(min(p[i] for p in bounds) for i in range(3)))
    hi = Vector(tuple(max(p[i] for p in bounds) for i in range(3)))
    center = (lo+hi)/2
    scale = 2/max(hi-lo)
    for ob in meshes:
        ob.matrix_world.translation -= center
        ob.matrix_world = Matrix.Scale(scale,4)@ob.matrix_world
        ob.data.materials.clear()
    mat = bpy.data.materials.new('Neutral untextured geometry')
    mat.diffuse_color=(.63,.66,.69,1)
    for ob in meshes: ob.data.materials.append(mat)
    scene = bpy.context.scene
    # Workbench is CPU presentation with studio illumination and cavity geometry;
    # it does not consume another model workload or borrow learned texture detail.
    scene.render.engine='BLENDER_WORKBENCH'
    scene.render.threads_mode='FIXED'
    scene.render.threads=2
    scene.display.shading.light='STUDIO'
    scene.display.shading.studiolight_rotate_z=.3
    scene.display.shading.color_type='MATERIAL'
    scene.display.shading.show_shadows=True
    scene.display.shading.show_cavity=True
    scene.display.shading.cavity_type='BOTH'
    scene.display.shading.show_specular_highlight=True
    scene.display.shading.background_type='WORLD'
    scene.world.color=(.055,.065,.075)
    scene.render.resolution_x=512
    scene.render.resolution_y=512
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.film_transparent=False
    camera_data = bpy.data.cameras.new('Orthographic proof')
    camera = bpy.data.objects.new('Orthographic proof',camera_data)
    scene.collection.objects.link(camera)
    scene.camera=camera
    camera_data.type='ORTHO'; camera_data.ortho_scale=2.55
    paths=[]
    for angle in range(0,360,45):
        rad=math.radians(angle)
        camera.location=(4*math.cos(rad),4*math.sin(rad),0)
        camera.rotation_euler=(-camera.location).to_track_quat('-Z','Y').to_euler()
        path=out/f'azimuth-{angle:03d}.png'
        scene.render.filepath=str(path)
        bpy.ops.render.render(write_still=True)
        paths.append(str(path))
    bpy.ops.wm.save_as_mainfile(filepath=str(artifact/'inspection.blend'))
    proof={'mesh_sha256':hashlib.file_digest(mesh_path.open('rb'),'sha256').hexdigest(),
           'geometry_only':True,'uniform_scale':scale,'original_bounds':[list(lo),list(hi)],
           'renders':paths,'meshes':len(meshes),
           'vertices':sum(len(o.data.vertices) for o in meshes),
           'faces':sum(len(o.data.polygons) for o in meshes),
           'note':'Eight level orthographic azimuths; no anatomy or silhouette edits'}
    (out/'proof.json').write_text(json.dumps(proof,indent=2))
    print(json.dumps(proof))


main()
