"""Four source-bound tunics on saved human fit proxies. Blender only."""
from pathlib import Path
import hashlib,json,math
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'art/pilot/limbless-v1';PPW=330
FACES={'south':(0,-6),'east':(-6,0),'north':(0,6)}
def ref(p):return dict(path=p.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def cel(name,light,shadow):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;n.clear();l=m.node_tree.links;geo=n.new('ShaderNodeNewGeometry');dot=n.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';dot.inputs[1].default_value=(-.4,-.65,.7)
 ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.interpolation='CONSTANT';ramp.color_ramp.elements[0].position=-.15;ramp.color_ramp.elements[0].color=(shadow,shadow,shadow,1);ramp.color_ramp.elements[1].position=.15;ramp.color_ramp.elements[1].color=(light,light,light,1)
 emit=n.new('ShaderNodeEmission');out=n.new('ShaderNodeOutputMaterial');l.new(geo.outputs['Normal'],dot.inputs[0]);l.new(dot.outputs['Value'],ramp.inputs[0]);l.new(ramp.outputs['Color'],emit.inputs['Color']);l.new(emit.outputs[0],out.inputs['Surface']);return m
def emission(name,value):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;n.clear();emit=n.new('ShaderNodeEmission');emit.inputs['Color'].default_value=(value,value,value,1);out=n.new('ShaderNodeOutputMaterial');m.node_tree.links.new(emit.outputs[0],out.inputs['Surface']);return m
def loft(name,rings,material,garment=False,clearance_pixels=7):
 verts=[];radial=64;lower=[r for r in rings if 515<=r['row']<=640];hang_x=max((r['radius_x'] for r in lower),default=0);hang_y=max((r['radius_y'] for r in lower),default=0)
 for r in rings:
  rx,ry=r['radius_x'],r['radius_y'];clearance=clearance_pixels/PPW if garment else 0
  if garment and r['row']>=515:rx=max(rx,hang_x*.94);ry=max(ry,hang_y*.94)
  for j in range(radial):
   t=2*math.pi*j/radial;fold=.004*math.cos(10*t) if garment and r['row']>440 else 0
   verts.append((r['center_x']+(rx+clearance+fold)*math.cos(t),r['center_y']+(ry+clearance+fold)*math.sin(t),r['z']))
 faces=[(i*radial+j,i*radial+(j+1)%radial,(i+1)*radial+(j+1)%radial,(i+1)*radial+j) for i in range(len(rings)-1) for j in range(radial)]
 if not garment:faces+=[tuple(reversed(range(radial))),tuple((len(rings)-1)*radial+j for j in range(radial))]
 faces=[tuple(reversed(face)) for face in faces] # Rings descend; reverse to outward normals.
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.materials.append(material);mesh.update();obj=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(obj)
 for p in mesh.polygons:p.use_smooth=True
 if garment:
  shell=obj.modifiers.new('Complete thin cloth shell','SOLIDIFY');shell.thickness=.009;shell.offset=0
 obj['role']='primary';obj['contains_body_or_hand_pixels']=False;return obj
def cord(name,points,material,radius=.009,cyclic=False):
 curve=bpy.data.curves.new(name,'CURVE');curve.dimensions='3D';curve.resolution_u=16;curve.bevel_depth=radius;curve.bevel_resolution=3;curve.use_fill_caps=True;spline=curve.splines.new('BEZIER');spline.bezier_points.add(len(points)-1)
 for bp,p in zip(spline.bezier_points,points):bp.co=p;bp.handle_left_type=bp.handle_right_type='AUTO'
 spline.use_cyclic_u=cyclic;curve.materials.append(material);obj=bpy.data.objects.new(name,curve);bpy.context.scene.collection.objects.link(obj);obj['role']='detail';obj['contains_body_or_hand_pixels']=False;return obj
def ellipse(row,extra=0):return [(row['center_x']+(row['radius_x']+extra)*math.cos(t),row['center_y']+(row['radius_y']+extra)*math.sin(t),row['z']) for t in [2*math.pi*j/32 for j in range(32)]]
def cameras(scene):
 z=(660-384)/PPW
 for face,(x,y) in FACES.items():
  d=bpy.data.cameras.new(face);d.type='ORTHO';d.ortho_scale=768/PPW;o=bpy.data.objects.new('CAMERA_'+face,d);scene.collection.objects.link(o);o.location=(x,y,z);o.rotation_euler=(Vector((0,0,z))-o.location).to_track_quat('-Z','Y').to_euler()
def main():
 results=[]
 for row in json.loads((BASE/'fit-proxies/human-control-index-v1.json').read_text()):
  p=ROOT/row['path'];c=json.loads(p.read_text());assert ref(p)==row
  bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0;scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=8;scene.cycles.use_denoising=False;scene.render.threads_mode='FIXED';scene.render.threads=4
  scene.render.resolution_x=512;scene.render.resolution_y=768;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.render.film_transparent=True;scene.view_settings.view_transform='Standard';scene.view_settings.look='None'
  material=cel('Neutral coarse flax',.93,.55);detail=cel('Hemp rope and cloth hem',.75,.4);proxy_material=cel('Private fitting aid',.85,.5);white=emission('Primary mask coverage',1);black=emission('Other material zero',0)
  holdout=bpy.data.materials.new('Body proxy depth only');holdout.use_nodes=True;n=holdout.node_tree.nodes;n.clear();h=n.new('ShaderNodeHoldout');o=n.new('ShaderNodeOutputMaterial');holdout.node_tree.links.new(h.outputs[0],o.inputs['Surface'])
  proxies=[loft('FIT_PROXY_BODY',c['body_rings'],proxy_material),loft('FIT_PROXY_HEAD',c['head_rings'],proxy_material)];cameras(scene)
  scene.render.use_freestyle=True;fs=scene.view_layers[0].freestyle_settings
  for line in list(fs.linesets):fs.linesets.remove(line)
  line=fs.linesets.new('Source-like dark contours');line.select_crease=False;line.select_border=line.select_silhouette=line.select_contour=True;line.linestyle.color=(.008,.008,.008);line.linestyle.thickness=6
  proxyfolder=BASE/'fit-proxies'/c['variant'];proxyviews={}
  for face in FACES:
   scene.camera=bpy.data.objects['CAMERA_'+face];path=proxyfolder/('proxy-'+face+'.png');scene.render.filepath=str(path);bpy.ops.render.render(write_still=True);proxyviews[face]=ref(path)
  proxyblend=proxyfolder/'body-proxy.blend';bpy.ops.wm.save_as_mainfile(filepath=str(proxyblend));(proxyfolder/'model.json').write_text(json.dumps(dict(controls=ref(p),body_model=c['body_model'],blend=ref(proxyblend),script=ref(Path(__file__)),views=proxyviews,contains_production_body_pixels=False),indent=2)+'\n',encoding='utf8')
  for obj in proxies:obj.hide_render=True
  rings=c['garment_rings'];clearance=c['garment_clearance_pixels'];garment=loft('Complete source-bound woven tunic',rings,material,True,clearance);items=[garment]
  waist=dict(next(r for r in rings if r['row']>=515));lower=[r for r in rings if r['row']>=515];waist['radius_x']=max(waist['radius_x'],max(r['radius_x'] for r in lower)*.94);waist['radius_y']=max(waist['radius_y'],max(r['radius_y'] for r in lower)*.94)
  beltpoints=ellipse(waist,(clearance+4.5)/PPW);items.append(cord('Watervine hemp waist rope',beltpoints,detail,.009,True));front_y=waist['center_y']-waist['radius_y']-(clearance+5)/PPW
  items.append(cord('Short front knot tail',[(-.012,front_y,waist['z']),(.015,front_y-.008,waist['z']-.055),(-.008,front_y,waist['z']-.11)],detail,.009))
  # Collar and hem rims remain complete continuous curves, not cut bitmap corners.
  items.append(cord('Closed neckline rim',ellipse(rings[0],(clearance+3)/PPW),detail,.009,True));hem=dict(rings[-1]);lower=[r for r in rings if r['row']>=515];hem['radius_x']=max(hem['radius_x'],max(r['radius_x'] for r in lower)*.94);hem['radius_y']=max(hem['radius_y'],max(r['radius_y'] for r in lower)*.94);items.append(cord('Cloth lower hem rim',ellipse(hem,(clearance+3)/PPW),detail,.009,True))
  out=BASE/'equipment/woven-tunic'/c['variant']/'blender-v1';out.mkdir(parents=True,exist_ok=True)
  fit=c['tunic_fit_contract']
  controls=dict(item='woven-tunic',variant=c['variant'],body_model=c['body_model'],fit_proxy=ref(proxyfolder/'model.json'),source_packet=ref(BASE/'equipment/woven-tunic/source-packet.json'),fit_contract=fit,world_pixels=PPW,canvas=[512,768],contact=[256,660],neck=[256,330],cloth_clearance=clearance/PPW,hem_row=666,waist_row=waist['row'],full_item_preserved=True,body_unchanged=True,generated_style='Direct Blender cel render; ImageGen not used because deterministic shape/ink retained.',native_acceptance=False)
  (out/'controls.json').write_text(json.dumps(controls,indent=2)+'\n',encoding='utf8');renders=[]
  originals={obj.name:obj.data.materials[0] for obj in items}
  for face in FACES:
   scene.camera=bpy.data.objects['CAMERA_'+face];r=dict(facing=face)
   for role in ['image','primary','detail','visible']:
    semantic=role in ['primary','detail'];scene.view_settings.view_transform='Raw' if semantic else 'Standard';scene.render.dither_intensity=0 if semantic else 1.;scene.render.use_freestyle=role=='image'
    for obj in items:obj.data.materials[0]=white if semantic and obj['role']==role else (black if semantic else originals[obj.name])
    for obj in proxies:obj.hide_render=role!='visible';obj.data.materials[0]=holdout if role=='visible' else proxy_material
    path=out/((face+'.png') if role=='image' else f'{role}-{face}.png');scene.render.filepath=str(path);bpy.ops.render.render(write_still=True);r[role]=ref(path)
   renders.append(r)
  for obj in items:obj.data.materials[0]=originals[obj.name]
  for obj in proxies:obj.hide_render=True;obj.data.materials[0]=proxy_material
  scene.render.use_freestyle=True;scene.view_settings.view_transform='Standard';scene.camera=bpy.data.objects['CAMERA_south'];blend=out/'woven-tunic.blend';bpy.ops.wm.save_as_mainfile(filepath=str(blend))
  receipt=dict(item='woven-tunic',variant=c['variant'],blend=ref(blend),controls=ref(out/'controls.json'),script=ref(Path(__file__)),fit_proxy=ref(proxyfolder/'model.json'),renders=renders,world_pixels=PPW,body_unchanged=True,native_acceptance=False,review='Candidate; actual source/coverage/body fit review required')
  (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8');results.append(ref(out/'receipt.json'));print('HUMAN_TUNIC_CANDIDATE',c['variant'],flush=True)
 (BASE/'equipment/woven-tunic/model-index-v1.json').write_text(json.dumps(results,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':main()
