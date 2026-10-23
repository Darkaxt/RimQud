"""Anatomical mass construction for the Dromad body trial, in source pixels.

The editable masses are retained. No row-width loft or painted-gray displacement
is used for the torso. Hidden depth is authored and requires visual review.
"""
from pathlib import Path
import json,math,hashlib
import bpy,bmesh
from mathutils import Vector
from mathutils.kdtree import KDTree

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'local/limbless-pilot-v1/equipment/anatomical-body-trial-v1'
PPW=330

def ref(path):return {'path':path.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}

def controls(female=False):
    masses=[]
    def mass(name,c,r,lean=0):masses.append({'name':name,'center_pixels':c,'radii_pixels':r,'lean_degrees':lean})
    def pair(name,x,y,row,r,lean=0):
        for side in [-1,1]:mass(name+(' left' if side<0 else ' right'),[side*x,y,row],r,lean)
    if not female:
        mass('Rib cage',[0,8,451],[104,70,98])
        mass('Abdominal core',[0,12,535],[107,76,94])
        mass('Rounded upper species hump',[0,28,366],[62,64,64],-8)
        mass('Lower hump transition',[0,38,412],[81,67,67],-8)
        pair('Shoulder',65,7,400,[39,65,55],-10)
        mass('Sternum bridge',[0,-33,443],[73,47,43])
        pair('Pectoral',61,-48,451,[64,51,44],-8)
        mass('Upper soft belly',[0,-25,522],[111,65,43],-8)
        mass('Lower hanging belly',[0,-16,565],[111,64,38],-8)
        pair('Lateral love handle',95,16,546,[43,61,47],-10)
        pair('Rear waist fold',63,50,506,[61,42,28],8)
        pair('Rear hip fold',69,52,549,[65,45,28],8)
        mass('Pelvic support',[0,28,608],[89,64,45])
        pair('Rounded thigh',65,33,606,[66,70,49],-8)
        neck={'top_row':241,'end_row':410,'top_y':-91,'end_y':-52,'top_rx':24,'top_ry':22,'end_rx':35,'end_ry':32}
        mass('Anterior neck bulge',[0,-95,326],[12,10,32],13)
    else:
        mass('Rib cage',[0,7,438],[58,52,72])
        mass('Waist core',[0,16,508],[55,49,61],-10)
        mass('Rounded upper species hump',[0,18,384],[42,45,49],-8)
        mass('Lower hump transition',[0,27,418],[48,47,50],-8)
        pair('Shoulder',36,1,411,[27,43,39],-10)
        mass('Sternum bridge',[0,-32,447],[38,36,34])
        pair('Chest volume',33,-46,452,[38,38,36],-8)
        mass('Soft abdomen',[0,-7,515],[55,42,49],-10)
        pair('Lateral hip',48,26,563,[37,49,45],-10)
        mass('Pelvic support',[0,31,589],[61,50,52])
        pair('Rounded thigh',43,36,603,[44,57,51],-8)
        neck={'top_row':261,'end_row':420,'top_y':-83,'end_y':-45,'top_rx':19,'top_ry':19,'end_rx':27,'end_ry':27}
        mass('Anterior neck bulge',[0,-83,337],[9,8,28],13)
    return {'variant':'dromad-female-standard' if female else 'dromad-male-fat','masses':masses,'neck':neck,'voxel_source_pixels':1.25,'surface_smooth_iterations':7,'surface_smooth_factor':.45}

def ellipsoid(item):
    cx,cy,row=item['center_pixels'];r=item['radii_pixels']
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=40,location=(cx/PPW,cy/PPW,(660-row)/PPW))
    o=bpy.context.object;o.name=item['name'];o.scale=Vector(r)/PPW;o.rotation_euler.x=math.radians(item['lean_degrees'])
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return o

def neck_tube(c):
    verts=[];rings=65;sides=96
    axis=Vector((0,c['top_y']-c['end_y'],c['end_row']-c['top_row'])).normalized()
    xaxis=Vector((1,0,0));yaxis=axis.cross(xaxis)
    for i in range(rings):
        t=i/(rings-1);cy=c['top_y']*(1-t)+c['end_y']*t;row=c['top_row']*(1-t)+c['end_row']*t
        flare=t**3;rx=c['top_rx']*(1-flare)+c['end_rx']*flare;ry=c['top_ry']*(1-flare)+c['end_ry']*flare
        center=Vector((0,cy,660-row))/PPW
        for j in range(sides):
            a=j*2*math.pi/sides;verts.append(center+(xaxis*rx*math.cos(a)+yaxis*ry*math.sin(a))/PPW)
    faces=[]
    for i in range(rings-1):
        for j in range(sides):q=(j+1)%sides;faces.append((i*sides+j,(i+1)*sides+j,(i+1)*sides+q,i*sides+q))
    faces.extend([tuple(range(sides)),tuple(reversed(range((rings-1)*sides,rings*sides)))])
    m=bpy.data.meshes.new('Tapered inclined neck');m.from_pydata(verts,[],faces);m.update();o=bpy.data.objects.new('Continuous long neck',m);bpy.context.scene.collection.objects.link(o)
    bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
    return o

def sculpt(c):
    parts=[ellipsoid(item) for item in c['masses']]+[neck_tube(c['neck'])]
    originals=bpy.data.collections.new('Editable anatomical construction');bpy.context.scene.collection.children.link(originals)
    for o in parts:
        for col in list(o.users_collection):col.objects.unlink(o)
        originals.objects.link(o)
    # Preserve editable anatomy and fuse duplicates into one continuous skin.
    copies=[]
    for o in parts:
        clone=o.copy();clone.data=o.data.copy();bpy.context.scene.collection.objects.link(clone);copies.append(clone)
    originals.hide_render=True;originals.hide_viewport=True
    bpy.ops.object.select_all(action='DESELECT')
    for o in copies:o.select_set(True)
    fit=copies[0];bpy.context.view_layer.objects.active=fit;bpy.ops.object.join()
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    m=fit.modifiers.new('Unified anatomical skin','REMESH');m.mode='VOXEL';m.voxel_size=c['voxel_source_pixels']/PPW;m.use_smooth_shade=True;bpy.ops.object.modifier_apply(modifier=m.name)
    m=fit.modifiers.new('Blend anatomical junctions','SMOOTH');m.factor=c['surface_smooth_factor'];m.iterations=c['surface_smooth_iterations'];bpy.ops.object.modifier_apply(modifier=m.name)
    fit.name='ANATOMICAL_BODY_SCULPT';fit['production_replacement']=False;fit['anatomy_controls']='controls.json'
    bm=bmesh.new();bm.from_mesh(fit.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    seen=set();components=0
    for v in bm.verts:
        if v in seen:continue
        components+=1;todo=[v];seen.add(v)
        while todo:
            node=todo.pop()
            for e in node.link_edges:
                other=e.other_vert(node)
                if other not in seen:seen.add(other);todo.append(other)
    stats={'vertices':len(bm.verts),'faces':len(bm.faces),'components':components,'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'degenerate_faces':sum(f.calc_area()<1e-12 for f in bm.faces),'signed_volume':bm.calc_volume(signed=True)}
    assert components==1 and stats['nonmanifold_edges']==stats['degenerate_faces']==0 and stats['signed_volume']>0,stats
    bm.to_mesh(fit.data);bm.free()
    for f in fit.data.polygons:f.use_smooth=True
    return fit,stats

def studio():
    m=bpy.data.materials.new('Untextured anatomy clay');m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(.64,.60,.52,1);p.inputs['Roughness'].default_value=.72
    for name,loc,energy,size in [('Key',(-3,-4,5),480,3),('Fill',(3,-2,3),130,3),('Rim',(0,4,4),280,3)]:
        d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.size=size;o=bpy.data.objects.new(name,d);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector((0,0,.7))-o.location).to_track_quat('-Z','Y').to_euler()
    world=bpy.data.worlds.new('Neutral studio');bpy.context.scene.world=world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs[1].default_value=.15
    return m

def export_viewer(fit,path):
    mesh=fit.data;mesh.calc_loop_triangles()
    # Indexed smooth normals, actual geometry. No source image is projected onto it.
    data={'positions':[round(float(x),6) for v in mesh.vertices for x in v.co], 'normals':[round(float(x),5) for v in mesh.vertices for x in v.normal], 'indices':[i for t in mesh.loop_triangles for i in t.vertices]}
    path.write_text(json.dumps(data,separators=(',',':')))

def main():
    OUT.mkdir(exist_ok=True);results=[]
    sources={j['variant']:j['body'] for j in json.loads((OUT.parent/'detailed-body-fit-trial-v1/jobs.json').read_text())}
    for female in [False,True]:
        c=controls(female);folder=OUT/c['variant'];folder.mkdir(exist_ok=True)
        bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0;scene=bpy.context.scene
        scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=4;scene.render.film_transparent=True;scene.render.image_settings.color_mode='RGBA';scene.view_settings.view_transform='Standard';scene.view_settings.look='None'
        fit,stats=sculpt(c);fit.data.materials.append(studio());views={}
        cam=bpy.data.objects.new('Inspection camera',bpy.data.cameras.new('Inspection camera'));scene.collection.objects.link(cam);scene.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=768/PPW
        for i in range(8):
            angle=i*math.pi/4;z=(660-384)/PPW;cam.location=(-6*math.sin(angle),-6*math.cos(angle),z);cam.rotation_euler=(Vector((0,0,z))-cam.location).to_track_quat('-Z','Y').to_euler();scene.render.resolution_x=512;scene.render.resolution_y=768;scene.render.resolution_percentage=100
            name={0:'south',2:'east',4:'north',6:'west'}.get(i,f'angle-{i*45:03d}');p=folder/f'body-{name}.png';scene.render.filepath=str(p);bpy.ops.render.render(write_still=True);views[name]=ref(p)
        cam.location=(-4,-6,2.5);cam.rotation_euler=(Vector((0,0,.72))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=1.8;scene.render.resolution_x=800;scene.render.resolution_y=800;p=folder/'body-oblique.png';scene.render.filepath=str(p);bpy.ops.render.render(write_still=True);views['oblique']=ref(p)
        model=folder/'anatomical-body.blend';bpy.ops.wm.save_as_mainfile(filepath=str(model))
        bpy.ops.object.select_all(action='DESELECT');fit.select_set(True);bpy.context.view_layer.objects.active=fit;glb=folder/'anatomical-body.glb';bpy.ops.export_scene.gltf(filepath=str(glb),export_format='GLB',use_selection=True,export_apply=True)
        viewer=folder/'mesh.json';export_viewer(fit,viewer)
        (folder/'controls.json').write_text(json.dumps(c,indent=2)+'\n')
        source={f:ref(ROOT/v['body']['path']) for f,v in sources[c['variant']]['views'].items()}
        assert all(source[f]['sha256']==sources[c['variant']]['views'][f]['body']['sha256'] for f in source)
        tree=KDTree(len(fit.data.vertices))
        for i,v in enumerate(fit.data.vertices):tree.insert(v.co,i)
        tree.balance();bpy.ops.object.select_all(action='DESELECT');bpy.ops.import_scene.gltf(filepath=str(glb));imported=[o for o in bpy.context.selected_objects if o.type=='MESH'];assert len(imported)==1
        stats['glb_reimport_maximum_deviation_world']=max(tree.find(imported[0].matrix_world@v.co)[2] for v in imported[0].data.vertices);assert stats['glb_reimport_maximum_deviation_world']<1e-5
        result={'variant':c['variant'],'source_body':source,'model':ref(model),'glb':ref(glb),'viewer_mesh':ref(viewer),'controls':ref(folder/'controls.json'),'script':ref(Path(__file__)),'geometry':stats,'views':views,'status':'Needs visual review; no clothing or production approval','method':'Explicit anatomical masses, retained editable construction, native voxel fusion. No row-bound loft, source-gray displacement or source-image projection. Hidden depth remains authored.'}
        (folder/'receipt.json').write_text(json.dumps(result,indent=2)+'\n');results.append(result);print('ANATOMICAL_SCULPT_SAVED',c['variant'],stats,flush=True)
    (OUT/'receipt.json').write_text(json.dumps(results,indent=2)+'\n')

if __name__=='__main__':main()
