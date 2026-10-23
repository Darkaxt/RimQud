"""Native PhotoCraft pose proofs for current restored, headless donors."""
from pathlib import Path
import json, hashlib
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'local/limbless-pilot-v1/equipment/current-weapon-fits-v2'
TMP=Path('D:/Temp/rimqud-stage1-material-fits-20261023/current-weapons')
FACES=('south','east','north','west')
def read(p): return json.loads(p.read_text())
def ref(p): return dict(path=p.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def s(method,**params): return dict(method=method,params=params)
def cmd(command,**params): return dict(command=command,params=params)
def main():
    OUT.mkdir(exist_ok=True)
    hands=read(ROOT/'art/pilot/limbless-v1/hands/floating-palm-v1/model.json')
    cache=read(ROOT/'art/pilot/limbless-v1/weapons/model-cache-v4.json')+read(ROOT/'art/pilot/limbless-v1/weapons/model-cache-two-hand-v1.json')
    jobs=[]
    for key in ('human-male-standard','human-male-thin','human-female-standard','human-female-stocky','dromad-male-standard','dromad-male-fat'):
        item='shillelagh' if key.startswith('dromad') else 'iron-vinereaper'
        jobs.append((key,item))
    jobs.append(('human-male-standard','steel-war-hammer-two-handed'))
    for key,item in jobs:
        dest=OUT/key/item; dest.mkdir(parents=True,exist_ok=True)
        tmp=TMP/key/item; tmp.mkdir(parents=True,exist_ok=True)
        r=read(ROOT/next(e for e in cache if e['item']==item)['receipt']['path'])
        scale=330/r['world_pixels']; hs=330/hands['world_pixels']
        bodyfolder=ROOT/('local/limbless-pilot-v1/bodies/dromad/male/'+key.split('-')[-1] if key.startswith('dromad') else 'local/limbless-pilot-v1/bodies/human-fixtures/'+key)
        requests=[]; staged={}; frames=[]
        def stage(p,label):
            if label not in staged:
                staged[label]=tmp/(label+'.png')
                requests.append(dict(id=key+'-'+item+'-stage-'+label,**s('workflow.stage',source=str(p),destination=str(staged[label]))))
            return staged[label]
        def place(p, name, matrix=None, size=None):
            w,h=size or Image.open(p).size
            steps=[s('doc.place',path=str(p),fit=False,center=[w/2,h/2]),cmd('layer.setProps',name=name)]
            if matrix is not None: steps.append(cmd('edit.transform',matrix=matrix,interpolation='bicubic'))
            return steps
        bodypaths={f:stage(bodyfolder/('body-'+f+'.png'),'body-'+f) for f in FACES[:3]}
        hp={f:stage(ROOT/hands['views'][f]['path'],'palm-'+f) for f in FACES[:3]}
        wp={(pose,f):stage(ROOT/next(x for x in r['renders'] if x['pose']==pose and x['facing']==f)['image']['path'],pose+'-'+f+'-weapon') for pose in ('idle','combat') for f in FACES[:3]}
        for pose in ('idle','combat'):
            steps=[]
            for face in FACES:
                sf='east' if face=='west' else face
                original=bodyfolder/('body-'+sf+'.png'); body=Image.open(original).convert('RGBA')
                width,height=body.size; ox=(1024-width)/2; oy=128
                y=540-(35 if pose=='combat' else 0)-(55 if item=='steel-war-hammer-two-handed' and pose=='combat' else 0)
                alpha=np.array(body)[:,:,3]; xs=np.flatnonzero(alpha[y]>128)
                if face=='west': xs=width-1-xs
                left,right=int(xs.min()),int(xs.max())
                x=left-6 if face=='south' else right+6 if face=='north' else right+(24 if pose=='combat' else 12) if face=='east' else left-(24 if pose=='combat' else 12)
                grip=[x+ox,y+oy]; render=next(z for z in r['renders'] if z['pose']==pose and z['facing']==sf)
                iw,ih=Image.open(ROOT/render['image']['path']).size
                sign=-1 if face=='west' else 1
                pivot=render['primary_grip_projected']; tx=grip[0]-sign*scale*pivot[0]; ty=grip[1]-scale*pivot[1]
                gear=place(wp[pose,sf],'Complete intact '+item,[sign*scale,0,0,scale,tx,ty],[iw,ih])
                palmpivot=hands['grip_pivot']; palm=[grip]
                if 'secondary_grip_projected' in render:
                    sp=render['secondary_grip_projected']; palm.append([tx+sign*scale*sp[0],ty+scale*sp[1]])
                for n,g in enumerate(palm):
                    gear+=place(hp[sf],f'Independent {"primary" if n==0 else "support"} hand; actor skin tint',[sign*hs,0,0,hs,g[0]-sign*hs*palmpivot[0],g[1]-hs*palmpivot[1]],Image.open(ROOT/hands['views'][sf]['path']).size)
                torso=place(bodypaths[sf],'Original restored headless body',[-1,0,0,1,ox+width,oy] if face=='west' else [1,0,0,1,ox,oy],[width,height])
                steps += [s('doc.new',width=1024,height=1024,background='transparent',name=f'{key} {item} {pose} {face}')]+(torso+gear if face in ('south','east') else gear+torso)
                prefix=pose+'-'+face
                steps += [s('doc.save',path=str(tmp/(prefix+'.psd'))),s('doc.save',path=str(tmp/(prefix+'.png'))),s('doc.close'),s('doc.open',path=str(tmp/(prefix+'.psd'))),s('doc.save',path=str(tmp/('reopened-'+prefix+'.png'))),s('doc.close')]
                bb=Image.open(ROOT/render['image']['path']).getbbox()
                bounds=[min(tx+sign*scale*bb[0],tx+sign*scale*bb[2]),ty+scale*bb[1],max(tx+sign*scale*bb[0],tx+sign*scale*bb[2]),ty+scale*bb[3]]
                assert min(bounds[:2])>=0 and bounds[2]<=1024 and bounds[3]<=796,(key,item,pose,face,bounds)
                frames.append(dict(pose=pose,facing=face,body=ref(original),source_view=sf,west_mirror=face=='west',grip=grip,support=palm[1:] or None,world_scale=scale,full_item_bounds=bounds,source_render=render['image'],hand_count=len(palm),depth='near' if face in ('south','east') else 'far'))
            requests.append(dict(id=f'current-{key}-{item}-{pose}',method='batch',params=dict(steps=steps,stopOnError=True)))
        steps=[]
        # Fixed full-frame placement: same crop for every pose; no individual resizing.
        for pose in ('idle','combat'):
            for face in FACES:
                steps += [s('doc.open',path=str(tmp/(pose+'-'+face+'.png'))),cmd('image.crop',x=128,y=350,width=896,height=460),s('doc.save',path=str(tmp/('crop-'+pose+'-'+face+'.png'))),s('doc.close')]
        steps += [s('doc.new',width=3584,height=920,background='transparent',name=key+' '+item+' current poses')]
        for row,pose in enumerate(('idle','combat')):
            for col,face in enumerate(FACES): steps += [s('doc.place',path=str(tmp/('crop-'+pose+'-'+face+'.png')),fit=False,center=[448+col*896,230+row*460])]
        steps += [cmd('image.imageSize',width=1792,height=460,resample='lanczos'),s('doc.save',path=str(tmp/'pose-views.png')),s('doc.render',path=str(tmp/'small-poses.png'),maxSide=640),s('doc.close')]
        requests.append(dict(id=f'current-{key}-{item}-sheet',method='batch',params=dict(steps=steps,stopOnError=True)))
        for name in [p+'-'+f+'.'+e for p in ('idle','combat') for f in FACES for e in ('png','psd')]+['pose-views.png','small-poses.png']:
            requests.append(dict(id=key+'-'+item+'-deliver-'+name,**s('workflow.deliver',source=str(tmp/name),destination=str(dest/name))))
        (dest/'native-recipe.json').write_text(json.dumps(requests,indent=2)+'\n')
        (dest/'controls.json').write_text(json.dumps(dict(variant=key,item=item,frames=frames,body_unmodified=True,preview_has_head=False,native_acceptance=False),indent=2)+'\n')
    print('Prepared current body pose review:',jobs)
if __name__=='__main__': main()
