"""Resume the selected mail model and add restrained covered chest curvature."""
from pathlib import Path
import sys,json,hashlib,math
import bpy

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import refine_mail_links_and_girths as old
import build_pilot_human_tunics as shading
BASE=ROOT/'local/limbless-pilot-v1/equipment'
SRC=BASE/'mail-material-fits-v2'
OUT=BASE/'mail-sternum-fits-v1'
KEYS=['sheeptaur-male-standard','sheeptaur-female-standard','sheeptaur-female-fat']
CONTROLS={KEYS[0]:dict(depth_pixels=8,center_row=422,vertical_radius_pixels=50),
          KEYS[1]:dict(depth_pixels=12,center_row=425,vertical_radius_pixels=52),
          KEYS[2]:dict(depth_pixels=14,center_row=439,vertical_radius_pixels=56)}

def ref(p):return dict(path=p.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest())

def recess(points,segments,limit,c):
    # One broad central recess, without cup seams, added projection or cutouts.
    changed=[];protected=[]
    for index,p in enumerate(points):
        before=p.co.copy();row=660-before.z*330;j=index%segments
        front=math.sin(j*2*math.pi/segments)
        if index<limit and front>0 and abs(row-c['center_row'])<c['vertical_radius_pixels']:
            # Compact C1 blend protects neckline, waist, back and silhouette sides.
            u=(row-c['center_row'])/c['vertical_radius_pixels'];vertical=(1-u*u)**2
            i=index//segments;ring=points[i*segments:(i+1)*segments]
            halfwidth=max(abs(v.co.x) for v in ring)
            sigma=max(.035,halfwidth*.30)
            lateral=math.exp(-.5*(before.x/sigma)**2)
            delta=c['depth_pixels']/330*vertical*lateral*front**4
            p.co.y+=delta
            if delta>1e-8:changed.append((index,delta))
        if p.co==before:protected.append(index)
        assert p.co.x==before.x and p.co.z==before.z
    return dict(changed_vertices=len(changed),protected_vertices=len(protected),
                maximum_recession_pixels=max((d*330 for _,d in changed),default=0))

def main():
    receipt=json.loads((SRC/'receipt.json').read_text());assert ref(ROOT/receipt['blend']['path'])==receipt['blend']
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/receipt['blend']['path']));bpy.context.preferences.filepaths.save_version=0
    OUT.mkdir(exist_ok=True);scene=bpy.context.scene;scene.render.threads_mode='FIXED';scene.render.threads=4
    scene.cycles.samples=12;scene.cycles.use_denoising=False
    body=bpy.data.objects['SHEEPTAUR_FIT_CAGE'];cloth=bpy.data.objects['REFERENCE_MAIL_SHARED_TOPOLOGY'];edge=bpy.data.objects['NECK_HEM_CUFFS_SHARED_TOPOLOGY']
    edge_before=old.checksum(edge);changes={}
    for name in ['Basis']+KEYS:
        control=CONTROLS[KEYS[0] if name=='Basis' else name]
        changes[name]={'proxy':recess(body.data.shape_keys.key_blocks[name].data,64,47*64,control),
                       'garment':recess(cloth.data.shape_keys.key_blocks[name].data,96,65*96,control)}
    for ob in [body,cloth]:
        for v,p in zip(ob.data.vertices,ob.data.shape_keys.key_blocks['Basis'].data):v.co=p.co
        ob.data.update()
    assert old.checksum(edge)==edge_before
    mat=cloth.data.materials[0];clay=shading.cel('Restrained sternum clay diagnostic',.72,.28)
    # The former two-tone ramp classified almost the entire front as one flat
    # highlight, concealing the new shallow curvature. Retain cel shading with
    # one restrained intermediate plane tone rather than drawing anatomy lines.
    for material,light,shadow in [(mat,.85,.30),(clay,.72,.28)]:
        ramp=next(n for n in material.node_tree.nodes if n.type=='VALTORGB').color_ramp
        ramp.elements[0].position=.12;ramp.elements[0].color=(shadow,shadow,shadow,1)
        ramp.elements[1].position=.76;ramp.elements[1].color=(light,light,light,1)
        mid=ramp.elements.new(.44);value=light*.78;mid.color=(value,value,value,1)
    neutral,wool=body.data.materials[:2]
    hold=bpy.data.materials.new('Source sprite depth only');hold.use_nodes=True
    nodes=hold.node_tree.nodes;nodes.clear();h=nodes.new('ShaderNodeHoldout');o=nodes.new('ShaderNodeOutputMaterial');hold.node_tree.links.new(h.outputs[0],o.inputs['Surface'])
    transparent=bpy.data.materials.new('Original source foreground legs');transparent.use_nodes=True
    nodes=transparent.node_tree.nodes;nodes.clear();h=nodes.new('ShaderNodeBsdfTransparent');o=nodes.new('ShaderNodeOutputMaterial');transparent.node_tree.links.new(h.outputs[0],o.inputs['Surface'])
    body.data.materials[0]=body.data.materials[1]=hold;body.data.materials.append(transparent);clear=len(body.data.materials)-1
    lower=[p.index for p in body.data.polygons if p.material_index==1];assert len(lower)==4800
    legs=lower[800:4000]
    for index in legs:body.data.polygons[index].material_index=clear
    renders={}
    for key in KEYS:
        old.activate([body,cloth,edge],key);dest=OUT/key;dest.mkdir(exist_ok=True);renders[key]={}
        for face in ['south','east','north']:
            scene.camera=bpy.data.objects['CAMERA_'+face];renders[key][face]={}
            for mode,material in [('mail-full',mat),('mail-visible',mat),('clay-visible',clay)]:
                body.hide_render=mode=='mail-full';cloth.data.materials[0]=material
                path=dest/f'{mode}-{face}.png';scene.render.filepath=str(path)
                bpy.ops.render.render(write_still=True);renders[key][face][mode]=ref(path)
        print('STERNUM_FIT_RENDERED',key,flush=True)
    old.activate([body,cloth,edge],KEYS[0]);body.hide_render=False;cloth.data.materials[0]=mat
    body.data.materials[0]=neutral;body.data.materials[1]=wool
    for index in legs:body.data.polygons[index].material_index=1
    checks={ob.name:old.checksum(ob) for ob in [body,cloth,edge]}
    blend=OUT/'fitted-mail-sternum.blend';bpy.ops.wm.save_as_mainfile(filepath=str(blend));bpy.ops.wm.open_mainfile(filepath=str(blend))
    assert all(old.checksum(bpy.data.objects[name])==digest for name,digest in checks.items())
    record=dict(scope='Restrained covered sternum curvature in the three selected mail fits',
        variants=KEYS,resumed_from=receipt['blend'],blend=ref(blend),script=ref(Path(__file__)),
        texture=receipt['texture'],projection=receipt['projection'],controls=CONTROLS,
        geometry_changes=changes,reopened_geometry=checks,neckline_hem_back_edges_unchanged=True,
        body_policy='Only fitting proxy changed; original body/head images remain immutable references',
        renders=renders,native_acceptance=False,status='Awaiting source-bound composition and independent review')
    (OUT/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
if __name__=='__main__':main()
