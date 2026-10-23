"""Offline authoring proofs of the inspected RimWorld equipment state contract.

Retains the editable 3D items and their locked canonical renders. PhotoCraft
applies the same flat equipment-plane transforms used by RimWorld, separately
placing original body and actor-owned palms. This does not wire a game renderer.
"""
from pathlib import Path
import json,math,hashlib,xml.etree.ElementTree as ET
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'local/limbless-pilot-v1/equipment/rimworld-weapon-states-v1'
TMP=Path('D:/Temp/rimqud-stage1-review-fixes-20261023/weapon-states')
FACES=('south','east','north','west');STATES=('rest','drafted-carry','active-aim')
ANGLES=dict(north=0,east=90,south=180,west=270)
OFFSETS=dict(north=(0,-.11),east=(.22,-.22),south=(0,-.22),west=(-.22,-.22))
MOD=Path('D:/Steam/steamapps/workshop/content/294100/2475965842/1.6/Defs/HandPositions')
def read(p):return json.loads(p.read_text())
def ref(p):return dict(path=p.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def s(method,**params):return dict(method=method,params=params)
def cmd(command,**params):return dict(command=command,params=params)
def vector(text):return list(map(float,text.strip('() ').split(',')))
def native_grips(name):
    for file in ['Core.xml','Royalty.xml']:
        for li in ET.parse(MOD/file).getroot().iter('li'):
            target=li.find('ThingTargets')
            if target is not None and name in [x.text for x in target]:
                return dict(main=vector(li.findtext('MainHand')),support=vector(li.findtext('SecHand')) if li.findtext('SecHand') else None,source=str(MOD/file),sha256=hashlib.sha256((MOD/file).read_bytes()).hexdigest())
    raise ValueError(name)
def rotation(aim,offset):
    flipped=200<aim<340
    return aim-90-180-offset if flipped else aim-90+offset,flipped
def affine(degrees,scale,flipped,pivot,target):
    t=math.radians(degrees);a=math.cos(t)*scale*(-1 if flipped else 1);b=math.sin(t)*scale*(-1 if flipped else 1);c=-math.sin(t)*scale;d=math.cos(t)*scale
    return [a,b,c,d,target[0]-a*pivot[0]-c*pivot[1],target[1]-b*pivot[0]-d*pivot[1]]
def point(m,p):return [m[0]*p[0]+m[2]*p[1]+m[4],m[1]*p[0]+m[3]*p[1]+m[5]]
def place(path,name,matrix=None,size=None):
    w,h=size or Image.open(path).size
    steps=[s('doc.place',path=str(path),fit=False,center=[w/2,h/2]),cmd('layer.setProps',name=name)]
    if matrix is not None:steps.append(cmd('edit.transform',matrix=matrix,interpolation='bicubic'))
    return steps

def main():
    BASE.mkdir(parents=True,exist_ok=True);TMP.mkdir(parents=True,exist_ok=True)
    bodies={b['key']:b for b in read(ROOT/'local/limbless-pilot-v1/equipment/current-fits-v1/bodies.json')}
    hands=read(ROOT/'art/pilot/limbless-v1/hands/floating-palm-v1/model.json')
    cache=read(ROOT/'art/pilot/limbless-v1/weapons/model-cache-v4.json')+read(ROOT/'art/pilot/limbless-v1/weapons/model-cache-two-hand-v1.json')
    refs=ROOT/'local/limbless-pilot-v1/sources/references/rimworld-weapon-pose'
    analogues={'vibro-blade':('Longsword','MeleeWeapon_LongSword'),'iron-vinereaper':('Longsword','MeleeWeapon_LongSword'),'shillelagh':('Club','MeleeWeapon_Club'),'steel-war-hammer-two-handed':('Warhammer','MeleeWeapon_Warhammer')}
    contracts={}
    for row in cache:
        item=row['item'];r=read(ROOT/row['receipt']['path']);canonical=next(v for v in r['renders'] if v['pose']=='source' and v['facing']=='south')
        name,defname=analogues[item];grips=native_grips(defname)
        # The canonical mesh shaft is45deg in the XZ plane. The source camera's
        # .12/6 elevation changes its projected angle very slightly.
        axis=math.degrees(math.atan2(math.sin(math.pi/4),math.cos(math.pi/4)*math.cos(math.atan(.12/6))))
        offset=-65+90-axis
        c=dict(item=item,source_model=row,canonical_render=canonical,world_pixels=r['world_pixels'],primary_grip=canonical['primary_grip_projected'],support_grip=canonical.get('secondary_grip_projected'),hand_count=2 if 'secondary_grip_projected' in canonical else 1,
               rimworld_reference=dict(def_name=defname,texture=ref(refs/(name+'.png')),source_axis_from_north_degrees=90,equipped_angle_offset=-65,grips=grips),
               source_axis_from_north_degrees=axis,equipped_angle_offset=offset,calibration='Native horizontal reference axis90 and native offset-65, adjusted only by the actual Qud canonical source-axis difference. Authored Qud offset is not a copied vanilla def.',
               state_contract=dict(rest='Weapon and weapon palms absent unless native job/duty/lord/component forces carry; carrying another thing suppresses open carry.',drafted_carry='Native143deg N/E/S,217deg W with per-facing EqLoc and life-stage factor; distinct from active aim.',active_aim='Target angle or native verb override, radial.4+equippedDistanceOffset, native mesh flip/item offset and recoil. Example cardinal targets; continuously parameterized, not one fixed combat pose.'),
               source_geometry_unchanged=True,source_shape_owner='Existing editable Blender model and locked source-camera render. Native flat-plane pose transform is separate from structural cardinal model views.',native_runtime_verified=False)
        contracts[item]=c
    requests=[];records=[];staged={}
    def stage(p):
        p=Path(p);key=str(p)
        if key not in staged:
            q=TMP/'inputs'/(hashlib.sha256(key.encode()).hexdigest()[:12]+'-'+p.name);q.parent.mkdir(exist_ok=True)
            requests.append(dict(id='stage-'+str(len(staged)),**s('workflow.stage',source=str(p),destination=str(q))));staged[key]=q
        return staged[key]
    jobs=[(k,'iron-vinereaper') for k in ['human-male-thin','human-male-standard','human-female-standard','human-female-stocky']]+[(k,'shillelagh') for k in ['dromad-male-standard','dromad-male-fat']]+[(k,'vibro-blade') for k in ['sheeptaur-female-standard','sheeptaur-female-fat']]+[('human-male-standard','steel-war-hammer-two-handed')]
    for key,item in jobs:
        b=bodies[key];c=contracts[item];dest=BASE/key/item;dest.mkdir(parents=True,exist_ok=True);tmp=TMP/key/item;tmp.mkdir(parents=True,exist_ok=True)
        weapon=stage(ROOT/c['canonical_render']['image']['path']);ws=330/c['world_pixels'];hp={f:stage(ROOT/hands['views'][f]['path']) for f in FACES[:3]};hs=330/hands['world_pixels'];frames=[]
        for state in STATES:
            steps=[]
            for f in FACES:
                sf='east' if f=='west' else f;source=ROOT/b['views'][sf]['body']['path'];bp=stage(source);im=Image.open(source).convert('RGBA');w,h=im.size;ox=(1280-w)/2;oy=128
                # Source-based human trunk origin for quadrupeds, same body-local
                # vertical origin as the existing adult authoring coordinate frame.
                cx=w/2
                if b['family']=='sheeptaur' and sf=='east':
                    xs=np.flatnonzero(np.array(im)[:,:,3][400]>128);cx=float((xs[0]+xs[-1])/2)
                if f=='west':cx=w-cx
                origin=[ox+cx,oy+495];bodymatrix=[-1,0,0,1,ox+w,oy] if f=='west' else [1,0,0,1,ox,oy]
                body=place(bp,'Original unchanged restored body',bodymatrix,[w,h]);gear=[];grip_positions=[];metadata={}
                if state!='rest':
                    aim=(217 if f=='west' else 143) if state=='drafted-carry' else ANGLES[f]
                    dx,dz=OFFSETS[f] if state=='drafted-carry' else (.4*math.sin(math.radians(aim)),.4*math.cos(math.radians(aim)))
                    center=[origin[0]+dx*330,origin[1]-dz*330]
                    native_angle,flip=rotation(aim,-65);main=c['rimworld_reference']['grips']['main'];n=affine(native_angle,330,flip,[0,0],center);primary=point(n,[main[0],-main[2]])
                    angle,flip=rotation(aim,c['equipped_angle_offset']);matrix=affine(angle,ws,flip,c['primary_grip'],primary)
                    gear=place(weapon,'Complete source-bound item; native state transform',matrix,Image.open(ROOT/c['canonical_render']['image']['path']).size)
                    grip_positions=[primary]
                    if c['support_grip'] is not None:grip_positions.append(point(matrix,c['support_grip']))
                    for i,g in enumerate(grip_positions):gear+=place(hp[sf],('Primary' if i==0 else 'Supporting')+' palm; independent actor tint',affine(0,hs,f=='west',hands['grip_pivot'],g),Image.open(ROOT/hands['views'][sf]['path']).size)
                    metadata=dict(aim_input_degrees=aim,flipped=flip,native_reference_rotation=native_angle,source_rotation=angle,item_matrix=matrix,main_grip=primary,support_grips=grip_positions[1:],reference_quad_origin=center)
                steps += [s('doc.new',width=1280,height=1280,background='transparent',name=key+' '+item+' '+state+' '+f)]+(body+gear if f in ['south','east'] else gear+body)
                name=state+'-'+f;steps += [s('doc.save',path=str(tmp/(name+'.psd'))),s('doc.save',path=str(tmp/(name+'.png'))),s('doc.close'),s('doc.open',path=str(tmp/(name+'.psd'))),s('doc.save',path=str(tmp/('reopened-'+name+'.png'))),s('doc.close')]
                frames.append(dict(state=state,facing=f,body=b['views'][sf]['body'],actor_origin=origin,hand_count=len(grip_positions),weapon_visible=state!='rest',depth='near' if f in ['south','east'] else 'far',**metadata))
            requests.append(dict(id=key+'-'+item+'-'+state,method='batch',params=dict(steps=steps,stopOnError=True)))
        steps=[s('doc.new',width=5120,height=3840,background='transparent',name=key+' '+item+' native state proofs')]
        for row,state in enumerate(STATES):
            for col,f in enumerate(FACES):steps.append(s('doc.place',path=str(tmp/(state+'-'+f+'.png')),fit=False,center=[640+col*1280,640+row*1280]))
        steps += [cmd('image.imageSize',width=2560,height=1920,resample='lanczos'),s('doc.save',path=str(tmp/'state-views.png')),s('doc.render',path=str(tmp/'small-states.png'),maxSide=800),s('doc.close')]
        requests.append(dict(id=key+'-'+item+'-sheet',method='batch',params=dict(steps=steps,stopOnError=True)))
        for name in [state+'-'+f+'.'+ext for state in STATES for f in FACES for ext in ['png','psd']]+['reopened-'+state+'-'+f+'.png' for state in STATES for f in FACES]+['state-views.png','small-states.png']:
            requests.append(dict(id='deliver-'+str(len(requests)),**s('workflow.deliver',source=str(tmp/name),destination=str(dest/name))))
        record=dict(variant=key,item=item,contract=c,frames=frames,body_unchanged=True,model_geometry_unchanged=True,native_runtime_verified=False,approval='PENDING');(dest/'controls.json').write_text(json.dumps(record,indent=2)+'\n');records.append(record)
    (BASE/'source-state-contracts.json').write_text(json.dumps(contracts,indent=2)+'\n');(BASE/'recipient-index.json').write_text(json.dumps(records,indent=2)+'\n')
    requests += [dict(id='state-documents',method='session.list',params={}),dict(id='state-jobs',method='jobs.list',params={}),dict(id='state-end',method='workflow.end',params={})]
    (BASE/'native-recipe.json').write_text(json.dumps(requests,indent=2)+'\n')
    print('\n'.join(json.dumps(r,separators=(',',':')) for r in requests))
if __name__=='__main__':main()
