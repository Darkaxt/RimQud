"""Source-bound detailed fitting bodies and a separate draped robe experiment."""
from pathlib import Path
import hashlib, json, math, sys
import bpy
import numpy as np
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import build_pilot_human_tunics as helper
OUT=ROOT/'local/limbless-pilot-v1/equipment/detailed-body-fit-trial-v1'
PPW=330

def ref(p):
    return dict(path=p.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest())

def cel(name,values=(.27,.60,.88)):
    m=bpy.data.materials.new(name);m.use_nodes=True
    n=m.node_tree.nodes;n.clear();l=m.node_tree.links
    g=n.new('ShaderNodeNewGeometry');dot=n.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';dot.inputs[1].default_value=(-.35,-.65,.72)
    ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.interpolation='CONSTANT'
    ramp.color_ramp.elements[0].position=.10;ramp.color_ramp.elements[0].color=(*([values[0]]*3),1)
    ramp.color_ramp.elements[1].position=.66;ramp.color_ramp.elements[1].color=(*([values[2]]*3),1)
    e=ramp.color_ramp.elements.new(.38);e.color=(*([values[1]]*3),1)
    emit=n.new('ShaderNodeEmission');o=n.new('ShaderNodeOutputMaterial')
    l.new(g.outputs['Normal'],dot.inputs[0]);l.new(dot.outputs['Value'],ramp.inputs[0]);l.new(ramp.outputs['Color'],emit.inputs['Color']);l.new(emit.outputs[0],o.inputs['Surface'])
    return m,emit

def fabric():
    m,emit=cel('Neutral woven wool with coherent warp and weft',(.36,.69,.90));n=m.node_tree.nodes;l=m.node_tree.links
    base=emit.inputs['Color'].links[0].from_socket;tex=n.new('ShaderNodeTexCoord')
    a=n.new('ShaderNodeTexWave');a.wave_type='BANDS';a.bands_direction='X';a.inputs['Scale'].default_value=76
    b=n.new('ShaderNodeTexWave');b.wave_type='BANDS';b.bands_direction='Z';b.inputs['Scale'].default_value=76
    for wave in (a,b):l.new(tex.outputs['Object'],wave.inputs['Vector'])
    weave=n.new('ShaderNodeMath');weave.operation='MULTIPLY';l.new(a.outputs['Color'],weave.inputs[0]);l.new(b.outputs['Color'],weave.inputs[1])
    contrast=n.new('ShaderNodeMapRange');contrast.inputs['From Min'].default_value=0;contrast.inputs['From Max'].default_value=1;contrast.inputs['To Min'].default_value=.80;contrast.inputs['To Max'].default_value=1
    l.new(weave.outputs[0],contrast.inputs['Value']);mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;l.new(base,mix.inputs[1]);l.new(contrast.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],emit.inputs['Color'])
    return m

def loft(name,rows,material,relief=None,radial=192,cloth=False):
    verts=[]
    for row,cx,cy,rx,ry in rows:
        for j in range(radial):
            t=j*2*math.pi/radial;sn,co=math.sin(t),math.cos(t)
            fold=0
            if cloth:
                drop=max(0,min(1,(row-485)/160));fold=(2+7*drop)*math.cos(11*t+.35*math.sin(row/75))/PPW
            x=cx+(rx+fold)*co;y=cy+(ry+fold)*sn
            if relief is not None:
                face='south' if sn<0 else 'north';px=max(0,min(511,round(256+x*PPW)));py=max(0,min(767,round(row)))
                displacement=float(relief[face][py,px])/PPW*abs(sn)**6
                y+=math.copysign(displacement,sn)
                if sn<0 and 370<row<485:
                    # Source sternum line creates a real shallow central recess.
                    y+=6/PPW*math.exp(-.5*(x/max(.03,rx*.20))**2)*math.exp(-.5*((row-427)/35)**2)*abs(sn)**8
            verts.append((x,y,(660-row)/PPW))
    faces=[]
    for i in range(len(rows)-1):
        for j in range(radial):
            q=(j+1)%radial;faces.append((i*radial+j,(i+1)*radial+j,(i+1)*radial+q,i*radial+q))
    faces.extend([tuple(range(radial)),tuple(reversed(range((len(rows)-1)*radial,len(rows)*radial)))])
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.materials.append(material);mesh.update();o=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(o)
    for p in mesh.polygons:p.use_smooth=True
    o['role']='primary';return o

def body(job,clay):
    relief=np.load(ROOT/job['relief']);trunk=loft('Detailed source torso and hump',job['trunk'],clay,relief)
    neck=loft('Actual separate long neck fit',job['neck'],clay,radial=128)
    bpy.ops.object.select_all(action='DESELECT');trunk.select_set(True);neck.select_set(True);bpy.context.view_layer.objects.active=trunk;bpy.ops.object.join()
    remesh=trunk.modifiers.new('Fuse source neck and torso at 1.5 source-pixel resolution','REMESH');remesh.mode='VOXEL';remesh.voxel_size=1.5/PPW;remesh.use_smooth_shade=True;bpy.ops.object.modifier_apply(modifier=remesh.name)
    smooth=trunk.modifiers.new('Remove voxel stair steps while retaining anatomy','SMOOTH');smooth.factor=.35;smooth.iterations=3;bpy.ops.object.modifier_apply(modifier=smooth.name)
    trunk.name='DETAILED_FITTING_BODY';trunk['production_body_replacement']=False
    return trunk

def robe(job,material,ink):
    source=np.array(job['trunk']);rows=source.copy();count=len(rows)
    # Tension bridges small body rolls; below the hips the fabric hangs rather
    # than shrinking back around the body. The original fitting body stays intact.
    for col in [1,2,3,4]:
        values=source[:,col];radius=9;pad=np.pad(values,(radius,radius),mode='edge');kernel=np.hanning(2*radius+1);kernel/=kernel.sum();rows[:,col]=np.convolve(pad,kernel,'valid')
    rows[:,3:]+=13/PPW
    for i,r in enumerate(rows):
        row=r[0]
        if row>=510:
            lower=source[(source[:,0]>=505)&(source[:,0]<=640)]
            r[3]=max(r[3],float(lower[:,3].max())+13/PPW)
            back=max(lower[:,2]+lower[:,4])+13/PPW;front=min(lower[:,2]-lower[:,4])-13/PPW
            r[2]=(front+back)/2;r[4]=(back-front)/2
    final=rows[-1].copy();final[0]=666;rows=np.vstack([rows,final])
    cloth=loft('Draped continuous closed-shoulder wrap robe',rows,material,radial=192,cloth=True)
    # The long neck actually passes through a cut in the complete robe volume.
    cut=np.array(job['neck']);cut[:,3:]+=6/PPW;cutter=loft('Actual fitted long-neck opening',cut,material,radial=96)
    bpy.context.view_layer.objects.active=cloth
    modifier=cloth.modifiers.new('Physical long-neck opening','BOOLEAN');modifier.operation='DIFFERENCE';modifier.solver='EXACT';modifier.object=cutter;bpy.ops.object.modifier_apply(modifier=modifier.name);cutter.hide_render=True
    def sample(row,t,offset=0):
        v=[float(np.interp(row,rows[:,0],rows[:,i])) for i in range(1,5)];cx,cy,rx,ry=v;drop=max(0,min(1,(row-485)/160));fold=(2+7*drop)*math.cos(11*t+.35*math.sin(row/75))/PPW
        return (cx+(rx+fold+offset)*math.cos(t),cy+(ry+fold+offset)*math.sin(t),(660-row)/PPW)
    items=[cloth]
    for name,row,radius in [('Weighted turned hem',665,.005),('Soft self-fabric waist tie',512,.008)]:
        points=[sample(row,j*2*math.pi/96,.004) for j in range(96)];o=helper.cord(name,points,ink,radius,True);o['role']='detail';items.append(o)
    seam=[sample(row,-math.pi/2+.14+.05*math.sin(row/100),.006) for row in range(430,665,3)]
    o=helper.cord('Overlapping wrap front seam',seam,ink,.0035);o['role']='detail';items.append(o)
    # Selective construction lines follow real folds; no random mineral dots.
    for theta in [-2.35,-.85,.85,2.35]:
        pts=[sample(row,theta+.08*math.sin(row/90),.002) for row in range(535,645,3)]
        o=helper.cord('Long falling cloth fold',pts,ink,.002);o['role']='detail';items.append(o)
    return items

def main():
    jobs=json.loads((OUT/'jobs.json').read_text());catalog=json.loads((ROOT/'local/limbless-pilot-v1/stage1-authoring-v1/asset-catalog.json').read_text());selected=next(x for x in catalog['closed_garments'] if x['variant']=='dromad-male-fat')
    results=[]
    for job in jobs:
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/selected['model']['path']));bpy.context.preferences.filepaths.save_version=0;scene=bpy.context.scene
        for o in scene.objects:
            if o.type in ['MESH','CURVE']:o.hide_render=True
        scene.render.threads_mode='FIXED';scene.render.threads=4;scene.cycles.samples=8;scene.cycles.use_denoising=False;scene.render.film_transparent=True;scene.render.resolution_x=512;scene.render.resolution_y=768;scene.render.resolution_percentage=100;scene.render.image_settings.color_mode='RGBA';scene.view_settings.view_transform='Standard';scene.view_settings.look='None'
        clay,_=cel('Detailed fitting clay');woven=fabric();ink=helper.emission('Strong selective cloth ink',.012);fit=body(job,clay);items=robe(job,woven,ink)
        silhouette=bpy.data.collections.new('Current trial silhouette');scene.collection.children.link(silhouette)
        for o in [fit]+items:silhouette.objects.link(o)
        scene.render.use_freestyle=True;fs=scene.view_layers[0].freestyle_settings
        for line in list(fs.linesets):fs.linesets.remove(line)
        line=fs.linesets.new('Readable current silhouette');line.select_by_collection=True;line.collection=silhouette;line.select_crease=False;line.select_border=line.select_silhouette=line.select_contour=True;line.linestyle.color=(.006,.006,.006);line.linestyle.thickness=3.5
        folder=OUT/job['variant'];views={}
        for face,(x,y) in dict(south=(0,-6),east=(-6,0),north=(0,6)).items():
            z=(660-384)/PPW;cam=scene.camera=bpy.data.objects.new('DETAIL_CAMERA_'+face,bpy.data.cameras.new('Detailed '+face));scene.collection.objects.link(cam);cam.data.type='ORTHO';cam.data.ortho_scale=768/PPW;cam.location=(x,y,z);cam.rotation_euler=(Vector((0,0,z))-cam.location).to_track_quat('-Z','Y').to_euler();views[face]={}
            for mode in ['body-clay','robe','robe-clay']:
                fit.hide_render=mode!='body-clay'
                for o in items:o.hide_render=mode=='body-clay'
                cloth=items[0];cloth.data.materials[0]=clay if mode=='robe-clay' else woven
                p=folder/f'{mode}-{face}.png';scene.render.filepath=str(p);bpy.ops.render.render(write_still=True);views[face][mode]=ref(p)
        items[0].data.materials[0]=woven;fit.hide_render=True
        target=folder/'detailed-body-and-robe.blend';bpy.ops.wm.save_as_mainfile(filepath=str(target));body_count=len(fit.data.vertices);bpy.ops.wm.open_mainfile(filepath=str(target));assert len(bpy.data.objects['DETAILED_FITTING_BODY'].data.vertices)==body_count
        receipt=dict(variant=job['variant'],body_vertices=body_count,source_body=job['body'],model=ref(target),views=views,script=ref(Path(__file__)),controls=ref(folder/'controls.json'),source_preservation=True,review='Candidate; source silhouette and cloth drape review pending',limitations=job['method'])
        (folder/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');results.append(receipt);print('DETAILED_TRIAL_RENDERED',job['variant'],body_count,flush=True)
    (OUT/'receipt.json').write_text(json.dumps(results,indent=2)+'\n')

if __name__=='__main__':main()
