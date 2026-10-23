"""Map the selected material to the three required saved mail fits; preserve geometry."""
from pathlib import Path
import sys,json,hashlib
import bpy
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import refine_mail_links_and_girths as old
import build_pilot_human_tunics as shading
BASE=ROOT/'local/limbless-pilot-v1/equipment'
SRC=BASE/'mail-fitting-trial-v10'
OUT=BASE/'mail-material-fits-v2'
TEXTURE=BASE/'mail-material-trial-v1/generated-mail-texture.png'
KEYS=['sheeptaur-male-standard','sheeptaur-female-standard','sheeptaur-female-fat']

def ref(path):return dict(path=path.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(path.read_bytes()).hexdigest())

def main():
    bpy.ops.wm.open_mainfile(filepath=str(SRC/'sheeptaur-reference-and-mail.blend'))
    bpy.context.preferences.filepaths.save_version=0
    scene=bpy.context.scene;scene.render.threads_mode='FIXED';scene.render.threads=4
    scene.cycles.samples=12;scene.cycles.use_denoising=False
    body=bpy.data.objects['SHEEPTAUR_FIT_CAGE'];cloth=bpy.data.objects['REFERENCE_MAIL_SHARED_TOPOLOGY'];edge=bpy.data.objects['NECK_HEM_CUFFS_SHARED_TOPOLOGY']
    names=[body.name,cloth.name,edge.name];before={o.name:old.checksum(o) for o in [body,cloth,edge]}
    OUT.mkdir(parents=True,exist_ok=True)
    # This derived material trial replaces decorative ring overlays only. The
    # original scene and all recipient/garment shape-key vertices remain intact.
    removed=[]
    for ob in list(bpy.data.objects):
        if ob.name.startswith('UNIFORM_STEEL_LINKS_'):
            removed.append(ob.name);bpy.data.objects.remove(ob,do_unlink=True)
        elif ob.name.startswith('LEATHER_UNDERBELLY_GIRTHS_'):ob.hide_render=True
    image=bpy.data.images.load(str(TEXTURE),check_existing=False)
    image.pack()
    mat=shading.cel('Generated mail material with geometry-controlled shading',.85,.30)
    nodes=mat.node_tree.nodes;links=mat.node_tree.links
    coordinates=nodes.new('ShaderNodeNewGeometry')
    scale=nodes.new('ShaderNodeVectorMath');scale.operation='SCALE'
    # One world-space repeat on every panel; no per-triangle UV stretching.
    tile_world=(1254/55)*4.2/330
    scale.inputs['Scale'].default_value=1/tile_world
    links.new(coordinates.outputs['Position'],scale.inputs[0])
    texture=nodes.new('ShaderNodeTexImage');texture.image=image
    texture.projection='BOX';texture.projection_blend=.12;texture.extension='REPEAT'
    texture.interpolation='Linear';links.new(scale.outputs['Vector'],texture.inputs['Vector'])
    ramp=next(n for n in nodes if n.type=='VALTORGB')
    mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
    links.new(texture.outputs['Color'],mix.inputs[1]);links.new(ramp.outputs['Color'],mix.inputs[2])
    emit=next(n for n in nodes if n.type=='EMISSION');links.new(mix.outputs[0],emit.inputs['Color'])
    clay=shading.cel('Same fitted surface without texture',.72,.28)
    cloth.data.materials[0]=mat;edge.data.materials[0]=shading.emission('Garment rim black',.002)
    cloth.hide_render=edge.hide_render=False
    hold=bpy.data.materials.new('Source sprite depth only');hold.use_nodes=True
    n=hold.node_tree.nodes;n.clear();h=n.new('ShaderNodeHoldout');o=n.new('ShaderNodeOutputMaterial');hold.node_tree.links.new(h.outputs[0],o.inputs['Surface'])
    transparent=bpy.data.materials.new('Source legs own foreground');transparent.use_nodes=True
    n=transparent.node_tree.nodes;n.clear();h=n.new('ShaderNodeBsdfTransparent');o=n.new('ShaderNodeOutputMaterial');transparent.node_tree.links.new(h.outputs[0],o.inputs['Surface'])
    neutral,wool=body.data.materials[:2];body.data.materials[0]=body.data.materials[1]=hold
    body.data.materials.append(transparent);clear_index=len(body.data.materials)-1
    lower=[p.index for p in body.data.polygons if p.material_index==1]
    assert len(lower)==4800
    legs=lower[800:4000]
    for index in legs:body.data.polygons[index].material_index=clear_index
    body.hide_render=False
    # Dense ring meshes are absent, so native garment silhouette rendering stays
    # bounded and does not outline individual links.
    scene.render.use_freestyle=True
    for line in scene.view_layers[0].freestyle_settings.linesets:
        line.select_crease=False;line.linestyle.color=(.002,.002,.002)
        line.linestyle.thickness=3.5 if 'silhouette' in line.name.lower() else 1.6
    renders={}
    for key in KEYS:
        old.activate([body,cloth,edge],key)
        dest=OUT/key;dest.mkdir(exist_ok=True);renders[key]={}
        for face in ['south','east','north']:
            scene.camera=bpy.data.objects['CAMERA_'+face];renders[key][face]={}
            for mode,material in [('mail-full',mat),('mail-visible',mat),('clay-visible',clay)]:
                body.hide_render=mode=='mail-full'
                cloth.data.materials[0]=material
                path=dest/f'{mode}-{face}.png';scene.render.filepath=str(path)
                bpy.ops.render.render(write_still=True);renders[key][face][mode]=ref(path)
        print('MAPPED_MAIL_FIT',key,flush=True)
    old.activate([body,cloth,edge],KEYS[0]);body.hide_render=False
    cloth.data.materials[0]=mat;body.data.materials[0]=neutral;body.data.materials[1]=wool
    for index in legs:body.data.polygons[index].material_index=1
    for name in names:assert old.checksum(bpy.data.objects[name])==before[name]
    path=OUT/'fitted-mail-with-generated-material.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(path));bpy.ops.wm.open_mainfile(filepath=str(path))
    for name in names:assert old.checksum(bpy.data.objects[name])==before[name]
    record=dict(scope='Isolated material generation applied to the existing fitted garment',variants=KEYS,source_scene=ref(SRC/'sheeptaur-reference-and-mail.blend'),blend=ref(path),script=ref(Path(__file__)),texture=ref(TEXTURE),renders=renders,source_body_and_garment_vertices_unchanged=before,removed_decorative_link_overlays=removed,projection=dict(mode='World-space box projection',blend=.12,tile_world=tile_world,reference_pixel_pitch=55,world_repeat_shared=True),native_acceptance=False,status='Original-body composition review pending for all three target fits; no native acceptance')
    (OUT/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
    print('MATERIAL_TRIAL_SAVED',json.dumps(dict(unchanged_geometry=True,renders=len(renders)*9)),flush=True)

if __name__=='__main__':main()
