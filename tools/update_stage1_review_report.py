"""Publish current authoring review selections without closing Stage1 or entering2."""
from pathlib import Path
import json,hashlib,html,urllib.parse
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'local/limbless-pilot-v1';E=ROOT/'evidence/limbless-pilot-v1'
def read(p):return json.loads(p.read_text())
def ref(p):return dict(path=p.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def page(title,body):return '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+title+'</title><style>body{background:#142c24;color:#eee;font:16px system-ui;max-width:1280px;margin:auto;padding:24px}a{color:#b5dcfa}article{margin:24px 0;padding:18px;background:#1d392f;border:1px solid #547064}img{max-width:100%;height:auto}h2{font-size:20px}p{line-height:1.5}.grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}figure{margin:0}.viewport{position:relative;overflow:hidden;background:#203b31}.viewport img{position:absolute;max-width:none}figcaption{padding:8px 0}table{border-collapse:collapse}td,th{padding:8px;border:1px solid #547064}@media(max-width:650px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}}</style><h1>'+title+'</h1>'+body+'</html>'
def main():
    hroot=BASE/'equipment/current-head-fits-v5';wroot=BASE/'equipment/rimworld-weapon-states-v1'
    hreview=read(E/'corrected-headgear-v5-independent-review.json')
    text='<p>Actual separate parent heads. South / East / North. Body textures and runtime head placement are separate.</p><h2>Original item and structure reference</h2><p>The enlarged native sprite preserves its actual pixels. The supplied photo clarifies crown, broad curved brim and continuous band geometry.</p><img src="native-source-20x.png" width="160" alt="Native hat sprite enlarged with nearest-neighbor sampling"><img src="structure-reference.png" width="320" alt="User supplied fedora structure reference">'
    for sex in ['female','male']:
        d='wide-brimmed-hat/'+sex+'-average-normal/'
        text+='<article><h2>'+sex.title()+' — brimmed hat</h2><p>Source and fit approval: <a href="/evidence/limbless-pilot-v1/corrected-headgear-v5-independent-review.json">independent v5 review</a>.</p><a href="'+d+'three-views.png"><img src="'+d+'small-views.png" alt="Corrected hat all three views"></a></article>'
    for sex in ['female','male']:
        d='../current-head-fits-v2/horns/'+sex+'-average-normal/'
        text+='<article><h2>'+sex.title()+' — horns, unchanged</h2><a href="'+d+'three-views.png"><img src="'+d+'small-views.png" alt="Existing separately approved horn fits"></a></article>'
    (hroot/'index.html').write_text(page('Separate headgear — current source and fit review',text),encoding='utf-8')
    recipients=read(wroot/'recipient-index.json');bounds=[]
    for c in recipients:
        d=wroot/c['variant']/c['item']
        for f in c['frames']:bounds.append(Image.open(d/(f['state']+'-'+f['facing']+'.png')).getbbox())
    x=max(0,min(b[0] for b in bounds)-20);y=max(0,min(b[1] for b in bounds)-20);right=min(1280,max(b[2] for b in bounds)+20);bottom=min(1280,max(b[3] for b in bounds)+20);cw=right-x;ch=bottom-y
    text='<p>Offline authoring proofs based on the installed RimWorld renderer and actual weapon textures. Ordinary rest hides the weapon and its palms. Drafted carry and active aim use different native transforms; both grips follow the same item. Runtime wiring is not implemented here.</p><p><a href="source-state-contracts.json">Four source-state contracts</a> · <a href="recipient-index.json">Nine recipient controls</a> · <a href="/evidence/limbless-pilot-v1/rimworld-weapon-state-reference-v1.json">Installed-code reference</a></p><p>Every viewport uses one common crop and scale. Open any frame for the complete1280px proof.</p>'
    for c in recipients:
        title=c['variant'].replace('-',' ').title()+' — '+c['item'].replace('-',' ')
        text+='<article><h2>'+html.escape(title)+'</h2>'
        for state in ['rest','drafted-carry','active-aim']:
            text+='<h3>'+state.replace('-',' ').title()+'</h3><div class="grid">'
            for f in ['south','east','north','west']:
                src=c['variant']+'/'+c['item']+'/'+state+'-'+f+'.png'
                style=f'aspect-ratio:{cw}/{ch}'
                imstyle=f'width:{1280/cw*100:.5f}%;left:{-x/cw*100:.5f}%;top:{-y/ch*100:.5f}%'
                text+='<figure><a href="'+src+'"><div class="viewport" style="'+style+'"><img src="'+src+'" style="'+imstyle+'" loading="lazy" alt="'+html.escape(title+' '+state+' '+f)+'"></div></a><figcaption>'+f.title()+'</figcaption></figure>'
            text+='</div>'
        text+='</article>'
    (wroot/'index.html').write_text(page('Weapons — rest, drafted carry and active aim',text),encoding='utf-8')
    out=BASE/'stage1-authoring-v1';catalog=read(out/'asset-catalog.json')
    catalog['scope']='Current authoring selection after full independent review and corrections; no Stage2 runtime acceptance.'
    catalog['separate_headgear_review']=ref(E/'corrected-headgear-v5-independent-review.json');catalog['separate_headgear_selection']=ref(hroot/'receipt.json')
    catalog['weapon_state_contracts']=ref(wroot/'source-state-contracts.json');catalog['weapon_state_recipients']=ref(wroot/'recipient-index.json');catalog['current_correction_verification']=ref(E/'stage1-review-corrections-verification.json')
    catalog['weapon_pose_review']=ref(E/'rimworld-weapon-states-independent-review.json')
    catalog['vibro_selected_recipient_review']=catalog['weapon_pose_review']
    catalog['body_review']=ref(E/'stage1-current-independent-approval.json')
    if 'boot_review' in catalog:catalog.setdefault('withheld_footwear',{})['withdrawn_boot_review']=catalog.pop('boot_review')
    catalog['contracts']=[s for s in catalog['contracts'] if 'boot' not in s.lower() and 'sandal' not in s.lower()]
    catalog['contracts']+=['Unsupported footwear is withheld. No body anatomy or support has been invented.','Weapon state contract distinguishes ordinary rest, drafted carry and active aim; only offline controls/proofs are selected.','Brimmed hat v5 retains the source band and broad brim; source and fit are independently reviewed.']
    catalog['contracts']=list(dict.fromkeys(catalog['contracts']))
    catalog.pop('verified_selected_references',None)
    catalog['approval_status']='SUPPORTED_SELECTION_APPROVED_FOOTWEAR_WITHHELD'
    catalog['current_independent_approval']=ref(E/'stage1-current-independent-approval.json')
    (out/'asset-catalog.json').write_text(json.dumps(catalog,indent=2)+'\n')
    text='<p>Full review and supported corrections finished:47 conversions independently approved,6 unsupported footwear fits withheld,0 unreviewed. Stage1 remains BLOCKED on footwear support/approval; Stage2 is NOT STARTED and execution pauses before it. No supporting anatomy was invented, and no runtime acceptance is claimed.</p><p><a href="asset-catalog.json">Current asset catalog</a> · <a href="/evidence/limbless-pilot-v1/stage1-current-independent-approval.json">Current independent approvals</a> · <a href="/evidence/limbless-pilot-v1/independent-conversion-approval-review.json">Full original review</a> · <a href="/evidence/limbless-pilot-v1/stage1-review-corrections-verification.json">Correction verification</a> · <a href="/docs/limbless-pilot-progress.md">Implementation status</a></p>'
    text+='<article><h2><a href="../equipment/current-head-fits-v5/index.html">Corrected brimmed hats and separate headgear</a></h2><a href="../equipment/current-head-fits-v5/wide-brimmed-hat/female-average-normal/three-views.png"><img src="../equipment/current-head-fits-v5/wide-brimmed-hat/female-average-normal/small-views.png" alt="Current banded wide brimmed hat on exact female head"></a></article>'
    text+='<article><h2><a href="../equipment/rimworld-weapon-states-v1/index.html">Weapon rest / drafted carry / active aim</a></h2><p>Nine recipient fits, four source items; separate main/support palms. Original bodies and models retained.</p></article>'
    for group in ['sheeptaur-male','sheeptaur-female','dromad-male','dromad-female','human-fixtures']:
        text+='<article><h2>'+group.replace('-',' ').title()+'</h2><p>Columns:Thin, Standard, Hulk, Fat for species; existing four human fixtures. Rows:south,east,north.</p><a href="'+group+'.png"><img src="'+group+'-small.png" alt="Unchanged restored body views"></a></article>'
    for href,label in [('../equipment/mail-material-fits-v2/index.html','Chain mail and source ownership'),('../equipment/closed-shoulder-fits-v1/woven-tunic/human-male-standard/three-views.png','Closed-shoulder tunic example'),('../equipment/closed-shoulder-fits-v1/cloth-robe/dromad-male-standard/three-views-final.png','Closed-shoulder dromad robe example')]:
        text+='<article><h2><a href="'+href+'">'+label+'</a></h2><p>Retained independently reviewed authoring selection. All variants remain in the asset catalog.</p></article>'
    text+='<article><h2>Footwear withheld</h2><p>Four sandal fits and two boot fits were rejected because these bodies have no supporting feet/lower legs. They are absent from the selected render set; no supporting anatomy has been added.</p></article>'
    (out/'index.html').write_text(page('Stage1 — review corrections; Stage2 not started',text),encoding='utf-8')
    print('Current headgear, weapon states and Stage1 report saved without claiming stage closure.')
if __name__=='__main__':main()
