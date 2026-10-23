"""Build smooth fitting volumes from source silhouettes, never from painted ink."""
from pathlib import Path
import hashlib,json,math,sys
import bpy,bmesh
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import trial_detailed_body_meshes as base
from refine_detailed_fit_trial import studio
OUT=base.OUT.parent/'detailed-body-fit-trial-v4'
PPW=330

def ref(p):
    return {'path':p.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}

def smooth(a,radius=6):
    k=np.hanning(radius*2+1);k/=k.sum()
    return np.convolve(np.pad(a,(radius,radius),mode='edge'),k,'valid')

def build(job,clay):
    rows=np.array(job['trunk']);first=rows[0,0]
    for col in range(1,5):rows[:,col]=smooth(rows[:,col])
    # The hump starts as a rounded dome, rather than a wide, flat loft cap.
    for r in rows:
        t=min(1,(r[0]-first+4)/30)
        r[3:]*=math.sin(t*math.pi/2)
    cap=rows[0].copy();cap[0]=first-4;cap[3:]=.002
    rows=np.vstack([cap,rows])
    trunk=base.loft('Smooth silhouette-constrained trunk',rows,clay,radial=160)
    female='female' in job['variant']
    for v in trunk.data.vertices:
        row=660-v.co.z*PPW
        cx,cy,rx,ry=[float(np.interp(row,rows[:,0],rows[:,i])) for i in range(1,5)]
        u=(v.co.x-cx)/max(rx,.001)
        if v.co.y>=cy:continue
        center=451 if female else 466
        chest=math.exp(-.5*((row-center)/25)**2)
        # Broad paired chest and restrained sternum recess; source ink is not depth.
        dip=(12 if female else 5)*math.exp(-.5*(u/.22)**2)
        lobes=(3 if female else 1.5)*(math.exp(-.5*((u-.46)/.22)**2)+math.exp(-.5*((u+.46)/.22)**2))
        delta=(dip-lobes)*chest
        delta+=4*math.exp(-.5*(u/.17)**2)*math.exp(-.5*((row-610)/32)**2)
        if not female:
            for level in [515,558]:
                sag=level+7*(1-u*u)
                delta+=2.5*math.exp(-.5*((row-sag)/7)**2)
        v.co.y+=delta/PPW*max(0,1-u*u)**2
    # Only isolated stem measurements inform neck thickness. Below the hump,
    # the old last-span measurements included the whole torso and formed shelves.
    source=np.array(job['neck']);top=source[0,0]
    isolated=source[(source[:,0]>top+12)&(source[:,0]<min(first-20,top+65))]
    rx=float(np.median(isolated[:,3]));ry=float(np.median(isolated[:,4]))
    nrows=[]
    for row in np.arange(top,425,2):
        t=(row-top)/(425-top);cy=float(np.interp(min(row,first-20),source[:,0],source[:,2]))
        if row>first-20:cy+=(row-(first-20))*.00065
        blend=max(0,min(1,(row-360)/65));blend=blend*blend*(3-2*blend)
        body_cy=float(np.interp(row,rows[:,0],rows[:,2]))
        cy=cy*(1-blend)+body_cy*blend
        taper=1-.75*blend
        nrows.append([row,0,cy,rx*(1+.27*t*t)*taper,ry*(1+.45*t*t)*taper])
    neck=base.loft('Isolated stem with gradual root',nrows,clay,radial=128)
    bpy.ops.object.select_all(action='DESELECT');trunk.select_set(True);neck.select_set(True)
    bpy.context.view_layer.objects.active=trunk;bpy.ops.object.join()
    m=trunk.modifiers.new('Fuse clean anatomical volumes','REMESH');m.mode='VOXEL';m.voxel_size=1.5/PPW;m.use_smooth_shade=True
    bpy.ops.object.modifier_apply(modifier=m.name)
    m=trunk.modifiers.new('Continuous surface relaxation','SMOOTH');m.factor=.55;m.iterations=10
    bpy.ops.object.modifier_apply(modifier=m.name)
    trunk.name='DETAILED_FITTING_BODY'
    trunk['production_body_replacement']=False;trunk['depth_method']='Smooth silhouettes plus authored broad anatomical volumes; no painted-gray displacement'
    bm=bmesh.new();bm.from_mesh(trunk.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    stats={'vertices':len(bm.verts),'faces':len(bm.faces),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'degenerate_faces':sum(f.calc_area()<1e-12 for f in bm.faces),'signed_volume':bm.calc_volume(signed=True)}
    assert stats['nonmanifold_edges']==stats['degenerate_faces']==0 and stats['signed_volume']>0,stats
    bm.to_mesh(trunk.data);bm.free()
    for f in trunk.data.polygons:f.use_smooth=True
    return trunk,stats

def main():
    OUT.mkdir(exist_ok=True);results=[]
    for job in json.loads((base.OUT/'jobs.json').read_text()):
        bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
        bpy.context.preferences.filepaths.save_version=0
        scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
        scene.render.threads_mode='FIXED';scene.render.threads=4;scene.render.film_transparent=True
        scene.render.image_settings.color_mode='RGBA';scene.view_settings.view_transform='Standard';scene.view_settings.look='None'
        fit,stats=build(job,studio());folder=OUT/job['variant'];folder.mkdir(exist_ok=True);views={}
        for face,(x,y) in dict(south=(0,-6),east=(-6,0),north=(0,6),oblique=(-4,-6)).items():
            z=(660-384)/PPW
            cam=bpy.data.objects.new('CAMERA_'+face,bpy.data.cameras.new(face));scene.collection.objects.link(cam);scene.camera=cam
            cam.data.type='ORTHO';cam.data.ortho_scale=768/PPW
            cam.location=(x,y,z if face!='oblique' else 3);target=Vector((0,0,z))
            cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
            scene.render.resolution_x=512 if face!='oblique' else 800;scene.render.resolution_y=768 if face!='oblique' else 800
            scene.render.resolution_percentage=100;path=folder/f'body-{face}.png';scene.render.filepath=str(path);bpy.ops.render.render(write_still=True);views[face]=ref(path)
        scene.camera=bpy.data.objects['CAMERA_oblique'];path=folder/'detailed-fitting-body.blend';bpy.ops.wm.save_as_mainfile(filepath=str(path))
        bpy.ops.object.select_all(action='DESELECT');fit.select_set(True);bpy.context.view_layer.objects.active=fit
        glb=folder/'detailed-fitting-body.glb';bpy.ops.export_scene.gltf(filepath=str(glb),export_format='GLB',use_selection=True,export_apply=True)
        expected=[v.co.copy() for v in fit.data.vertices];tree=KDTree(len(expected))
        for i,p in enumerate(expected):tree.insert(p,i)
        tree.balance();bpy.ops.object.select_all(action='DESELECT');bpy.ops.import_scene.gltf(filepath=str(glb))
        imported=[o for o in bpy.context.selected_objects if o.type=='MESH'];assert len(imported)==1
        deviation=max(tree.find(imported[0].matrix_world@v.co)[2] for v in imported[0].data.vertices)
        assert deviation<1e-5
        stats['glb_reimport_maximum_deviation_world']=deviation
        sources={face:ref(ROOT/info['body']['path']) for face,info in job['body']['views'].items()}
        assert all(sources[f]['sha256']==job['body']['views'][f]['body']['sha256'] for f in sources)
        result=dict(variant=job['variant'],source_body=sources,model=ref(path),glb=ref(glb),views=views,geometry=stats,script=ref(Path(__file__)),status='Candidate pending independent visual review',limitations='Hidden volume and restrained anatomical recesses are authored, not reconstructed from three views. Source gray/ink is excluded from depth. No clothing fit approval or production replacement.')
        (folder/'receipt.json').write_text(json.dumps(result,indent=2)+'\n');results.append(result)
        print('VOLUMETRIC_BODY_SAVED',job['variant'],stats,flush=True)
    (OUT/'receipt.json').write_text(json.dumps(results,indent=2)+'\n')

if __name__=='__main__':main()
