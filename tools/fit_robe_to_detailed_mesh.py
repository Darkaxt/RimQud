"""Preserve clean dense bodies; drape intact cloth without collapsing its faces."""
from pathlib import Path
import sys,json,math,hashlib
import bpy,bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import refine_detailed_fit_trial as prior
OUT=prior.SRC.parent/'detailed-body-fit-trial-v3';PPW=330
def ref(p):return dict(path=p.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest())

def main():
    OUT.mkdir(exist_ok=True);results=[]
    for job in json.loads((prior.SRC/'jobs.json').read_text()):
        key=job['variant'];folder=OUT/key;folder.mkdir(exist_ok=True);resume=prior.OUT/key/'detailed-body-and-robe.blend';bpy.ops.wm.open_mainfile(filepath=str(resume));scene=bpy.context.scene;bpy.context.preferences.filepaths.save_version=0;fit=bpy.data.objects['DETAILED_FITTING_BODY'];scene.render.threads_mode='FIXED';scene.render.threads=4
        for o in scene.objects:
            if o.type in ['MESH','CURVE']:o.hide_render=True
        oldfile=prior.SRC/key/'detailed-body-and-robe.blend'
        with bpy.data.libraries.load(str(oldfile),link=False) as (available,wanted):
            wanted.objects=[n for n in available.objects if n.startswith(('Draped continuous','Weighted turned hem','Soft self-fabric waist tie','Overlapping wrap front seam','Long falling cloth fold'))]
        items=[]
        for o in wanted.objects:
            scene.collection.objects.link(o);o.hide_render=False;items.append(o)
        cloth=next(o for o in items if o.type=='MESH');cloth.name='CLEAN_DRAPED_ROBE';old=prior.old_rows(job);new=old.copy();raw=np.array(job['trunk']);tree=BVHTree.FromObject(fit,bpy.context.evaluated_depsgraph_get())
        # Sixteen source pixels clear measured surface relief (5), falling
        # folds (7), voxel tolerance (1) and a3pixel contact allowance.
        clear=16/PPW;waist=510;end=666;waist_values=[np.interp(waist,raw[:,0],raw[:,j]) for j in range(1,5)];lower=raw[(raw[:,0]>=510)&(raw[:,0]<645)]
        for r in new:
            y=r[0]
            if y>=430:
                rx=np.interp(y,raw[:,0],raw[:,3]);ry=np.interp(y,raw[:,0],raw[:,4]);r[3]=rx+clear;r[4]=ry+clear;r[2]=np.interp(y,raw[:,0],raw[:,2])
            if y>=waist:
                t=(y-waist)/(end-waist);r[3]=max(r[3],(1-t)*(waist_values[2]+clear)+t*(lower[:,3].max()+clear*1.15));r[4]=max(r[4],(1-t)*(waist_values[3]+clear)+t*(lower[:,4].max()+clear*1.15))
        def mapped(p):
            y=660-p.z*PPW;ov=[np.interp(y,old[:,0],old[:,j]) for j in range(1,5)];nv=[np.interp(y,new[:,0],new[:,j]) for j in range(1,5)];t=math.atan2((p.y-ov[1])/ov[3],(p.x-ov[0])/ov[2]);drop=max(0,min(1,(y-510)/155));of=(2+7*max(0,min(1,(y-485)/160)))*math.cos(11*t+.35*math.sin(y/75))/PPW;nf=7*drop*math.cos(7*t+.20*math.sin(y/90))/PPW
            return Vector((nv[0]+(p.x-ov[0])*(nv[2]+nf)/(ov[2]+of),nv[1]+(p.y-ov[1])*(nv[3]+nf)/(ov[3]+of),p.z))
        for v in cloth.data.vertices:v.co=mapped(v.co)
        for o in items:
            if o.type=='CURVE':
                for s in o.data.splines:
                    for p in s.bezier_points:p.co=mapped(p.co);p.handle_left=mapped(p.handle_left);p.handle_right=mapped(p.handle_right)
                o.data.bevel_depth=.0018 if 'fold' in o.name.lower() else .003
        cloth.data.update();signed=[]
        for v in cloth.data.vertices:
            p,n,i,d=tree.find_nearest(v.co)
            if p is not None:signed.append(((v.co-p).dot(n),660-v.co.z*PPW))
        bm=bmesh.new();bm.from_mesh(cloth.data);quality={'degenerate_faces':sum(f.calc_area()<1e-10 for f in bm.faces),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'faces':len(bm.faces)};bm.free();assert quality['degenerate_faces']==0,quality
        quality['inside_vertices_lower']=sum(d<-.002 and row>=430 for d,row in signed);quality['inside_vertices_upper']=sum(d<-.002 and row<430 for d,row in signed);quality['minimum_signed_clearance']=min(d for d,row in signed)
        col=bpy.data.collections.new('Clean dense body and draped robe silhouettes');scene.collection.children.link(col);col.objects.link(fit);col.objects.link(cloth)
        fs=scene.view_layers[0].freestyle_settings
        for line in list(fs.linesets):fs.linesets.remove(line)
        line=fs.linesets.new('Body matched exterior ink');line.select_by_collection=True;line.collection=col;line.select_crease=False;line.select_border=line.select_silhouette=line.select_contour=True;line.linestyle.color=(.006,.006,.006);line.linestyle.thickness=3.5
        clay=fit.data.materials[0];fabric=cloth.data.materials[0];views={}
        for face in ['south','east','north']:
            scene.camera=bpy.data.objects['DETAIL_CAMERA_'+face];views[face]={}
            for mode in ['body-clay','robe','robe-clay']:
                fit.hide_render=mode!='body-clay'
                for o in items:o.hide_render=mode=='body-clay'
                cloth.data.materials[0]=clay if mode=='robe-clay' else fabric;scene.cycles.samples=24 if mode!='robe' else 8;scene.cycles.use_denoising=mode!='robe';scene.render.use_freestyle=mode=='robe';p=folder/f'{mode}-{face}.png';scene.render.filepath=str(p);bpy.ops.render.render(write_still=True);views[face][mode]=ref(p)
        cloth.data.materials[0]=fabric
        for o in items:o.hide_render=True
        fit.hide_render=False;scene.render.use_freestyle=False;bpy.ops.object.select_all(action='DESELECT');fit.select_set(True);bpy.context.view_layer.objects.active=fit
        meshfile=folder/'detailed-fitting-body.glb';bpy.ops.export_scene.gltf(filepath=str(meshfile),export_format='GLB',use_selection=True)
        blend=folder/'detailed-body-and-robe.blend';bpy.ops.wm.save_as_mainfile(filepath=str(blend));count=len(fit.data.vertices);bpy.ops.wm.open_mainfile(filepath=str(blend));assert len(bpy.data.objects['DETAILED_FITTING_BODY'].data.vertices)==count
        result={'variant':key,'model':ref(blend),'body_glb':ref(meshfile),'body_vertices':count,'body_source':job['body'],'views':views,'cloth_geometry':quality,'resumed_from':ref(resume),'intact_cloth_source':ref(oldfile),'script':ref(Path(__file__)),'native_acceptance':False,'limits':'Source silhouettes and shallow source relief constrain an authored fitting proxy. Hidden depth is inferred; this trial does not replace body PNGs or certify all clothing.'};(folder/'receipt.json').write_text(json.dumps(result,indent=2)+'\n');results.append(result);print('CLEAN_DETAILED_FIT',key,quality,flush=True)
    (OUT/'receipt.json').write_text(json.dumps(results,indent=2)+'\n')
if __name__=='__main__':main()
