"""Clean a generated body mesh: drop loose pieces, close holes, even out the triangles. Blender gate only.

  blender --background --factory-startup --python tools/clean_body_mesh.py -- --mesh M.glb --out clean.npz [--voxel 0.007]
"""
import argparse, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector

p = argparse.ArgumentParser()
p.add_argument('--mesh', required=True)
p.add_argument('--out', required=True)
p.add_argument('--voxel', type=float, default=.007)
a = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=a.mesh)
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
bpy.ops.object.select_all(action='DESELECT')
for o in meshes:
    o.select_set(True)
bpy.context.view_layer.objects.active = o = meshes[0]
if len(meshes) > 1:
    bpy.ops.object.join()
o.data.transform(o.matrix_world)
o.matrix_world = Matrix()

def largest_piece():
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bm.verts.ensure_lookup_table()
    seen, pieces = np.zeros(len(bm.verts), bool), []
    for v in bm.verts:
        if seen[v.index]: continue
        seen[v.index] = True
        stack, piece = [v], []
        while stack:
            q = stack.pop(); piece.append(q)
            for e in q.link_edges:
                w = e.other_vert(q)
                if not seen[w.index]:
                    seen[w.index] = True; stack.append(w)
        pieces.append(piece)
    pieces.sort(key=len, reverse=True)
    dropped = [v for q in pieces[1:] for v in q]
    bmesh.ops.delete(bm, geom=dropped, context='VERTS')
    bm.to_mesh(o.data)
    bm.free()
    return len(pieces) - 1, len(dropped)

first = largest_piece()
c = np.array([v.co for v in o.data.vertices])
lo, hi = c.min(0), c.max(0)
o.data.transform(Matrix.Scale(2 / (hi - lo).max(), 4) @ Matrix.Translation(-Vector((lo + hi) / 2)))
m = o.modifiers.new('even', 'REMESH')
m.mode, m.voxel_size = 'VOXEL', a.voxel
bpy.ops.object.modifier_apply(modifier='even')
second = largest_piece()  # voxel remeshing can leave the inner wall of a hollow shell behind
o.data.calc_loop_triangles()
v = np.array([q.co for q in o.data.vertices], np.float32)
f = np.array([t.vertices for t in o.data.loop_triangles], np.int32)
np.savez_compressed(a.out, v=v, f=f)
print('CLEAN', {'loose_pieces': first, 'inner_pieces': second, 'verts': len(v), 'tris': len(f)})
