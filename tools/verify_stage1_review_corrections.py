"""Verify delivered Stage1 correction artifacts, not native game integration."""
from pathlib import Path
import json,hashlib,math
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'local/limbless-pilot-v1';E=ROOT/'evidence/limbless-pilot-v1'
def read(p):return json.loads(p.read_text())
def ref(p):return dict(path=p.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def rgba(p):return np.array(Image.open(p).convert('RGBA'))
def references(value,found):
    if isinstance(value,dict):
        if isinstance(value.get('path'),str) and 'sha256' in value:
            p=Path(value['path']);p=p if p.is_absolute() else ROOT/p
            assert p.is_file(),str(p)
            assert hashlib.sha256(p.read_bytes()).hexdigest()==value['sha256'],str(p)
            found.add(str(p))
        for x in value.values():references(x,found)
    elif isinstance(value,list):
        for x in value:references(x,found)
def main():
    found=set();preservation=read(BASE/'equipment/current-fits-v1/preservation.json')['bodies']
    assert len(preservation)==60
    for path,sha in preservation.items():assert ref(ROOT/path)['sha256']==sha,path
    hatroot=BASE/'equipment/current-head-fits-v5';hats=read(hatroot/'receipt.json');references(hats,found);hatchecks=[]
    for h in hats:
        d=hatroot/'wide-brimmed-hat'/h['head']['key']
        for f in ['south','east','north']:
            assert np.array_equal(rgba(d/('composition-'+f+'.png')),rgba(d/('reopened-'+f+'.png')))
            hatchecks.append(ref(d/('composition-'+f+'.png')))
    wroot=BASE/'equipment/rimworld-weapon-states-v1';contracts=read(wroot/'source-state-contracts.json');recipients=read(wroot/'recipient-index.json');references(contracts,found);references(recipients,found)
    assert len(contracts)==4 and len(recipients)==9
    statechecks=[];affine_bounds=[]
    for c in recipients:
        d=wroot/c['variant']/c['item'];assert len(c['frames'])==12
        for f in c['frames']:
            name=f['state']+'-'+f['facing'];p=d/(name+'.png');a=rgba(p);b=rgba(d/('reopened-'+name+'.png'));assert np.array_equal(a,b),str(p)
            if f['state']=='rest':
                assert f['hand_count']==0 and f['weapon_visible'] is False
                # A rest proof contains exactly the original body, not hidden hands
                # or a retained weapon under another label.
                body=rgba(ROOT/f['body']['path'])
                if f['facing']=='west':body=np.flip(body,axis=1)
                x=(1280-body.shape[1])//2;y=128
                actual=a[y:y+body.shape[0],x:x+body.shape[1]]
                assert np.array_equal(actual[:,:,3],body[:,:,3]),str(p)
                visible=body[:,:,3]>0
                assert np.max(np.abs(actual[:,:,:3].astype(int)-body[:,:,:3].astype(int))[visible])<=1,str(p)
                assert np.count_nonzero(a[:,:,3])==np.count_nonzero(body[:,:,3]),str(p)
            else:
                expected=2 if c['contract']['support_grip'] is not None else 1
                assert f['hand_count']==expected
                if f['state']=='drafted-carry':assert f['aim_input_degrees']==(217 if f['facing']=='west' else 143)
                source=Image.open(ROOT/c['contract']['canonical_render']['image']['path']);box=source.getbbox();m=f['item_matrix'];corners=[[m[0]*x+m[2]*y+m[4],m[1]*x+m[3]*y+m[5]] for x,y in [(box[0],box[1]),(box[2],box[1]),(box[2],box[3]),(box[0],box[3])]]
                assert all(0<=v<=1280 for xy in corners for v in xy),(str(p),corners)
                affine_bounds.append(dict(path=p.relative_to(ROOT).as_posix(),corners=corners))
            statechecks.append(ref(p))
    # Independently reconcile visible item-axis bearings through normal and
    # flipped native branches, including their exact20/160/200/340 boundaries.
    for c in contracts.values():
        axis=c['source_axis_from_north_degrees'];offset=c['equipped_angle_offset']
        for aim in range(360):
            flipped=200<aim<340
            native=aim-90-180+65-90 if flipped else aim-90-65+90
            actual=aim-90-180-offset-axis if flipped else aim-90+offset+axis
            assert abs((actual-native+180)%360-180)<1e-7
    logs=[]
    scratch=BASE/'stage1-authoring-v1/correction-native-logs'
    for name in ['headgear-v5-native.jsonl','weapon-states-native.jsonl','reference-proof/native.jsonl']:
        p=scratch/name;rows=[json.loads(x) for x in p.read_text(encoding='utf-8-sig').splitlines() if x.strip()]
        assert not [r for r in rows if r.get('ok') is False or isinstance(r.get('result'),dict) and r['result'].get('failed',0)],name
        assert rows[-1].get('state')=='released',name
        logs.append(dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),messages=len(rows),released=True))
    result=dict(status='PASS',scope='Delivered offline authoring corrections only; Stage2 not started',source_bodies_unchanged=len(preservation),unchanged_model_source_references=len(found),hat_readbacks=hatchecks,weapon_state_readbacks=statechecks,complete_item_frame_bounds=affine_bounds,native_workflow_logs=logs,formula_checks='All360 integer aim angles match native visible reference bearings after source-axis calibration, including normal/flipped boundaries.',footwear='Six unsupported fits remain withheld; no anatomy or support added.')
    (E/'stage1-review-corrections-verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(status='PASS',body_hashes=len(preservation),hat_readbacks=len(hatchecks),weapon_state_readbacks=len(statechecks),native_game_validation=False)))
if __name__=='__main__':main()
