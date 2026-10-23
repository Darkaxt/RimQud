"""Inspect saved recipient/hat surfaces without changing scene or source art."""
from pathlib import Path
import json, math, hashlib,sys
import bpy

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT/'local/limbless-pilot-v1/equipment/current-fits-v1'
OUT = ROOT/'evidence/limbless-pilot-v1/hat-proxy-geometry-diagnostic.json'

def ref(p):
    return dict(path=p.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest())

def section(rows,z):
    rows=sorted(rows,key=lambda r:r['z'])
    if not rows[0]['z']<=z<=rows[-1]['z']: return None
    for a,b in zip(rows,rows[1:]):
        if a['z']<=z<=b['z']:
            t=(z-a['z'])/(b['z']-a['z'])
            return {k:a[k]*(1-t)+b[k]*t for k in ['center_x','center_y','radius_x','radius_y']}

records=[]
corrected='--corrected' in sys.argv
if corrected:
    BASE=ROOT/'local/limbless-pilot-v1/equipment/current-head-fits-v5'
    OUT=ROOT/'evidence/limbless-pilot-v1/hat-corrected-native-reopen.json'
    configurations=[json.loads((ROOT/r['controls']['path']).read_text()) for r in json.loads((BASE/'receipt.json').read_text())]
else:configurations=json.loads((BASE/'headgear-controls.json').read_text())
for c in configurations:
    if c['item']!='wide-brimmed-hat': continue
    folder=BASE/c['item']/c['head']['key']; p=folder/(c['item']+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(p))
    objects=[]; crossings=[]
    for o in bpy.context.scene.objects:
        if o.type not in ['MESH','CURVE'] or o.hide_render: continue
        evaluated=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh=evaluated.to_mesh()
        verts=[o.matrix_world@v.co for v in mesh.vertices]
        objects.append(dict(name=o.name,type=o.type,vertices=len(verts),bounds=[[min(v[k] for v in verts),max(v[k] for v in verts)] for k in range(3)]))
        if 'crown' in o.name.lower() and o.type=='MESH':
            for v in verts:
                s=section(c['head_rings'],v.z)
                if s:
                    rho=((v.x-s['center_x'])/s['radius_x'])**2+((v.y-s['center_y'])/s['radius_y'])**2
                    if rho<.99:crossings.append(dict(vertex=list(v),normalized_head_radius_squared=rho))
        evaluated.to_mesh_clear()
    records.append(dict(head=c['head'],blend=ref(p),controls=ref(folder/'controls.json'),visible_objects=objects,crown_vertices_inside_head_proxy=len(crossings),examples=crossings[:8]))
if corrected:assert all(r['crown_vertices_inside_head_proxy']==0 for r in records)
OUT.write_text(json.dumps(dict(scope='Native saved-scene diagnostic; no scene or source changes',blender=bpy.app.version_string,records=records),indent=2)+'\n')
print('HEADGEAR_GEOMETRY_DIAGNOSTIC',[(r['head']['key'],r['crown_vertices_inside_head_proxy']) for r in records],flush=True)
