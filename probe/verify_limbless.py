"""Verify the completed native appearance workflow and its delivered evidence."""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from PIL import Image, ImageFilter

ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser();ap.add_argument('run',type=Path);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();r=a.run
    result=read(r/'limbless-result.json');frames=read(r/'gameplay-frames.json');checks=read(r/'limbless-checks.json');data=read(r/'limbless-runtime.json')
    assert read(r/'gameplay-finished.json')['exitCode']==0
    for k in ['nativeMovement','nativeEquip','multiSlotDeduplicated','nativeTargetStates','nativeSaveLoad','nativeZoneRevisit']:assert result[k] is True,k
    preservation=read(r/'preservation.json');assert preservation['preferences_restored'] and not preservation['changed_save_or_settings_files']
    assert all(digest(ROOT/p)==v['sha256'] for p,v in data['images'].items())
    # Regression: adding a thin new stroke must not leave the old enlarged rim.
    # The source donor silhouettes span roughly3-7 authored pixels at sampled
    # upper-torso edges. Allow one pixel for aliasing; measure derived RGB/alpha through its transform.
    head_ink=[]
    for sex,h in data['heads'].items():
        for face,v in h['views'].items():
            rgba=np.array(Image.open(ROOT/v['image']).convert('RGBA'))
            ys,xs=np.nonzero(rgba[:,:,3]>128);y=int((ys.min()+ys.max())/2)
            x=int(np.flatnonzero(rgba[y,:,3]>128)[0]);end=x
            while end<rgba.shape[1] and rgba[y,end,3]>128 and rgba[y,end,:3].max()<40:end+=1
            width=(end-x)*abs(v['matrix'][0])
            assert 1<width<=8,('Head rim outside donor ink range',sex,face,width)
            head_ink.append({'sex':sex,'facing':face,'projected_black_run_body_pixels':width})
    attachments=[]
    for key,b in data['bodies'].items():
        for face,v in b['views'].items():
            body=np.array(Image.open(ROOT/v['image']).getchannel('A'))
            head=data['heads'][b['sex']]['views'][face]
            alpha=np.array(Image.open(ROOT/head['image']).getchannel('A'))
            m=head['matrix'];hx,hy=head['pivot'];nx,ny=v['head_attachment']['lower_edge']
            yy,xx=np.nonzero(body>128);cap=yy<yy.min()+6;xx=xx[cap];yy=yy[cap]
            sx=np.rint((xx-m[4]-nx+hx)/m[0]).astype(int)
            sy=np.rint((yy-m[5]-ny+hy)/m[3]).astype(int)
            valid=(sx>=0)&(sx<alpha.shape[1])&(sy>=0)&(sy<alpha.shape[0])
            covered=np.zeros(len(xx),dtype=bool);covered[valid]=alpha[sy[valid],sx[valid]]>128
            assert covered.all(),('Uncovered neck opening',key,face,float(covered.mean()))
            assert ny>v['neck_socket'][1],('Perched head',key,face)
            if 'wool_mask' in v:
                region=np.array(Image.open(ROOT/v['wool_mask']).convert('RGBA'))
                assert np.all(region[:,:,3].astype(int)<=body.astype(int)+1),('Mask escapes source alpha',key,face)
                assert (region[:,:,:3][region[:,:,3]>0]==255).all()
            attachments.append({'variant':key,'facing':face,'neck_cap_coverage':float(covered.mean()),'attachment':v['head_attachment']})
    native_sources=[]
    for p in (r/'profile/Local/Mods/RenderingTransplantProbe').glob('*.cs'):
        assert digest(p)==digest(ROOT/'probe'/p.name),p.name
        native_sources.append({'path':'probe/'+p.name,'sha256':digest(p)})
    phases={f['phase']:f for f in frames};bycheck={c['phase']:c for c in checks}
    for f in frames:
        assert f['submittedHash']==f['consumedHash'] and f['insideBufferLock']
        assert f['audioPaused'] and f['masterVolume']==0
        assert (r/Path(f['replacement']).name).is_file()
    reviewed=[]
    for f in frames:
        for c in f['cells']:
            p=c.get('limblessProof')
            if p is None:continue
            file=r/p['image'];im=Image.open(file);assert im.size==(512,512)
            box=im.getchannel('A').getbbox();assert box and min(box)>0 and box[2]<512 and box[3]<512,('Clipped proof',file,box)
            s=c['limbless'];names=[x['name'] for x in p['layers']]
            expected_scale=1 if s['player'] else data['npc_world_scale']
            assert abs(p['actorScale']-expected_scale)<1e-6,('Wrong observed actor scale',file,p['actorScale'],expected_scale)
            assert sum(x.startswith('body:') for x in names)==1 and sum(x.startswith('separate-head:') for x in names)==1
            count=sum((data['weapons'].get(i['key']) or {}).get('hand_count',0) for i in s['items']) if s['state']!='rest' else 0
            assert sum(x.startswith('palm:') for x in names)==count,(file,names,count)
            assert sum(x.startswith('weapon:') for x in names)==(1 if count else 0)
            assert not any('sandals' in x or 'boots' in x for x in names)
            if s['family']=='sheeptaur':
                report=r/p['reportImage'];assert report.is_file()
                native=np.array(im);neutral=np.array(Image.open(report));assert np.array_equal(native[:,:,3],neutral[:,:,3])
                # The report exception changes sheep wool only, not the head,
                # horns or worn equipment. Reproject its exact semantic mask.
                layer=next(l for l in p['layers'] if l['name'].startswith('body:'))
                vtx=np.array(layer['vertices'])*np.array([p['actorScale'],1,p['actorScale']])
                face={0:'north',1:'east',2:'south',3:'east'}[c['facing']]
                mask_path=data['bodies'][s['variant']]['views'][face]['wool_mask']
                alpha=Image.open(ROOT/mask_path).getchannel('A').filter(ImageFilter.MaxFilter(5))
                allowed=np.array(alpha)>0;size=p['orthographicSize'];cx,cz=p['centerLocal'];points=[]
                for pos in [vtx[1],vtx[2],vtx[0]]:points.append([256+(pos[0]-cx)/size*256,256-(pos[2]-cz)/size*256])
                points=np.array(points);basis=np.column_stack((points[1]-points[0],points[2]-points[0]))
                yy,xx=np.mgrid[:512,:512];uv=(np.stack((xx+.5,yy+.5),axis=-1)-points[0])@np.linalg.inv(basis).T
                sx=np.floor(uv[:,:,0]*allowed.shape[1]).astype(int);sy=np.floor(uv[:,:,1]*allowed.shape[0]).astype(int)
                valid=(sx>=0)&(sx<allowed.shape[1])&(sy>=0)&(sy<allowed.shape[0]);region=np.zeros((512,512),bool);region[valid]=allowed[sy[valid],sx[valid]]
                changed=np.abs(native.astype(int)-neutral.astype(int)).max(axis=2)>2
                assert changed.sum()>100 and not (changed & ~region).any(),('Report changed non-wool pixels',file,int((changed & ~region).sum()))
            reviewed.append({'path':str(file),'sha256':digest(file),'variant':s['variant'],'facing':c['facing'],'state':s['state']})
    fixtures=read(r/'limbless-variant-fixtures.json')['variants'];assert len(fixtures)==20
    assert {v['variant'] for v in fixtures}==set(data['bodies'])
    for direction,facing in [('E',1),('N',0),('W',3),('S',2)]:
        frame=phases['limbless-variants-'+direction]
        for v in fixtures:
            c=next(c for c in frame['cells'] if c['instance']==v['id']);assert c['mapped'] and c['facing']==facing and c['limbless']['variant']==v['variant'] and c['limblessProof']
    for phase,state in [('equipped-rest','rest'),('target-east','active-aim'),('incoming-combat-carry','drafted-carry'),('disengaged','rest')]:
        assert bycheck[phase]['actors'][0]['state']==state
    for phase in ['footwear-withheld','mutated-topology-fallback']:
        s=bycheck[phase]['actors'][0];c=next(c for c in phases['limbless-'+phase]['cells'] if c['instance']==s['instance']);assert s['fallback'] and not c['mapped']
    assert bycheck['inventory-only']['actors'][0]['items']==[]
    assert bycheck['player-female']['actors'][0]['sex']=='female'
    assert bycheck['player-family-change']['actors'][0]['family']=='dromad'
    for phase in ['target-N','target-W','target-S','two-handed-E','two-handed-N','two-handed-W','two-handed-S']:
        s=bycheck[phase]['actors'][0];c=next(c for c in phases['limbless-'+phase]['cells'] if c['instance']==s['instance'])
        dx,dy=s['dx'],s['dy'];expected=(1 if dx>0 else 3) if abs(dx)>=abs(dy) else (2 if dy>0 else 0)
        assert c['facing']==expected,(phase,c['facing'],expected)
    # The actual head readback remains unchanged when only the tunic tint changes.
    red=phases['limbless-item-red'];neutral=phases['limbless-item-color-restored'];ident=bycheck['item-red']['actors'][0]['instance']
    cr=next(c for c in red['cells'] if c['instance']==ident);cn=next(c for c in neutral['cells'] if c['instance']==ident);p=cr['limblessProof']
    ar=np.array(Image.open(r/p['image']));an=np.array(Image.open(r/cn['limblessProof']['image']));assert np.any(ar!=an)
    layer=next(l for l in p['layers'] if l['name'].startswith('separate-head:'));v=np.array(layer['vertices']);sex=cr['limbless']['sex'];face={0:'north',1:'east',2:'south',3:'east'}[cr['facing']]
    source=data['heads'][sex]['views'][face]['image'];w,h=data['images'][source]['size'];points=[]
    for x,y in [(0,0),(w,0),(0,h)]:
        local=v[1]+(v[2]-v[1])*(x/w)+(v[0]-v[1])*(y/h);size=p['orthographicSize'];cx,cz=p['centerLocal'];points.append([256+(local[0]-cx)/size*256,256-(local[2]-cz)/size*256])
    # Reproject actual opaque head pixels. Its rectangular bounds also contain
    # transparent corners through which the tunic legitimately changes color.
    pts=np.array(points);basis=np.column_stack((pts[1]-pts[0],pts[2]-pts[0]))
    yy,xx=np.mgrid[:512,:512];uv=(np.stack((xx+.5,yy+.5),axis=-1)-pts[0])@np.linalg.inv(basis).T
    sx=np.floor(uv[:,:,0]*w).astype(int);sy=np.floor(uv[:,:,1]*h).astype(int)
    valid=(sx>=0)&(sx<w)&(sy>=0)&(sy<h)
    core=np.array(Image.open(ROOT/source).getchannel('A').filter(ImageFilter.MinFilter(5)))>250
    mask=np.zeros((512,512),dtype=bool);mask[valid]=core[sy[valid],sx[valid]]
    assert mask.sum()>100 and np.array_equal(ar[mask],an[mask]),'Equipment tint altered opaque head pixels'
    report={'head_ink_measurements':head_ink,'status':'PASS','scope':'Actual isolated native Qud lifecycle; independent visual approval remains separate','run':str(r),'native_result':result,'verified_images':len(data['images']),'source_body_views_unchanged':sum(len(b['views']) for b in data['bodies'].values()),'variant_facing_coverage':80,'native_frame_count':len(frames),'native_sources':native_sources,'actor_proofs':reviewed,'preservation':{'normal_saves_and_settings_unchanged':True,'unity_preferences_restored':True},'native_map_camera_images':[{k:Path(f[k]).name for k in ['original','replacement']} for f in frames],'footwear':'Withheld; no supporting anatomy invented','limits':['Close-up actor cameras are explicitly separate from native map-camera screenshots.','Terrain/day-night/fog/performance acceptance belongs to Stage3.','No normal-profile installation or final pilot release is claimed.']}
    report['head_attachments']=attachments
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:report[k] for k in ['status','source_body_views_unchanged','variant_facing_coverage','native_frame_count']}))
if __name__=='__main__':main()
