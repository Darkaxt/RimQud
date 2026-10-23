"""Bind approved source bytes to the Stage2 native renderer; no raster editing."""
from pathlib import Path
import argparse, hashlib, json
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'local/limbless-pilot-v1'
def read(p): return json.loads(Path(p).read_text())
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    catalog=read(BASE/'stage1-authoring-v1/asset-catalog.json');refs={}
    def image(p):
        p=Path(p);p=p if p.is_absolute() else ROOT/p
        rel=p.relative_to(ROOT).as_posix();digest=hashlib.sha256(p.read_bytes()).hexdigest()
        im=Image.open(p);refs[rel]={'sha256':digest,'size':list(im.size)};return rel
    def checked(r):
        p=ROOT/r['path'];assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256'],str(p)
        return read(p)
    approval=checked(catalog['current_independent_approval']);assert approval['approved']==47
    wool_regions=read(BASE/'body-tint-regions-v2/controls.json')
    head_ink=read(BASE/'head-ink-v3/controls.json')
    bodies={}
    for b in catalog['bodies']:
        model=checked(b['model']) if 'model' in b else b;views={}
        for f,v in b['views'].items():
            path=image(v['body']['path']);assert refs[path]['sha256']==v['body']['sha256']
            alpha=np.array(Image.open(ROOT/path).getchannel('A'));ys,xs=np.nonzero(alpha>128)
            top=int(ys.min());neckxs=np.nonzero(alpha[top:min(top+3,alpha.shape[0])]>128)[1]
            socket=model.get('views',{}).get(f,{}).get('authored_neck_socket',[float(np.median(neckxs)),top+3])
            origin=[b['canvas'][0]/2,495]
            if b['family']=='sheeptaur' and f=='east':
                x=np.flatnonzero(alpha[400]>128);origin[0]=float((x[0]+x[-1])/2)
            views[f]={'image':path,'neck_socket':socket,'weapon_origin':origin}
            if b['key'] in wool_regions:
                mask=wool_regions[b['key']][f]
                assert mask['source']==v['body']
                views[f]['wool_mask']=image(mask['mask']['path'])
                assert refs[views[f]['wool_mask']]['sha256']==mask['mask']['sha256']
        bodies[b['key']]={k:b[k] for k in ['family','sex','canvas','contact','world_pixels']}
        bodies[b['key']]['views']=views
    heads={};headgear={}
    for sex in ['female','male']:
        headgear[sex]={}
        for item,version in [('wide-brimmed-hat','v5'),('horns','v2')]:
            folder=BASE/('equipment/current-head-fits-v5' if item=='wide-brimmed-hat' else 'equipment/current-fits-v1')/item/(sex+'-average-normal')
            control=read(folder/'controls.json');head=control['head'];hviews={};gviews={}
            for f,h in head['views'].items():
                p=image(h['source']['path']);assert refs[p]['sha256']==h['source']['sha256']
                alpha=np.array(Image.open(ROOT/p).getchannel('A'));ys,xs=np.nonzero(alpha>128)
                bottom=int(ys.max());base_x=float(np.median(np.nonzero(alpha[max(0,bottom-1):bottom+1]>128)[1]))
                hviews[f]={'image':p,'matrix':[h['scale'],0,0,h['scale'],*h['translation']],'pivot':[base_x*h['scale']+h['translation'][0],(bottom+1)*h['scale']+h['translation'][1]],'pivot_method':'Median lower opaque head edge, retaining the exact shared headgear registration'}
                derived=head_ink[sex][f];assert derived['source_sha256']==refs[p]['sha256']
                hviews[f]['source_image']=p
                hviews[f]['image']=image(derived['image']['path'])
                assert refs[hviews[f]['image']]['sha256']==derived['image']['sha256']
                hviews[f]['matrix'][0]/=derived['factor'];hviews[f]['matrix'][3]/=derived['factor']
                gviews[f]={'image':image(folder/f'visible-{f}.png'),'full':image(folder/f'{f}.png'),'detail':image(folder/f'detail-{f}.png')}
            heads[sex]={'views':hviews,'pivot':[256,330]}
            headgear[sex][item]=gviews
    for body in bodies.values():
        for f,v in body['views'].items():
            alpha=np.array(Image.open(ROOT/v['image']).getchannel('A'))
            h=heads[body['sex']]['views'][f]
            ha=np.array(Image.open(ROOT/h['image']).getchannel('A'))
            rows=np.flatnonzero((ha>128).any(axis=1))
            # Authored seating depth from the supplied RimWorld silhouettes.
            # Keep the long-neck body intact; move only the separate head/gear.
            overlap=(int(rows[-1])-int(rows[0])+1)*h['matrix'][3]*.25
            y=float(v['neck_socket'][1])+overlap
            band=alpha[int(y)-1:int(y)+2]>128
            xs=np.nonzero(band)[1]
            assert len(xs),('Missing neck seating surface',v['image'],y)
            v['head_attachment']={'lower_edge':[float(np.median(xs)),y],
                'overlap_pixels':overlap,'head_height_fraction':.25,
                'method':'Lower head edge seated one quarter head height into the source neck; horizontal position follows the neck contour at that depth. Shared headgear translation; source pixels unchanged.'}
    garments={}
    for g in catalog['closed_garments']:
        receipt=checked(g['receipt']);folder=(ROOT/g['receipt']['path']).parent;views={}
        for f in ['south','east','north']:
            views[f]={'image':image(folder/f'{f}.png'),'primary':image(folder/f'primary-{f}.png'),'detail':image(folder/f'detail-{f}.png'),'prepared_body_mask':image(folder/f'ownership-{f}.png'),'occlusion':'Selected closed-shoulder review places this fitted garment over the body directly. The complete body mask is not a garment visibility mask.'}
            foreground=folder/f'foreground-{f}.png'
            if foreground.exists():views[f]['foreground']=image(foreground)
        garments.setdefault(g['variant'],{})[g['item']]=views
    mail=checked(catalog['mail'])
    for variant,views in mail['renders'].items():
        garments.setdefault(variant,{})['chain-mail']={f:{'image':image(v['finished-equipment']['path']),
            'detail':image(BASE/'equipment/mail-material-fits-v2'/variant/f'visible-detail-{f}.png'),
            'production_export':'Finished native PhotoCraft equipment with ink and source-occluded girths; raw material render is diagnostic only.'} for f,v in views.items()}
    weapons={}
    source_contracts=checked(catalog['weapon_state_contracts'])
    for w in source_contracts.values():
        for k in ['image','primary_material_pass','detail_material_pass','primary_mask','detail_mask']:
            if k in w['canonical_render']:image(w['canonical_render'][k]['path'])
        weapons[w['item']]=w
    recipients={}
    for w in checked(catalog['weapon_state_recipients']):recipients.setdefault(w['variant'],[]).append(w['item'])
    hands=checked(catalog['hand_models'][0])
    for v in hands['views'].values():image(v['path'])
    data={'schema':'rimqud-native-limbless-v1','source_root':str(ROOT),'images':refs,'bodies':bodies,'heads':heads,'headgear':headgear,'garments':garments,'weapons':weapons,'weapon_recipients':recipients,'hands':hands,'named_families':{'Warden Yrame':'sheeptaur'},'named_variants':{'Mehmet':'human-male-standard','Tam':'dromad-male-standard','Warden Yrame':'sheeptaur-female-fat'},'native_items':{'Woven Tunic':'woven-tunic','Cloth Robe':'cloth-robe','Wide-brimmed Hat':'wide-brimmed-hat','Chain Mail':'chain-mail','Vibro Blade':'vibro-blade','Shillelagh':'shillelagh','Iron Vinereaper':'iron-vinereaper','Steel War Hammer':'steel-war-hammer-two-handed'},'withheld':['Sandals','Leather Boots'],'approval':catalog['current_independent_approval'],'limits':['Authoring source bytes unchanged. Native acceptance pending.','Unsupported item/recipient/anatomy uses native rendering; footwear never rendered on knees.']}
    del data['native_items']['Steel War Hammer']
    data['native_items']['Steel War Hammerth']='steel-war-hammer-two-handed'
    data['npc_world_scale']=read(ROOT/'evidence/limbless-pilot-v1/npc-world-scale-calibration.json')['selected_npc_scale']
    data['scale_evidence']='evidence/limbless-pilot-v1/npc-world-scale-calibration.json'
    data['report_palette']='White sheep wool only; preserve current skin, horns and equipment. Native map retains actual source accents.'
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps({'bodies':len(bodies),'source_images':len(refs),'output':str(a.output)}))
if __name__=='__main__':main()
