"""Smooth-union skin over explicit Dromad anatomical volumes, in native Blender."""
from pathlib import Path
import json,math,sys
import bpy,bmesh,numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import sculpt_pilot_anatomical_bodies as anatomy
OUT=anatomy.OUT.parent/'anatomical-body-trial-v2'
PPW=330

def skin(c):
    step=2.;origin=np.array([-166.,-142.,-6.]);axes=[np.arange(origin[i],end,step,dtype=np.float32) for i,end in enumerate([168,152,456])]
    x,y,z=np.ix_(*axes);shape=(len(axes[0]),len(axes[1]),len(axes[2]));field=np.full(shape,1000,dtype=np.float32)
    parts=[]
    def union(distance,k):
        nonlocal field
        h=np.maximum(k-np.abs(field-distance),0)/k
        field=np.minimum(field,distance)-h*h*k*.25
    for item in c['masses']:
        parts.append(anatomy.ellipsoid(item));cx,cy,row=item['center_pixels'];rx,ry,rz=item['radii_pixels'];a=math.radians(item['lean_degrees'])
        qx=x-cx;qy=(y-cy)*math.cos(a)+(z-(660-row))*math.sin(a);qz=-(y-cy)*math.sin(a)+(z-(660-row))*math.cos(a)
        k0=np.sqrt((qx/rx)**2+(qy/ry)**2+(qz/rz)**2);k1=np.sqrt((qx/(rx*rx))**2+(qy/(ry*ry))**2+(qz/(rz*rz))**2)
        distance=np.where(k1<1e-6,-min(rx,ry,rz),k0*(k0-1)/np.maximum(k1,1e-6))
        union(distance,5 if 'neck bulge' in item['name'] else 17)
    # Cap the long inclined neck inside the chest; its visible root has no end plate.
    n=c['neck'].copy();n['end_row']=452 if 'male-fat' in c['variant'] else 438;n['end_rx']=18;n['end_ry']=18
    parts.append(anatomy.neck_tube(n))
    base=np.array([0,n['end_y'],660-n['end_row']],dtype=float);top=np.array([0,n['top_y'],660-n['top_row']],dtype=float);axis=top-base;length=np.linalg.norm(axis);axis/=length
    qy=y-base[1];qz=z-base[2];s=qy*axis[1]+qz*axis[2];cross=qy*axis[2]-qz*axis[1];t=np.clip(s/length,0,1)
    rx=18+(n['top_rx']-18)*t+9*np.sin(np.pi*t)**3;ry=18+(n['top_ry']-18)*t+7*np.sin(np.pi*t)**3
    radial=(np.sqrt((x/rx)**2+(cross/ry)**2)-1)*np.minimum(rx,ry)
    distance=np.maximum(radial,np.maximum(-s,s-length));union(distance,12)
    originals=bpy.data.collections.new('Editable anatomical masses');bpy.context.scene.collection.children.link(originals)
    for o in parts:
        for col in list(o.users_collection):col.objects.unlink(o)
        originals.objects.link(o)
    originals.hide_render=True;originals.hide_viewport=True
    # Marching tetrahedra shares crossings by their exact sampled-grid edge IDs.
    # This extracts the continuous blended field; it does not texture an envelope.
    field-=.000137;inside=field<0
    corners=np.array([[0,0,0],[1,0,0],[1,1,0],[0,1,0],[0,0,1],[1,0,1],[1,1,1],[0,1,1]])
    lo=inside[:-1,:-1,:-1].copy();hi=lo.copy()
    for dx,dy,dz in corners[1:]:
        view=inside[dx:dx+shape[0]-1,dy:dy+shape[1]-1,dz:dz+shape[2]-1];lo&=view;hi|=view
    ijk=np.argwhere(hi&~lo);flat=field.ravel();stride=np.array([shape[1]*shape[2],shape[2],1]);ids=(ijk[:,None,:]+corners[None,:,:])@stride
    triangles=[]
    for tet in [(0,1,2,6),(0,2,3,6),(0,3,7,6),(0,7,4,6),(0,4,5,6),(0,5,1,6)]:
        vi=ids[:,tet];mask=((flat[vi]<0)*np.array([1,2,4,8])).sum(axis=1)
        for case in range(1,15):
            selected=vi[mask==case]
            if not len(selected):continue
            inn=[i for i in range(4) if case&(1<<i)];out=[i for i in range(4) if not case&(1<<i)]
            if len(inn)==1:edges=[(inn[0],o) for o in out];pattern=[0,1,2]
            elif len(inn)==3:edges=[(i,out[0]) for i in inn];pattern=[0,1,2]
            else:edges=[(inn[0],out[0]),(inn[0],out[1]),(inn[1],out[1]),(inn[1],out[0])];pattern=[0,1,2,0,2,3]
            crossings=np.stack([selected[:,[a,b]] for a,b in edges],axis=1)
            triangles.append(crossings[:,pattern,:].reshape(-1,3,2))
    edges=np.concatenate(triangles).reshape(-1,2);edges.sort(axis=1);unique,inverse=np.unique(edges,axis=0,return_inverse=True)
    coords=np.stack(np.unravel_index(unique,shape),axis=-1).astype(np.float32)*step+origin
    values=flat[unique];fraction=values[:,0]/(values[:,0]-values[:,1]);verts=(coords[:,0]+fraction[:,None]*(coords[:,1]-coords[:,0]))/PPW
    faces=inverse.reshape(-1,3)
    m=bpy.data.meshes.new('Blended anatomical skin');m.from_pydata(verts.tolist(),[],faces.tolist());m.update();fit=bpy.data.objects.new('ANATOMICAL_BODY_SCULPT',m);bpy.context.scene.collection.objects.link(fit)
    bm=bmesh.new();bm.from_mesh(m)
    # Isosurface crossings can approach a sample corner from several edges.
    # Weld subpixel-coincident crossings before checking the closed skin.
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6)
    bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=1e-7)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    stats={'vertices':len(bm.verts),'faces':len(bm.faces),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'degenerate_faces':sum(f.calc_area()<1e-13 for f in bm.faces),'signed_volume':bm.calc_volume(signed=True)}
    assert stats['nonmanifold_edges']==stats['degenerate_faces']==0 and stats['signed_volume']>0,stats
    # Connectedness, not simply overlap between editable source primitives.
    seen=set();components=0
    for v in bm.verts:
        if v in seen:continue
        components+=1;seen.add(v);pending=[v]
        while pending:
            cur=pending.pop()
            for e in cur.link_edges:
                other=e.other_vert(cur)
                if other not in seen:seen.add(other);pending.append(other)
    stats['components']=components;assert components==1,stats
    bm.to_mesh(m);bm.free()
    for f in m.polygons:f.use_smooth=True
    fit['production_replacement']=False
    c['skin_method']='Smooth union of explicitly authored anatomical volumes; 17-pixel blend, 2-pixel sampled skin';c['neck']=n
    return fit,stats

def main():
    OUT.mkdir(exist_ok=True);results=[];sources={j['variant']:j['body'] for j in json.loads((OUT.parent/'detailed-body-fit-trial-v1/jobs.json').read_text())}
    for female in [False,True]:
        c=anatomy.controls(female);folder=OUT/c['variant'];folder.mkdir(exist_ok=True)
        bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0;scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=4;scene.render.film_transparent=True;scene.render.image_settings.color_mode='RGBA';scene.view_settings.view_transform='Standard';scene.view_settings.look='None'
        fit,stats=skin(c);fit.data.materials.append(anatomy.studio());views={}
        cam=bpy.data.objects.new('Inspection camera',bpy.data.cameras.new('Inspection camera'));scene.collection.objects.link(cam);scene.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=768/PPW
        for i in range(8):
            angle=i*math.pi/4;z=(660-384)/PPW;cam.location=(-6*math.sin(angle),-6*math.cos(angle),z);cam.rotation_euler=(Vector((0,0,z))-cam.location).to_track_quat('-Z','Y').to_euler();scene.render.resolution_x=512;scene.render.resolution_y=768;scene.render.resolution_percentage=100
            name={0:'south',2:'east',4:'north',6:'west'}.get(i,f'angle-{i*45:03d}');p=folder/f'body-{name}.png';scene.render.filepath=str(p);bpy.ops.render.render(write_still=True);views[name]=anatomy.ref(p)
        cam.location=(-4,-6,2.5);cam.rotation_euler=(Vector((0,0,.72))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=1.8;scene.render.resolution_x=800;scene.render.resolution_y=800;p=folder/'body-oblique.png';scene.render.filepath=str(p);bpy.ops.render.render(write_still=True);views['oblique']=anatomy.ref(p)
        model=folder/'anatomical-body.blend';bpy.ops.wm.save_as_mainfile(filepath=str(model));bpy.ops.object.select_all(action='DESELECT');fit.select_set(True);bpy.context.view_layer.objects.active=fit;glb=folder/'anatomical-body.glb';bpy.ops.export_scene.gltf(filepath=str(glb),export_format='GLB',use_selection=True,export_apply=True);viewer=folder/'mesh.json';anatomy.export_viewer(fit,viewer)
        (folder/'controls.json').write_text(json.dumps(c,indent=2)+'\n');source={f:anatomy.ref(ROOT/v['body']['path']) for f,v in sources[c['variant']]['views'].items()};assert all(source[f]['sha256']==sources[c['variant']]['views'][f]['body']['sha256'] for f in source)
        tree=KDTree(len(fit.data.vertices))
        for i,v in enumerate(fit.data.vertices):tree.insert(v.co,i)
        tree.balance();bpy.ops.object.select_all(action='DESELECT');bpy.ops.import_scene.gltf(filepath=str(glb));imported=[o for o in bpy.context.selected_objects if o.type=='MESH'];assert len(imported)==1;stats['glb_reimport_maximum_deviation_world']=max(tree.find(imported[0].matrix_world@v.co)[2] for v in imported[0].data.vertices);assert stats['glb_reimport_maximum_deviation_world']<1e-5
        result={'variant':c['variant'],'source_body':source,'model':anatomy.ref(model),'glb':anatomy.ref(glb),'viewer_mesh':anatomy.ref(viewer),'controls':anatomy.ref(folder/'controls.json'),'script':anatomy.ref(Path(__file__)),'anatomy_construction_script':anatomy.ref(Path(anatomy.__file__)),'geometry':stats,'views':views,'status':'Needs visual review; no clothing or production approval','method':c['skin_method'],'limits':'Source-informed authored depth; rotations are one physical sculpt, not reconstructed evidence of hidden anatomy.'}
        (folder/'receipt.json').write_text(json.dumps(result,indent=2)+'\n');results.append(result);print('ANATOMICAL_SKIN_SAVED',c['variant'],stats,flush=True)
    (OUT/'receipt.json').write_text(json.dumps(results,indent=2)+'\n')

if __name__=='__main__':main()
