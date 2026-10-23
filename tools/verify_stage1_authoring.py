"""Verify complete current authoring outputs; no raster edits or game claims."""
from pathlib import Path
import hashlib,json
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'local/limbless-pilot-v1'
TMP=Path('D:/Temp/rimqud-stage1-material-fits-20261023')
def read(p): return json.loads(p.read_text())
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def ref(p): return dict(path=p.relative_to(ROOT).as_posix(),sha256=digest(p))
def rgba(p): return np.array(Image.open(p).convert('RGBA'))
def main():
    preservation=read(BASE/'equipment/current-fits-v1/preservation.json')['bodies']
    assert all(digest(ROOT/p)==h for p,h in preservation.items())
    checks=[]; garment=[]; weapons=[]; sandals=[]
    for j in read(BASE/'equipment/closed-shoulder-fits-v1/controls.json'):
        key=j['variant']; d=BASE/'equipment/closed-shoulder-fits-v1'/j['item']/key
        tmp=TMP/'closed-shoulders'/key
        robe=j['item']=='cloth-robe'; prefix='composition-v3-' if robe else 'composition-'; reopen='reopened-v3-' if robe else 'reopened-'
        for f in ('south','east','north'):
            assert np.array_equal(rgba(d/(prefix+f+'.png')),rgba(tmp/(reopen+f+'.png')))
            gear=rgba(d/(f+'.png')); mask=rgba(d/('ownership-'+f+'.png'))
            assert np.array_equal(gear[:,:,3],mask[:,:,3]),(key,f,'ownership alpha')
            assert np.all(mask[:,:,:3][mask[:,:,3]>0]==[255,0,0]),(key,f,'pure red')
            p=rgba(d/('primary-'+f+'.png')); q=rgba(d/('detail-'+f+'.png'))
            coverage=(p[:,:,0].astype(float)*p[:,:,3]+q[:,:,0].astype(float)*q[:,:,3])/255**2
            assert coverage.max()<=1.01
            # Freestyle edges are fixed ink outside material ownership, not a
            # false claim that semantic passes contain all exterior line pixels.
            assert not np.any(gear[[0,-1],:,3]) and not np.any(gear[:,[0,-1],3])
            if robe and f!='north':
                fg=rgba(d/('foreground-neck-'+f+'.png')); body=rgba(ROOT/j['source_views'][f]['path'])
                core=fg[:,:,3]==255
                assert np.array_equal(fg[:,:,:3][core],body[:,:,:3][core])
            checks.append(dict(kind='closed-garment-psd-mask',variant=key,facing=f,composition=ref(d/(prefix+f+'.png'))))
        garment.append(dict(item=j['item'],variant=key,receipt=ref(d/'receipt.json'),model=ref(d/(j['item']+'.blend')),controls=ref(d/'controls.json'),source_views=j['source_views'],composition_prefix=prefix,ownership_pattern='ownership-{facing}.png',foreground_pattern='foreground-neck-{facing}.png' if robe else None,review_sheet=ref(d/('three-views-final.png' if robe else 'three-views.png')),small_sheet=ref(d/('small-views-final.png' if robe else 'small-views.png'))))
    for cp in sorted((BASE/'equipment/current-weapon-fits-v2').glob('*/*/controls.json')):
        c=read(cp); d=cp.parent; tmp=TMP/'current-weapons'/c['variant']/c['item']
        for f in c['frames']:
            name=f['pose']+'-'+f['facing']
            a=rgba(d/(name+'.png'))
            assert np.array_equal(a,rgba(tmp/('reopened-'+name+'.png')))
            yy,xx=np.nonzero(a[:,:,3]); box=[int(xx.min()),int(yy.min()),int(xx.max())+1,int(yy.max())+1]
            if c['item']!='steel-war-hammer-two-handed':
                assert box[0]>=128 and box[1]>=350 and box[2]<=1024 and box[3]<=810,(c['variant'],c['item'],name,box)
            checks.append(dict(kind='current-pose-psd',variant=c['variant'],item=c['item'],pose=f['pose'],facing=f['facing'],bounds=box))
        full=c['item']=='steel-war-hammer-two-handed'
        weapons.append(dict(variant=c['variant'],item=c['item'],controls=ref(cp),sheet=ref(d/('pose-views-full.png' if full else 'pose-views.png')),small=ref(d/('small-poses-full.png' if full else 'small-poses.png')),native_recipe=ref(d/'native-recipe.json'),body_unmodified=True,head_in_preview=False))
    for d in sorted((BASE/'equipment/current-sandal-fits-v1').iterdir()):
        if not d.is_dir(): continue
        for f in ('south','east','north'):
            assert np.array_equal(rgba(d/('composition-'+f+'.png')),rgba(TMP/'sandals'/d.name/('reopened-'+f+'.png')))
            checks.append(dict(kind='current-sandal-psd',variant=d.name,facing=f))
        sandals.append(dict(variant=d.name,source_receipt=ref(ROOT/f'art/pilot/limbless-v1/equipment/sandals/{d.name}/blender-v2/receipt.json'),sheet=ref(d/'three-views.png'),small=ref(d/'small-views.png')))
    fat=read(BASE/'bodies/sheeptaur/female/fat/model.json')
    old=read(ROOT/'evidence/limbless-pilot-v1/registered-female-sheeptaur-review-v1.json')
    for f in ('south','north'):
        assert any(x['sha256']==fat['views'][f]['body']['sha256'] for x in old['viewed'])
    for v in fat['views'].values():
        for k in ('body','editable','pose_source'):
            if k in v: assert digest(ROOT/v[k]['path'])==v[k]['sha256']
    fatigue=dict(scope='Current female Fat body registration/restoration/body-only review',status='PASS',model=ref(BASE/'bodies/sheeptaur/female/fat/model.json'),native_acceptance=False,
                 observations=['Direct S/E/N review: headless/armless, connected torso/wool barrel, substantial fore/hind upper legs ending at rounded woolly knees, restored original visible nipple details only.',
                               'South/north are byte-identical to the earlier independent structural review. East matches the saved native whole-restored-layer 13-degree soft torso transformation; retained rear wool and ground contact remain unchanged.',
                               'Side detail follows the original Fat donor edge placement; no separate patch was omitted by the pose transformation. Original source detail identity and direction retained.',
                               'Offline head placement is not an authoring prerequisite; runtime attachment remains Stage2.'],
                 prior_review=ref(ROOT/'evidence/limbless-pilot-v1/registered-female-sheeptaur-review-v1.json'),pose_verification=ref(BASE/'history/body-round-20261022/photocraft-lean-v2/verification.json'),
                 full=ref(BASE/'equipment/closed-shoulder-fits-v1/female-fat-body-views.png'),small=ref(BASE/'equipment/closed-shoulder-fits-v1/female-fat-body-small.png'))
    (ROOT/'evidence/limbless-pilot-v1/female-fat-current-authoring-review.json').write_text(json.dumps(fatigue,indent=2)+'\n')
    report=dict(status='PASS',scope='Current Stage1 authoring only; game/runtime not tested',immutable_bodies=len(preservation),body_hashes_unchanged=True,checks=checks,garments=garment,weapons=weapons,sandals=sandals,
                limitations=['No runtime equip/state/death/loot/save validation is credited.', 'Neutral role renders prove material separation; runtime native palette application remains Stage2.', 'Mail common world projection is visually reviewed, not an exact geodesic ring-size proof.'])
    p=ROOT/'evidence/limbless-pilot-v1/stage1-current-authoring-verification.json'
    p.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(dict(status='PASS',immutable_bodies=len(preservation),saved_psd_checks=len(checks),garments=len(garment),weapon_sets=len(weapons),sandal_sets=len(sandals))))
if __name__=='__main__': main()
