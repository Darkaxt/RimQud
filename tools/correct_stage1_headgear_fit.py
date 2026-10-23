"""Resume the rejected hats; fit their cavities and cords to actual head envelopes."""
from pathlib import Path
import json,math,hashlib,sys
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
OLD=ROOT/'local/limbless-pilot-v1/equipment/current-fits-v1'
OUT=ROOT/'local/limbless-pilot-v1/equipment/current-head-fits-v5'
def ref(p):return dict(path=p.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def section(rows,z):
    if z>rows[0]['z'] or z<rows[-1]['z']:return None
    for a,b in zip(rows,rows[1:]):
        if b['z']<=z<=a['z']:
            t=(z-a['z'])/(b['z']-a['z'])
            return {k:a[k]*(1-t)+b[k]*t for k in ['center_x','center_y','radius_x','radius_y']}
    return dict(rows[-1])
def actual_rings(head):
    from PIL import Image
    views={}
    for f,v in head['views'].items():
        p=ROOT/v['source']['path'];assert ref(p)==v['source']
        alpha=np.array(Image.open(p).convert('RGBA'))[:,:,3];bounds={}
        for y in range(alpha.shape[0]):
            x=np.flatnonzero(alpha[y]>128)
            if len(x):bounds[y]=(x[0]*v['scale']+v['translation'][0],(x[-1]+1)*v['scale']+v['translation'][0])
        views[f]=(bounds,v)
    first=max(min(b)*v['scale']+v['translation'][1] for b,v in views.values())
    last=min((max(b)+1)*v['scale']+v['translation'][1] for b,v in views.values())
    rows=[]
    for row in np.arange(first+.2,last-.2,2):
        projected={}
        for f,(b,v) in views.items():
            y=int((row-v['translation'][1])/v['scale']); projected[f]=b[min(b,key=lambda yy:abs(yy-y))]
        s,e,n=projected['south'],projected['east'],projected['north']
        n=(512-n[1],512-n[0]);lo=min(s[0],n[0]);hi=max(s[1],n[1])
        rows.append(dict(row=float(row),z=(660-row)/330,center_x=((lo+hi)/2-256)/330,center_y=-((sum(e)/2-256)/330),radius_x=(hi-lo)/660,radius_y=(e[1]-e[0])/660,source_bounds={f:list(map(float,b)) for f,b in projected.items()}))
    return rows
if '--prepare' in sys.argv:
    prepared=[]
    for c in json.loads((OLD/'headgear-controls.json').read_text()):
        if c['item']=='wide-brimmed-hat':
            prepared.append(dict(c,head_rings=actual_rings(c['head'])))
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'prepared-controls.json').write_text(json.dumps(prepared,indent=2)+'\n')
    print('Destination-head pixel-edge controls prepared without changing images.')
    raise SystemExit(0)
import bpy,bmesh
from mathutils import Vector
import build_pilot_human_tunics as shape
def outside(v,rows,clearance=.021):
    s=section(rows,v.z)
    if not s:return v
    dx,dy=v.x-s['center_x'],v.y-s['center_y']
    rho=math.hypot(dx/(s['radius_x']+clearance),dy/(s['radius_y']+clearance))
    if rho<1 and rho>1e-9:return Vector((s['center_x']+dx/rho,s['center_y']+dy/rho,v.z))
    return v
results=[]
for c in json.loads((OUT/'prepared-controls.json').read_text()):
    if c['item']!='wide-brimmed-hat':continue
    key=c['head']['key'];dest=OUT/'wide-brimmed-hat'/key;dest.mkdir(parents=True,exist_ok=True)
    original=OLD/c['item']/key/(c['item']+'.blend');source=ref(original)
    bpy.ops.wm.open_mainfile(filepath=str(original));bpy.context.preferences.filepaths.save_version=0
    scene=bpy.context.scene;scene.render.threads_mode='FIXED';scene.render.threads=4;scene.cycles.samples=8;scene.cycles.use_denoising=False
    scene.render.resolution_x=scene.render.resolution_y=512;scene.render.resolution_percentage=100
    rows=c['head_rings'];items=[o for o in scene.objects if o.type in ['MESH','CURVE'] and not o.hide_render]
    crown=next(o for o in items if o.type=='MESH' and 'crown' in o.name.lower())
    points=[crown.matrix_world@v.co for v in crown.data.vertices]
    basez=min(v.z for v in points);near=[v for v in points if v.z<basez+.006]
    oldrx=max(abs(v.x) for v in near);oldry=max(abs(v.y) for v in near)
    upper=[r for r in rows if r['z']>=basez]
    rx=max(r['radius_x']+abs(r['center_x']) for r in upper)+.026
    ry=max(r['radius_y']+abs(r['center_y']) for r in upper)+.026
    upperbrim=next(o for o in items if o.name.startswith('Broad brim upper'))
    oldouter=[upperbrim.matrix_world@v.co for v in upperbrim.data.vertices[64:]]
    oldox=max(abs(v.x) for v in oldouter);oldoy=max(abs(v.y) for v in oldouter)
    ox,oy=rx*1.75,ry*1.65
    for o in items:
        matrix=o.matrix_world.copy()
        if o.type=='MESH':
            if 'crown' in o.name.lower():
                bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=3,use_grid_fill=True);bm.to_mesh(o.data);bm.free()
            for v in o.data.vertices:
                p=matrix@v.co
                if 'crown' in o.name.lower():p.x*=rx/oldrx;p.y*=ry/oldry
                elif o.name.startswith('Broad brim') or o.name.startswith('Brim dark'):
                    outer=(v.index>=64) if o.name.startswith('Broad brim upper') else (v.index<64) if o.name.startswith('Broad brim underside') else True
                    p.x*=ox/oldox if outer else rx/oldrx;p.y*=oy/oldoy if outer else ry/oldry
                    if outer:p.z+=.015*math.cos(2*math.atan2(p.y/oy,p.x/ox))
                v.co=outside(p,rows)
            o.matrix_world.identity();o.data.update()
        elif 'hanging chin cord' not in o.name.lower():
            for sp in o.data.splines:
                for p in sp.bezier_points:
                    values=[]
                    for raw in [p.co,p.handle_left,p.handle_right]:
                        v=matrix@raw
                        if 'Outer worn brim' in o.name:v.x*=ox/oldox;v.y*=oy/oldoy;v.z+=.015*math.cos(2*math.atan2(v.y/oy,v.x/ox))
                        else:v.x*=rx/oldrx;v.y*=ry/oldry
                        values.append(outside(v,rows,.026))
                    p.co,p.handle_left,p.handle_right=values
            o.matrix_world.identity()
    # Fit one uncut cord to the true lateral surfaces; poly samples cannot swing
    # through the face between sparse auto Bezier handles.
    cord=next(o for o in items if 'hanging chin cord' in o.name.lower());cord.matrix_world.identity()
    side=[]
    for row in np.linspace(205,325,49):
        z=(660-row)/330;s=section(rows,z)
        if not s:continue
        t=(row-205)/120;fraction=.55-.65*t
        x=(s['radius_x']+.018)*math.sqrt(1-fraction*fraction)
        y=s['center_y']+(s['radius_y']+.018)*fraction
        side.append((x,y,z))
    left=[(-x,y,z) for x,y,z in side]
    lx,ly,lz=side[-1]
    arc=[(-lx*math.cos(t),ly-.02*math.sin(t),lz-.055*math.sin(t)) for t in np.linspace(0,math.pi,41)[1:-1]]
    points=left+arc+list(reversed(side))
    cord.data.splines.clear();sp=cord.data.splines.new('POLY');sp.points.add(len(points)-1)
    for p,v in zip(sp.points,points):p.co=(*v,1)
    cord.data.bevel_depth=.007;cord['fit']='Continuous lateral surface wrap and under-chin loop; no facial penetration.'
    # Explicit source detail: a continuous dark band, not an invented thin fold.
    bandmat=shape.cel('Dark continuous source crown band',.10,.035)
    bandrows=[]
    for z in [basez+.013,basez+.020,basez+.066]:
        u=(z-basez)/.247;factor=1-.01*min(u/.30,1)
        bandrows.append(dict(row=(660-z*330),z=z,center_x=0,center_y=0,radius_x=rx*factor+.007,radius_y=ry*factor+.007))
    band=shape.loft('Continuous dark crown band from Qud detail',list(reversed(bandrows)),bandmat)
    band['role']='detail';items.append(band)
    for o in scene.objects:
        if o.type in ['MESH','CURVE'] and o not in items:o.hide_render=True
    proxy=shape.loft('DESTINATION_HEAD_PROXY_PIXEL_EDGES_V2',rows,shape.cel('Destination head fit aid',.8,.5));proxy.hide_render=True
    hold=bpy.data.materials.new('Actual head depth');hold.use_nodes=True;n=hold.node_tree.nodes;n.clear();h=n.new('ShaderNodeHoldout');out=n.new('ShaderNodeOutputMaterial');hold.node_tree.links.new(h.outputs[0],out.inputs['Surface'])
    white=shape.emission('Role white',1);originals={o.name:list(o.data.materials) for o in items};records=[]
    for f in ['south','east','north']:
        scene.camera=bpy.data.objects['ACTUAL_HEAD_CAMERA_'+f];record=dict(facing=f)
        for role in ['image','visible','primary','detail','proxy']:
            semantic=role in ['primary','detail'];scene.render.use_freestyle=role in ['image','visible'];scene.cycles.samples=1 if semantic else 8;scene.view_settings.view_transform='Raw' if semantic else 'Standard'
            proxy.hide_render=role not in ['visible','proxy'];proxy.data.materials[0]=hold if role=='visible' else bpy.data.materials['Destination head fit aid']
            for o in items:
                o.hide_render=role=='proxy'
                for j in range(len(o.data.materials)):o.data.materials[j]=(white if o.get('role','primary')==role else hold) if semantic else originals[o.name][j]
            p=dest/(f+'.png' if role=='image' else role+'-'+f+'.png');scene.render.filepath=str(p);bpy.ops.render.render(write_still=True);record[role]=ref(p)
        records.append(record)
    for o in items:
        o.hide_render=False
        for j,m in enumerate(originals[o.name]):o.data.materials[j]=m
    proxy.hide_render=True;scene.render.use_freestyle=True;scene.view_settings.view_transform='Standard'
    scene.camera=bpy.data.objects['ACTUAL_HEAD_CAMERA_south']
    p=dest/'wide-brimmed-hat.blend';bpy.ops.wm.save_as_mainfile(filepath=str(p))
    controls=dict(item='wide-brimmed-hat',head=c['head'],resumed_from=source,head_rings=rows,clearance_world=.021,head_proxy_update='Inclusive source pixel edges, front/rear union and exact profile in the existing common frame. No head/body raster changed.',correction='Source-shaped tapered crushed crown, gently curved broad brim and explicit continuous dark crown band; original source mesh resumed and fitted. Continuous rounded underchin cord.',source_shape_contract=dict(brim_to_crown_radius_x=1.75,brim_to_crown_radius_y=1.65,band_height_world=.053,source_band_pixels='Dark detail at native rows11..12',user_structure_reference='Fedora photo supplied2026-10-23 clarifies crown/brim/band geometry; not a photoreal material target.'),world_pixels=330,canvas=[512,512])
    cp=dest/'controls.json';cp.write_text(json.dumps(controls,indent=2)+'\n')
    result=dict(item='wide-brimmed-hat',head=c['head'],blend=ref(p),controls=ref(cp),resumed_from=source,script=ref(Path(__file__)),renders=records,body_independent=True,head_sources_unchanged=True,native_acceptance=False,approval='PENDING')
    (dest/'receipt.json').write_text(json.dumps(result,indent=2)+'\n');results.append(result);print('CORRECTED_HAT',key,flush=True)
OUT.mkdir(parents=True,exist_ok=True);(OUT/'receipt.json').write_text(json.dumps(results,indent=2)+'\n')
