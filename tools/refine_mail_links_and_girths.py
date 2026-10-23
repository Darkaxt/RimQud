"""Resume the approved mail shape; add constant-size 3D links and girths.

Links are placed by surface distance and built in orthonormal tangent frames.
No UV scale can stretch their diameter, including on the junction gussets.
"""
from pathlib import Path
import sys,json,math,hashlib,bisect
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import build_pilot_human_tunics as shape
SRC=ROOT/'local/limbless-pilot-v1/equipment/mail-fitting-trial-v6'
OUT=ROOT/'local/limbless-pilot-v1/equipment/mail-fitting-trial-v7'
PPW=330;N=96;M=64;RADIUS=2.7/PPW;WIRE=.52/PPW;SPACING=4.2/PPW

def ref(p):return dict(path=p.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def checksum(obj):
    raw=[tuple(v.co) for v in obj.data.vertices]
    raw += [tuple(v.co) for k in obj.data.shape_keys.key_blocks for v in k.data]
    return hashlib.sha256(repr(raw).encode()).hexdigest()
def activate(objects,key):
    for o in objects:
        for sk in o.data.shape_keys.key_blocks:
            if sk.name!='Basis':sk.value=1 if sk.name==key else 0
    bpy.context.view_layer.update()
def sample(points,d):
    lengths=[0.]
    for a,b in zip(points,points[1:]):lengths.append(lengths[-1]+(b-a).length)
    if d>lengths[-1]+1e-7:return None
    d=min(d,lengths[-1])
    i=max(0,min(len(points)-2,bisect.bisect_right(lengths,d)-1))
    t=(d-lengths[i])/max(1e-9,lengths[i+1]-lengths[i])
    return points[i].lerp(points[i+1],t)
def steel():return shape.cel('Physical linked steel highlights',.82,.24)
def leather():
    m=shape.cel('Authored brown leather girths',.4,.14)
    for n in m.node_tree.nodes:
        if n.type=='VALTORGB':
            n.color_ramp.elements[0].color=(.060,.025,.010,1)
            n.color_ramp.elements[1].color=(.23,.105,.035,1)
    return m
def mesh(name,verts,faces,mat):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.materials.append(mat);me.update()
    ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob)
    for p in me.polygons:p.use_smooth=True
    return ob

def links_for(key,cloth,flow=None):
    thick=cloth.modifiers.get('Mail thickness');thick.show_viewport=False;bpy.context.view_layer.update()
    ev=cloth.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh()
    vs=[v.co.copy() for v in me.vertices];polys=[tuple(p.vertices) for p in me.polygons]
    bvh=BVHTree.FromPolygons(vs,polys);ev.to_mesh_clear();thick.show_viewport=True
    points=[]
    def course(line,index,closed=False,flow_course=False):
        if len(line)<2:return
        if closed:line=line+[line[0]]
        total=sum((b-a).length for a,b in zip(line,line[1:]));d=(index%2)*SPACING*.5
        while d<total:
            p=sample(line,d);near,normal,face,distance=bvh.find_nearest(p)
            if near is not None:
                if flow and not flow_course and face in flow['faces']:
                    d+=SPACING;continue
                tangent=(sample(line,min(total,d+.002))-sample(line,max(0,d-.002))).normalized()
                tangent=(tangent-normal*tangent.dot(normal)).normalized()
                if tangent.length>.1:points.append((near,normal.normalized(),tangent,index))
            d+=SPACING
    # Horizontal courses on the human torso, sampled at fixed world spacing.
    for row in range(345,573,4):
        z=(660-row)/PPW;line=[]
        for j in range(N):
            col=[vs[i*N+j] for i in range(M+1)];p=None
            for a,b in zip(col,col[1:]):
                if min(a.z,b.z)<=z<=max(a.z,b.z) and abs(a.z-b.z)>1e-8:
                    p=a.lerp(b,(z-a.z)/(b.z-a.z));break
            if p is None:
                course(line,row//4);line=[]
            else:line.append(p)
        course(line,row//4,closed=len(line)==N)
    # Animal-back courses use arc distance, not a stretched UV interval.
    first=(M+1)*N
    columns=[]
    for j in range(N//2+1):
        columns.append([vs[M*N+(N//2+j)%N]]+[vs[first+(i-1)*(N//2+1)+j] for i in range(1,25)])
    distance=SPACING;index=0
    while True:
        line=[p for col in columns if (p:=sample(col,distance)) is not None]
        if len(line)<2:break
        course(line,index);distance+=4/PPW;index+=1
    if flow:
        # One uninterrupted set of courses crosses the human-back/barrel bend.
        columns=[[vs[row[j]] for row in flow['rows']] for j in range(N//2+1)]
        distance=0.;index=0
        while True:
            line=[p for col in columns if (p:=sample(col,distance)) is not None]
            if len(line)<2:break
            course(line,index,flow_course=True);distance+=4/PPW;index+=1
    # Fill both sewn gussets in physical Y/Z rows. Ray hits select that region;
    # a spatial separation check prevents doubled links at shared boundaries.
    kd=KDTree(len(points))
    for i,(p,*_) in enumerate(points):kd.insert(p,i)
    kd.balance();extra=[];gusset_first=len(polys)-42
    for sign in [-1,1]:
        for row in range(490,594,4):
            for ypx in range(260+(row%8)//4*2,441,4):
                start=Vector((sign*2,-(ypx-384)/PPW,(660-row)/PPW))
                hit,normal,face,d=bvh.ray_cast(start,Vector((-sign,0,0)),4)
                if hit is None or face<gusset_first:continue
                if kd.find(hit)[2]<3.1/PPW:continue
                if any((hit-p).length<3.1/PPW for p,*_ in extra[-100:]):continue
                tangent=Vector((0,1,0));tangent=(tangent-normal*tangent.dot(normal)).normalized()
                extra.append((hit,normal,tangent,row//4))
    points+=extra
    vertices=[];faces=[]
    for p,n,u,row in points:
        v=n.cross(u).normalized();tilt=math.radians(28 if row%2 else -28)
        v=(v*math.cos(tilt)+n*math.sin(tilt)).normalized();axis=u.cross(v).normalized()
        center=p+n*(1.9/PPW);start=len(vertices)
        for j in range(16):
            t=j*2*math.pi/16;rad=u*math.cos(t)+v*math.sin(t)
            for k in range(6):
                a=k*math.pi/3;vertices.append(tuple(center+rad*(RADIUS+WIRE*math.cos(a))+axis*WIRE*math.sin(a)))
        for j in range(16):
            for k in range(6):faces.append((start+j*6+k,start+((j+1)%16)*6+k,start+((j+1)%16)*6+(k+1)%6,start+j*6+(k+1)%6))
    ob=mesh('UNIFORM_STEEL_LINKS_'+key,vertices,faces,steel())
    ob['ring_centerline_diameter_world']=2*RADIUS;ob['wire_diameter_world']=2*WIRE
    ob['ring_count']=len(points);ob['material_role']='steel';ob['sampling']='Fixed surface distances and orthonormal tangent frames; no UV scaling'
    return ob

def girths_for(key,controls):
    entry=next(v for v in controls['variants'] if v['key']==key);profiles=entry['silhouettes']
    def row(face,y):return profiles[face][min(profiles[face],key=lambda r:abs(float(r)-y))]
    south=row('south',550);east=row('east',540)
    wx=(south[1]-south[0])/2*.91;length=(east[1]-east[0])/2;cy=(east[0]+east[1])/2
    vertices=[];faces=[]
    for pos in [-.38,.38]:
        screen=cy+length*pos;start=len(vertices)
        for i in range(49):
            a=-.50-(math.pi-1)*i/48
            for edge in [-4.5,4.5]:
                y=screen+edge;q=(y-cy)/length;section=math.sqrt(max(.01,1-q*q))
                x=-(wx*section+7)*math.cos(a);r=551-(76*section+7)*math.sin(a)
                vertices.append((x/PPW,-(y-384)/PPW,(660-r)/PPW))
        for i in range(48):faces.append((start+i*2,start+i*2+1,start+i*2+3,start+i*2+2))
    ob=mesh('LEATHER_UNDERBELLY_GIRTHS_'+key,vertices,faces,leather())
    solid=ob.modifiers.new('Leather strap thickness','SOLIDIFY');solid.thickness=1.2/PPW
    ob['material_role']='authored leather';ob['strap_count']=2;ob['strap_width_pixels_at_330ppw']=9
    return ob

def main():
    OUT.mkdir(exist_ok=True);old=json.loads((SRC/'receipt.json').read_text());assert ref(ROOT/old['blend']['path'])==old['blend']
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/old['blend']['path']));bpy.context.preferences.filepaths.save_version=0
    scene=bpy.context.scene;scene.render.threads_mode='FIXED';scene.render.threads=4;scene.cycles.samples=12
    body=bpy.data.objects['SHEEPTAUR_FIT_CAGE'];cloth=bpy.data.objects['REFERENCE_MAIL_SHARED_TOPOLOGY'];edge=bpy.data.objects['NECK_HEM_CUFFS_SHARED_TOPOLOGY'];objects=[body,cloth,edge]
    geometry_before={o.name:checksum(o) for o in objects};cloth.data.materials[0]=shape.cel('Dark voids behind linked steel',.19,.075)
    controls=json.loads((SRC/'controls.json').read_text());(OUT/'controls.json').write_text(json.dumps(controls,indent=2)+'\n')
    extras={};views={}
    for key in controls['trial_variants']:
        activate(objects,key);extras[key]=[links_for(key,cloth),girths_for(key,controls)]
        bpy.data.collections['Opening and edge ink'].objects.link(extras[key][1])
        for o in extras[key]:o.hide_render=True
    # Persist expensive physical-link construction before rendering. The source
    # .blend omits unused transient holdout shaders when saved, so recreate this
    # render-only material rather than looking up a name it cannot retain.
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'link-geometry-cache.blend'))
    hold=bpy.data.materials.new('Mail trial depth-only recipient');hold.use_nodes=True
    nodes=hold.node_tree.nodes;nodes.clear();h=nodes.new('ShaderNodeHoldout');out=nodes.new('ShaderNodeOutputMaterial');hold.node_tree.links.new(h.outputs[0],out.inputs['Surface'])
    neutral=body.data.materials[0];wool=body.data.materials[1]
    for key in controls['trial_variants']:
        activate(objects,key);dest=OUT/key;dest.mkdir(exist_ok=True);views[key]={}
        for o in extras[key]:o.hide_render=False
        for face in ['south','east','north']:
            scene.camera=bpy.data.objects['CAMERA_'+face];views[key][face]={}
            for mode in ['fit','item','visible']:
                body.hide_render=mode=='item';body.data.materials[0]=hold if mode=='visible' else neutral;body.data.materials[1]=hold if mode=='visible' else wool
                scene.render.use_freestyle=True;p=dest/f'{mode}-{face}.png';scene.render.filepath=str(p);bpy.ops.render.render(write_still=True);views[key][face][mode]=ref(p)
        for o in extras[key]:o.hide_render=True
        print('UNIFORM_LINKS_AND_GIRTHS',key,extras[key][0]['ring_count'],flush=True)
    activate(objects,'sheeptaur-female-standard')
    for o in extras['sheeptaur-female-standard']:o.hide_render=False
    body.hide_render=False;body.data.materials[0]=neutral;body.data.materials[1]=wool
    assert geometry_before=={o.name:checksum(o) for o in objects},'Approved garment/body geometry changed'
    blend=OUT/'sheeptaur-reference-and-mail.blend';bpy.ops.wm.save_as_mainfile(filepath=str(blend));bpy.ops.wm.open_mainfile(filepath=str(blend))
    assert geometry_before=={name:checksum(bpy.data.objects[name]) for name in geometry_before}
    record=dict(scope='Uniform physical linked mail and two leather underbelly girths',resumed_from=old['blend'],blend=ref(blend),script=ref(Path(__file__)),controls=ref(OUT/'controls.json'),renders=views,approved_shape_keys_unchanged=True,
      physical_links=dict(centerline_diameter_pixels=2*RADIUS*PPW,wire_diameter_pixels=2*WIRE*PPW,uniform_in_all_regions=True,not_uv_scaled=True,alternating_tilt_degrees=28),
      variants={k:dict(ring_count=int(v[0]['ring_count']),girth_count=2) for k,v in extras.items()},native_acceptance=False,status='Pending native source-art composition and material review.')
    (OUT/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')

if __name__=='__main__':main()
