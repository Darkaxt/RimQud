"""Resume the trial mesh; refine volume and fit cloth to its actual surface."""
from pathlib import Path
import sys,math,json,hashlib
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import trial_detailed_body_meshes as trial
SRC=trial.OUT;OUT=SRC.parent/'detailed-body-fit-trial-v2';PPW=330

def ref(p):return dict(path=p.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest())

def old_rows(job):
    a=np.array(job['trunk']);rows=a.copy();radius=9;k=np.hanning(19);k/=k.sum()
    for j in range(1,5):rows[:,j]=np.convolve(np.pad(a[:,j],(radius,radius),mode='edge'),k,'valid')
    rows[:,3:]+=13/PPW;lower=a[(a[:,0]>=505)&(a[:,0]<=640)]
    for r in rows:
        if r[0]>=510:
            r[3]=max(r[3],lower[:,3].max()+13/PPW);front=min(lower[:,2]-lower[:,4])-13/PPW;back=max(lower[:,2]+lower[:,4])+13/PPW;r[2]=(front+back)/2;r[4]=(back-front)/2
    last=rows[-1].copy();last[0]=666;return np.vstack([rows,last])

def refine_body(o,job):
    a=np.empty(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',a);a=a.reshape(-1,3);rows=np.array(job['trunk']);y=660-a[:,2]*PPW;cx=np.interp(y,rows[:,0],rows[:,1]);cy=np.interp(y,rows[:,0],rows[:,2]);rx=np.interp(y,rows[:,0],rows[:,3]);ry=np.interp(y,rows[:,0],rows[:,4]);u=(a[:,0]-cx)/rx;sn=np.sqrt(np.maximum(0,1-u*u));front=a[:,1]<cy;sign=np.where(front,-1,1)
    field=np.load(ROOT/job['relief']);px=np.clip(np.rint(256+a[:,0]*PPW).astype(int),0,511);py=np.clip(np.rint(y).astype(int),0,767);delta=np.where(front,field['south'][py,px],field['north'][py,px]);mask=(y>350)&(y<655)&(abs(a[:,1]-cy)<ry+12/PPW)
    # The first experiment used copysign, turning dark crease recesses into
    # bumps. Apply the signed source relief instead, preserving the silhouette.
    a[:,1]+=np.where(mask,(delta-abs(delta))*sign*sn**6/PPW,0)
    center=450 if 'female' in job['variant'] else 465
    z=np.exp(-.5*((y-center)/32)**2);cleft=np.exp(-.5*(u/.18)**2);lobes=np.exp(-.5*((u-.45)/.20)**2)+np.exp(-.5*((u+.45)/.20)**2)
    change=(8*cleft-4*lobes)*z/PPW
    a[:,1]+=np.where(front&mask,change,0)
    o.data.vertices.foreach_set('co',a.ravel());o.data.update()
    smooth=o.modifiers.new('Gentle anatomical surface relaxation','SMOOTH');smooth.factor=.12;smooth.iterations=2;bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=smooth.name)

def studio():
    m=bpy.data.materials.new('Neutral studio clay for actual geometry inspection');m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(.58,.58,.58,1);p.inputs['Roughness'].default_value=.72
    for name,loc,energy,size in [('Key',(-3,-4,5),430,4),('Fill',(3,-1,3),180,3),('Rim',(0,4,4),310,3)]:
        d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector((0,0,.7))-o.location).to_track_quat('-Z','Y').to_euler()
    world=bpy.context.scene.world
    if world is None:
        world=bpy.data.worlds.new('Neutral fitting studio');bpy.context.scene.world=world
    world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.3,.3,.3,1);world.node_tree.nodes['Background'].inputs[1].default_value=.15
    return m

def refine_robe(job,cloth,items,fit):
    old=old_rows(job);new=old.copy();raw=np.array(job['trunk']);waist=510;end=666
    # A gentle A-line skirt grows from the waist and clears the actual hips.
    # It no longer starts as a rigid full-width cylinder at the belt.
    waist_values=[np.interp(waist,raw[:,0],raw[:,j]) for j in range(1,5)];lower=raw[(raw[:,0]>=510)&(raw[:,0]<645)]
    for row in new:
        y=row[0]
        if y>=waist:
            t=(y-waist)/(end-waist);rx=np.interp(y,raw[:,0],raw[:,3]);ry=np.interp(y,raw[:,0],raw[:,4]);cy=np.interp(y,raw[:,0],raw[:,2]);row[3]=max(rx+10/PPW,(1-t)*(waist_values[2]+10/PPW)+t*(lower[:,3].max()+17/PPW));row[4]=max(ry+10/PPW,(1-t)*(waist_values[3]+10/PPW)+t*(lower[:,4].max()+17/PPW));row[2]=cy
    def mapped(p):
        y=660-p.z*PPW;ov=[np.interp(y,old[:,0],old[:,j]) for j in range(1,5)];nv=[np.interp(y,new[:,0],new[:,j]) for j in range(1,5)];t=math.atan2((p.y-ov[1])/ov[3],(p.x-ov[0])/ov[2]);drop=max(0,min(1,(y-485)/160));of=(2+7*drop)*math.cos(11*t+.35*math.sin(y/75))/PPW;nf=7*drop*math.cos(7*t+.20*math.sin(y/90))/PPW
        return Vector((nv[0]+(p.x-ov[0])*(nv[2]+nf)/(ov[2]+of),nv[1]+(p.y-ov[1])*(nv[3]+nf)/(ov[3]+of),p.z))
    for v in cloth.data.vertices:v.co=mapped(v.co)
    for o in items:
        if o.type!='CURVE':continue
        for s in o.data.splines:
            for p in s.bezier_points:p.co=mapped(p.co);p.handle_left=mapped(p.handle_left);p.handle_right=mapped(p.handle_right)
        o.data.bevel_depth=.0018 if 'fold' in o.name.lower() else .003
    cloth.data.update();bpy.context.view_layer.update();tree=BVHTree.FromObject(fit,bpy.context.evaluated_depsgraph_get());contacts=0;minimum=2/PPW
    for v in cloth.data.vertices:
        p,n,index,d=tree.find_nearest(v.co)
        if p is not None and (v.co-p).dot(n)<minimum:
            v.co=p+n*minimum;contacts+=1
    cloth.data.update();return contacts

def main():
    OUT.mkdir(exist_ok=True);results=[]
    for job in json.loads((SRC/'jobs.json').read_text()):
        folder=OUT/job['variant'];folder.mkdir(exist_ok=True);prior=SRC/job['variant']/'detailed-body-and-robe.blend';bpy.ops.wm.open_mainfile(filepath=str(prior));bpy.context.preferences.filepaths.save_version=0;scene=bpy.context.scene;scene.render.threads_mode='FIXED';scene.render.threads=4
        fit=bpy.data.objects['DETAILED_FITTING_BODY'];cloth=next(o for o in scene.objects if o.name.startswith('Draped continuous'));items=[o for o in scene.objects if not o.hide_render and o.type in ['MESH','CURVE']]
        refine_body(fit,job);contacts=refine_robe(job,cloth,items,fit);clay=studio()
        for o in items:
            if o.type=='CURVE':
                for col in list(o.users_collection):
                    if col.name=='Current trial silhouette':col.objects.unlink(o)
        fit.data.materials[0]=clay;fabric=cloth.data.materials[0];views={}
        for face in ['south','east','north']:
            scene.camera=bpy.data.objects['DETAIL_CAMERA_'+face];views[face]={}
            for mode in ['body-clay','robe','robe-clay']:
                fit.hide_render=mode!='body-clay'
                for o in items:o.hide_render=mode=='body-clay'
                cloth.data.materials[0]=clay if mode=='robe-clay' else fabric
                scene.cycles.samples=24 if mode!='robe' else 8;scene.cycles.use_denoising=mode!='robe';scene.render.use_freestyle=mode!='body-clay'
                path=folder/f'{mode}-{face}.png';scene.render.filepath=str(path);bpy.ops.render.render(write_still=True);views[face][mode]=ref(path)
        cloth.data.materials[0]=fabric;fit.hide_render=True;scene.render.use_freestyle=True;target=folder/'detailed-body-and-robe.blend';count=len(fit.data.vertices);bpy.ops.wm.save_as_mainfile(filepath=str(target));bpy.ops.wm.open_mainfile(filepath=str(target));assert len(bpy.data.objects['DETAILED_FITTING_BODY'].data.vertices)==count
        result=dict(variant=job['variant'],body_vertices=len(bpy.data.objects['DETAILED_FITTING_BODY'].data.vertices),resumed_from=ref(prior),model=ref(target),source_body=job['body'],views=views,collision_corrected_cloth_vertices=contacts,script=ref(Path(__file__)),status='Candidate; review pending',limits='Three source silhouettes constrain the exterior; source shading informs shallow relief. Hidden anatomy remains authored. Original body images unchanged.')
        (folder/'receipt.json').write_text(json.dumps(result,indent=2)+'\n');results.append(result);print('DETAILED_REFINED',job['variant'],flush=True)
    (OUT/'receipt.json').write_text(json.dumps(results,indent=2)+'\n')

if __name__=='__main__':main()
