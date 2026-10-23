"""Reconcile inspected Stage1 assets without activating native integration."""
from pathlib import Path
import json,hashlib,html
import verify_stage1_authoring as verify
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'local/limbless-pilot-v1'
OUT=BASE/'stage1-authoring-v1'
E=ROOT/'evidence/limbless-pilot-v1'
def read(p):return json.loads(p.read_text())
def save(p,d):p.write_text(json.dumps(d,indent=2)+'\n')
def ref(p):return dict(path=p.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def main():
    # This historical report builder must never restore its earlier main-author
    # completion claim over unresolved current acceptance requirements.
    approval=read(E/'independent-conversion-approval-review.json')
    if approval.get('state')!='COMPLETE' or not approval.get('entries') or any(x.get('decision')!='APPROVED' for x in approval['entries']):
        raise SystemExit('Stage1 closure refused: independent approval is incomplete or conversions require changes.')
    for entry in approval['entries']:
        if not entry.get('reviewed_images'):
            raise SystemExit('Stage1 closure refused: an approval has no reviewed-image evidence.')
        for image in entry['reviewed_images']:
            if ref(ROOT/image['path'])!=image:
                raise SystemExit('Stage1 closure refused: reviewed output changed: '+image['path'])
    current=read(E/'implementation-ledger.json')
    pending=[x['id'] for x in current['requirements'] if x['stage']==1 and (x['status']!='COMPLETE' or x['blockers'])]
    if pending:
        raise SystemExit('Stage1 closure refused: unresolved acceptance rows: '+', '.join(pending))
    verify.main()
    v=read(E/'stage1-current-authoring-verification.json')
    g=BASE/'equipment/closed-shoulder-fits-v1'
    garment_review=dict(status='PASS',reviewer='Main author direct full and small pixel inspection',items=v['garments'],body_unchanged=True,native_acceptance=False,
        findings=[dict(disposition='FIXED',issue='Old hollow sleeve caps and cuff tubes',result='Four human tunics and two male dromad robes use closed armless torso meshes. Full cloth, source materials, collar/hem and role separation retained.'),
                  dict(disposition='FIXED',issue='Initial robe neck/hem composition',result='The loose hem envelope now belongs to the actual cloth. Actual source neck foreground is separately masked above the robe for south/east; north hump remains in front. Complete uncut gear and red ownership plus source neck masks are delivered.'),
                  dict(disposition='FIXED',issue='Cropped long-neck report',result='Final robe sheets show the entire source neck; production frames were unchanged.'),
                  dict(disposition='PASS',issue='Body preservation and palette ownership',result='Original restored bodies remain byte-identical. Cloth, fixed contour and separate semantic roles stay independent of body skin tint.')],
        west_policy='Mirror east for symmetric cloth. Native placement/depth belongs to Stage2.',minor='Sparse coarse wool marks and broad cel shadow bands remain; no observed gap, unwanted arm opening or body intersection at inspected size.')
    save(g/'review.json',garment_review)
    w=BASE/'equipment/current-weapon-fits-v2'
    save(w/'review.json',dict(status='PASS',reviewer='Main author direct S/E/N/W idle/combat proof inspection',items=v['weapons'],native_acceptance=False,
         findings=['Current restored headless donors retain the existing independent item and palm size; no hands are baked into weapons.',
                   'All-direction two-pose grips and near/far ownership inspected. Two-hand hammer has separate primary/support palms on the same intact shaft.',
                   'Initial hammer review crop omitted part of its head; pose-views-full and small-poses-full replace that review crop. Production 1024 frames retain the complete item.',
                   'West uses mirrored east geometry with far-side layering; actual dynamic combat transitions and native tint changes remain Stage2.']))
    save(BASE/'equipment/current-sandal-fits-v1/review.json',dict(status='PASS',items=v['sandals'],reviewer='Main author full and small native composition review',native_acceptance=False,
        findings=['Current unchanged restored human fixtures use the existing approved complete sandal models.', 'Crossed retaining strips and soles follow existing rounded lower-body ends; no feet, ankles or lower legs were added.', 'All selected S/E/N PSD readbacks match flat exports. Symmetric west mirrors east.']))
    bodies=read(BASE/'equipment/current-fits-v1/bodies.json')
    for b in bodies:
        for f in ('south','east','north'):
            x=b['views'][f]['body']; assert ref(ROOT/x['path'])==x
    body_groups={}
    for b in bodies:
        group='human-fixtures' if b['family']=='human' else b['family']+'-'+b['sex']
        body_groups.setdefault(group,[]).append(b['label'])
    source= dict(status='PASS',scope='Stage1 source-bound body/equipment authoring and intended-size review only',bodies=bodies,body_sheets={group:dict(columns=labels,rows=['south','east','north'],full=ref(OUT/(group+'.png')),small=ref(OUT/(group+'-small.png')),world_pixels=330) for group,labels in body_groups.items()},
        source_evidence=[ref(E/'joppa-anatomy-study.json')] if (E/'joppa-anatomy-study.json').exists() else [ref(ROOT/'evidence/joppa-anatomy-study.json')],
        authorized_abstractions=['Mali exaggerated adult donor builds, with head and hands separate; no body arms or lower legs.', 'Sheeptaur species interpretation: wool barrel, four substantial upper legs ending at rounded knees; original visible human nipple details only.', 'Dromad intrinsic long neck and hump remain distinct; original retained source details follow the complete restored donor.', 'Armless closed garments, connected sheeptaur animal-back barding, underbelly girths and abbreviated footwear are explicit user adaptations, not facts inferred from the tiny source glyph.'],
        findings=['All 20 selected body sets / 60 directional bodies viewed at common world scale in five native body-only sheets; previous detailed source/patch/pose reviews remain applicable to their unchanged bytes.',
                  'Existing source-bound item silhouettes and physical proportions retained. Crescent/shaft, club/blade, hat brim/crown, horn pair, cloth panels, crossed sandals and boot closures are bound to their original source controls.',
                  'Neutral primary/detail textures and fixed outlines remain separate from runtime tint. Full geometry is retained beneath view-dependent source ownership masks.',
                  'Current composition reviews cover all required recipient builds, three cardinal facings, weapon idle/combat and supported west mirroring. No serious authoring finding remains unresolved.'],
        limits=['This does not verify in-game scale, actor selection, equip/unequip, combat transitions, death/looting, save/load or native palette application.', 'Terrain/plant source comparisons and actual integrated fidelity remain Stage3; final complete-pilot reconciliation remains Stage4.'])
    save(E/'stage1-source-fidelity-review.json',source)
    weapon_cache=read(ROOT/'art/pilot/limbless-v1/weapons/model-cache-v4.json')+read(ROOT/'art/pilot/limbless-v1/weapons/model-cache-two-hand-v1.json')
    catalog=dict(version='stage1-authoring-v1',scope='Verified authoring selection; no native acceptance',body_index=ref(BASE/'equipment/current-fits-v1/bodies.json'),body_review=ref(E/'stage1-source-fidelity-review.json'),
        bodies=bodies,closed_garments=v['garments'],sandals=v['sandals'],weapons=weapon_cache,weapon_pose_review=ref(w/'review.json'),vibro_selected_recipient_review=ref(BASE/'equipment/current-vibro-fits-v1/review.json'),
        mail=ref(BASE/'equipment/mail-material-fits-v2/receipt.json'),mail_review=ref(BASE/'equipment/mail-material-fits-v2/main-review.json'),
        boots=read(BASE/'equipment/current-boot-fits-v1/model-index.json'),boot_review=ref(BASE/'equipment/current-boot-fits-v1/review.json'),
        separate_headgear_review=ref(BASE/'equipment/current-head-fits-v2/review.json'),
        hand_models=[ref(ROOT/f'art/pilot/limbless-v1/hands/{name}/model.json') for name in ('floating-palm-v1','show-me-your-hands-v1')],
        contracts=['Use current canonical restored body files; never a historical featureless donor or an assembled head/body screenshot.', 'Use closed-shoulder garment receipts; historical hollow-sleeve versions are not the selected authoring assets.', 'For robes: full cloth plus primary/detail/ownership masks, separately source-masked foreground neck S/E. N has rear hump ownership.', 'Use corrected north fore-boot receipts, complete geometry retained behind hind wool.', 'Mail material is the accepted flat ImageGen swatch mapped by Blender; AI does not own the garment shape.', 'Runtime head selection/placement and tint remain separate; this catalog performs no integration.'])
    # Validate the selected model/cache boundaries, not stale historical log paths.
    refs=[]
    def check(x):
        if isinstance(x,dict):
            if 'path' in x and 'sha256' in x and isinstance(x['path'],str):
                p=ROOT/x['path']; assert p.is_file(),x['path']; assert ref(p)['sha256']==x['sha256'],x['path']; refs.append(x)
            else:
                for z in x.values(): check(z)
        elif isinstance(x,list):
            for z in x: check(z)
    check(catalog)
    catalog['verified_selected_references']=len(refs)
    save(OUT/'asset-catalog.json',catalog)
    ledger=read(E/'implementation-ledger.json')
    mapping={
        'SOURCE-ALL':'evidence/limbless-pilot-v1/stage1-source-fidelity-review.json',
        'ITEM-WOVEN-TUNIC-FIT':'local/limbless-pilot-v1/equipment/closed-shoulder-fits-v1/review.json',
        'ITEM-CLOTH-ROBE-FIT':'local/limbless-pilot-v1/equipment/closed-shoulder-fits-v1/review.json'}
    for suffix in ('REGISTER','RESTORE','REVIEW'): mapping['BODY-SHEEPTAUR-FEMALE-STOCKY-'+suffix]='evidence/limbless-pilot-v1/female-fat-current-authoring-review.json'
    extra={'ITEM-SHILLELAGH-FIT':w/'review.json','ITEM-IRON-VINEREAPER-FIT':w/'review.json','POSE-SHILLELAGH':w/'review.json','POSE-IRON-VINEREAPER':w/'review.json','POSE-TWO-HANDED-FIXTURE':w/'review.json','ITEM-SANDALS-FIT':BASE/'equipment/current-sandal-fits-v1/review.json'}
    for row in ledger['requirements']:
        if row['id'] in mapping:
            row['status']='COMPLETE'; row['blockers']=[]; row['remaining']='Verified current authoring result. Runtime/native behavior remains owned by Stage2; no game acceptance credited.'
            if mapping[row['id']] not in row['evidence']: row['evidence'].append(mapping[row['id']])
        if row['id'] in extra:
            p=extra[row['id']].relative_to(ROOT).as_posix()
            if p not in row['evidence']: row['evidence'].append(p)
        if row['stage']==1:
            assert row['status']=='COMPLETE' and not row['blockers'],row['id']
            assert all((ROOT/p).is_file() for p in row['evidence']),row['id']
    ledger['stages'][0]['status']='COMPLETE'; ledger['active_stage']=None
    ledger['authoring_selection']='local/limbless-pilot-v1/stage1-authoring-v1/asset-catalog.json'
    ledger['stage1_reconciliation']=dict(status='COMPLETE',requirements=152,evidence=['evidence/limbless-pilot-v1/stage1-current-authoring-verification.json','evidence/limbless-pilot-v1/stage1-source-fidelity-review.json'],unresolved_authoring_blockers=[],tracked_deferrals=[],native_acceptance=False,next_stage='Stage2 NOT STARTED; user requested Stage1 only.')
    ledger['report_execution']['historical_only']=True
    ledger['report_execution']['current_disposition']='Historical experiments retained with their original outcomes. Missing-view/rejection/pause records here do not describe current canonical availability. User selected male-first native female fitting and later the flat-material Blender route; current state is the authoring catalog and reconciled requirements.'
    save(E/'implementation-ledger.json',ledger)
    md=['# Focused pilot implementation ledger','','Authoritative requirements: [pilot specification](limbless-pilot-spec.md).','','Current authoring selection: [asset catalog](../local/limbless-pilot-v1/stage1-authoring-v1/asset-catalog.json). Stage1 authoring is complete; the overall pilot remains incomplete.','']
    for stage in ledger['stages']:
        rows=[r for r in ledger['requirements'] if r['stage']==stage['id']]
        md += [f"## {stage['id']}. {stage['name']} — {stage['status']}",'',f"{sum(r['status']=='COMPLETE' for r in rows)}/{len(rows)} acceptance rows complete.",'','| ID | Required implementation / verification | Status | Evidence / remaining work |','| --- | --- | --- | --- |']
        for row in rows:
            proof='; '.join(f'[{Path(p).name}](../{p})' for p in row['evidence'])
            detail=(proof+'. '+row['remaining']).replace('|','/')
            md.append(f"| {row['id']} | {row['requirement']} | {row['status']} | {detail} |")
        md += ['']
    (ROOT/'docs/limbless-pilot-progress.md').write_text('\n'.join(md).rstrip()+'\n',encoding='utf-8')
    spec=ROOT/'docs/limbless-pilot-spec.md'; t=spec.read_text(encoding='utf-8',errors='surrogateescape')
    # An older append contains Windows punctuation bytes inside otherwise UTF-8
    # text. Preserve the valid text and decode only those isolated bytes.
    t=''.join(bytes([ord(c)-0xdc00]).decode('cp1252') if 0xdc80<=ord(c)<=0xdcff else c for c in t)
    t=t.replace('| 1. Author selected bodies and complete equipment sets | ACTIVE |','| 1. Author selected bodies and complete equipment sets | COMPLETE |')
    a=t.index('Stage1 is ACTIVE. Eight complete body variants'); b=t.index('\nAuthoring checkpoint:',a)
    t=t[:a]+'''Stage1 is COMPLETE. The current authoring catalog binds 20 body sets (60
directional views), the selected editable equipment, full/visible exports,
material/ownership masks and reviewed recipient/pose proofs. Female Fat body
registration/restoration review is reconciled against current hashes and the
native pose evidence. Four tunics and two dromad robes now use closed shoulders;
current mail, corrected north fore-boots and independent headgear fits are selected.
All 152 Stage1 acceptance rows pass. Source body bytes remain unchanged.
The earlier missing views, withheld north and rejected generation attempts below
are historical; they no longer describe canonical body availability.

Stage2 is NOT STARTED. Runtime actor assignment, head placement, equipment,
combat/death/loot/save behavior and palette application remain unverified.
Stage3 stays BLOCKED on native integration/captures; Stage4 is NOT STARTED.
The user requested Stage1 only; no native execution or pilot release is credited.

Stage-boundary debt assessment: no unresolved Stage1 blockers or tracked deferrals.
Authoring selection and verification: local/limbless-pilot-v1/stage1-authoring-v1/.
''' +t[b:]
    spec.write_text(t,encoding='utf-8')
    def link(p):return '/'+p.relative_to(ROOT).as_posix()
    cards=[]
    for group,labels in body_groups.items(): cards.append(f'<article><h2>{html.escape(group.replace("-"," ").title())}</h2><p>Columns: {html.escape(" · ".join(labels))}. Rows: south, east, north.</p><a href="{group}.png"><img src="{group}-small.png" alt="Restored headless directional bodies"></a></article>')
    assets=[('Chain mail',BASE/'equipment/mail-material-fits-v2/index.html',None),('Separate headgear',BASE/'equipment/current-head-fits-v2/index.html',None),('Vibro Blade',BASE/'equipment/current-vibro-fits-v1/index.html',None),('Leather boots',BASE/'equipment/current-boot-fits-v1/index.html',None)]
    for x in v['garments']:
        p=ROOT/x['review_sheet']['path']; assets.append((x['item']+' — '+x['variant'],p,p))
    for x in v['weapons']:
        p=ROOT/x['sheet']['path']; assets.append((x['item']+' — '+x['variant'],p,p))
    for x in v['sandals']:
        p=ROOT/x['sheet']['path']; assets.append(('Sandals — '+x['variant'],p,p))
    for title,p,img in assets:
        cards.append(f'<article><h2><a href="{link(p)}">{html.escape(title)}</a></h2>'+ (f'<a href="{link(p)}"><img src="{link(img)}" alt="{html.escape(title)} directional review"></a>' if img else '<p>Open full and small directional review, editable assets and verification.</p>')+'</article>')
    page='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Stage 1 authoring</title><style>body{background:#142c24;color:#eee;font:16px system-ui;max-width:1280px;margin:auto;padding:24px}a{color:#b5dcfa}article{margin:24px 0;padding:18px;background:#1d392f;border:1px solid #547064}img{max-width:100%;height:auto;background:#203b31}h2{font-size:20px}p{line-height:1.5}</style><h1>Stage 1 — authoring complete</h1><p>20 restored body sets · 60 directional bodies. Closed armless garments, source ownership masks, separate heads/hands and current equipment proofs. Source bodies are unchanged. Runtime integration has not started; the overall pilot remains incomplete.</p><p><a href="asset-catalog.json">Selected asset catalog</a> · <a href="/evidence/limbless-pilot-v1/stage1-current-authoring-verification.json">Current verification</a> · <a href="/evidence/limbless-pilot-v1/stage1-source-fidelity-review.json">Source review</a> · <a href="/docs/limbless-pilot-progress.md">Implementation ledger</a></p>'+''.join(cards)+'</html>'
    (OUT/'index.html').write_text(page,encoding='utf-8')
    print(json.dumps(dict(stage1='COMPLETE',native_acceptance=False,selected_references=len(refs),catalog=ref(OUT/'asset-catalog.json'))))
if __name__=='__main__': main()
