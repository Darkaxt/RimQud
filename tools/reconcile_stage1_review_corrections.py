"""Reconcile reviewed corrections without accepting unsupported footwear."""
from pathlib import Path
import json,hashlib,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from verify_stage1_review_corrections import references
E=ROOT/'evidence/limbless-pilot-v1'
def read(p):return json.loads(p.read_text())
def ref(p):return dict(path=p.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def main():
    original=read(E/'independent-conversion-approval-review.json');hats=read(E/'corrected-headgear-v5-independent-review.json');weapons=read(E/'rimworld-weapon-states-independent-review.json')
    assert len(original['entries'])==53 and not any(x['decision']=='NOT REVIEWED' for x in original['entries'])
    entries=[dict(x,approval_source=ref(E/'independent-conversion-approval-review.json')) for x in original['entries'] if x['decision']=='APPROVED']
    assert len(entries)==32
    for x in hats['entries']:
        assert x['decision']=='APPROVED'
        entries.append(dict(id='headgear/wide-brimmed-hat/'+x['recipient'],decision=x['decision'],reviewed_images=x['reviewed_images'],approval_source=ref(E/'corrected-headgear-v5-independent-review.json')))
    for x in weapons['entries']:
        assert x['decision']=='APPROVED'
        images=x.get('reviewed_full_frames',[])+x.get('reviewed_sheets',[])
        if not images:images=[r for r in x['evidence'] if r['path'].endswith('.png')]
        entries.append(dict(id=('source/' if x['kind']=='weapon_source_conversion' else 'weapon-fit/'+x['recipient']+'/')+x['item'],decision=x['decision'],reviewed_images=[dict(path=r['path'],sha256=r['sha256']) for r in images],approval_source=ref(E/'rimworld-weapon-states-independent-review.json')))
    assert len(entries)==47 and all(x['reviewed_images'] for x in entries)
    found=set();references(entries,found)
    withheld=[x for x in original['entries'] if x['kind']=='withdrawn-footwear'];assert len(withheld)==6
    current=dict(state='SUPPORTED_SELECTION_APPROVED_FOOTWEAR_WITHHELD',stage1_complete=False,approved=47,withheld=6,unreviewed=0,entries=entries,withheld_footwear=withheld,limits=['Authoring-only approvals; Stage2 has not started.','Six required footwear fits cannot pass until actual anatomy or an explicitly accepted support exists. They remain excluded, not approved.'],verification=ref(E/'stage1-review-corrections-verification.json'),hat_native_reopen=ref(E/'hat-corrected-native-reopen.json'))
    cp=E/'stage1-current-independent-approval.json';cp.write_text(json.dumps(current,indent=2)+'\n')
    p=E/'implementation-ledger.json';d=read(p)
    pending={'SOURCE-ALL','INDEPENDENT-CONVERSION-APPROVAL','ITEM-SANDALS-FIT','ITEM-LEATHER-BOOTS-FIT'}
    for r in d['requirements']:
        if r['stage']!=1:continue
        if r['id'].startswith('POSE-'):
            r['acceptance']=r['acceptance'].replace('both poses reviewed','ordinary rest, drafted carry and active aim reviewed')
        if r['id'].startswith('BODY-') and r['id'].endswith('-REVIEW'):
            r['acceptance']=r['acceptance'].replace('independent review only when explicitly authorized and permitted; ','')
        if r['id'] in pending:
            r['status']='BLOCKED';r['remaining']='Six unsupported footwear fits remain withheld and unapproved. Actual supporting anatomy or an explicitly accepted support/attachment is required before those fits and the complete Stage1 approval gate can pass.'
            r['blockers']=[dict(requirement=r['id'],kind='external',reason='The current accepted bodies have no supporting feet/lower legs, and no replacement support design is specified/accepted. The user prohibits rendering shoes on stumps/knees or inventing anatomy.',resolution='Provide/select actual supporting anatomy or an explicitly accepted attachment, then fit and independently approve the six footwear recipients; alternatively an explicit user scope revision can remove that requirement.',dependent_work='Footwear fit approval, complete Stage1 source/approval gate and ordinary Stage2 advancement.')]
        elif r['status']!='COMPLETE':
            r['status']='COMPLETE';r['remaining']='';r['blockers']=[]
        if cp.relative_to(ROOT).as_posix() not in r['evidence']:r['evidence'].append(cp.relative_to(ROOT).as_posix())
        if 'WIDE-BRIMMED-HAT' in r['id'] or r['id']=='HEAD-PARENT-FIT':
            for evidence in ['evidence/limbless-pilot-v1/corrected-headgear-v5-independent-review.json','evidence/limbless-pilot-v1/hat-corrected-native-reopen.json','local/limbless-pilot-v1/equipment/current-head-fits-v5/receipt.json']:
                if evidence not in r['evidence']:r['evidence'].append(evidence)
    for stage in d['stages']:
        if stage['id']==1:stage['status']='BLOCKED'
        if stage['id']==2:assert stage['status']=='NOT STARTED'
    d['active_stage']=None
    d['stage1_reconciliation']=dict(status='BLOCKED',approved_conversions=47,withheld_footwear_fits=6,unreviewed=0,evidence=ref(cp),reason='Supported corrections are independently approved. Six footwear fits lack required actual support; no anatomy invented. User requested pause before Stage2.',refactoring_assessment='No current-acceptance refactor identified. Offline native authoring helpers retain explicit source contracts; no runtime infrastructure introduced.',native_acceptance=False)
    p.write_text(json.dumps(d,indent=2)+'\n')
    spec=ROOT/'docs/limbless-pilot-spec.md';text=spec.read_text();text=text.replace('| 1. Author selected bodies and complete equipment sets | ACTIVE |','| 1. Author selected bodies and complete equipment sets | BLOCKED |')
    heading='### 2026-10-23 — reviewed corrections and remaining footwear support'
    if heading not in text:text+='\n\n'+heading+'\n\nFull 53-entry independent review is finished with no unreviewed entries. The current supported 47-entry selection is independently approved after hat v5 and weapon-state corrections. Hat review includes the native enlarged sprite, explicit dark crown-base band and user-supplied fedora structure reference; corrected crown/proxy clearance and rounded cord are verified. Weapon contracts/proofs distinguish rest, drafted carry and target-driven active aim with source-axis calibration and separate main/support grips. All 60 body PNG hashes are unchanged. Six unsupported footwear fits remain withheld and unapproved; the complete Stage1 gate remains BLOCKED pending actual supporting anatomy or an explicitly accepted attachment. This is not a tracked deferral or stage completion. No supporting anatomy has been invented. Stage2 is NOT STARTED and execution stops before it as requested.\n'
    spec.write_text(text)
    lines=['# Limbless pilot progress','','Stage1 is **BLOCKED** solely on footwear support/approval. The supported 47-conversion selection is independently approved; six unsupported footwear fits are withheld, zero entries unreviewed. Stage2 is **NOT STARTED** and the user requested a pause before it. No runtime/game acceptance is claimed.','','| Stage | Status | Satisfied | Remaining / blockers |','| --- | --- | --- | --- |']
    for stage in d['stages']:
        rows=[r for r in d['requirements'] if r['stage']==stage['id']];done=sum(r['status']=='COMPLETE' for r in rows)
        remaining=', '.join(r['id'] for r in rows if r['status']!='COMPLETE')
        lines.append(f"| {stage['id']}. {stage['name']} | {stage['status']} | {done}/{len(rows)} assigned acceptance rows | {remaining or 'None'} |")
    lines+=['','No tracked deferrals. Footwear support is an explicit advancement blocker, not an accepted fit.','','Current evidence: [independent approvals](../evidence/limbless-pilot-v1/stage1-current-independent-approval.json), [correction verification](../evidence/limbless-pilot-v1/stage1-review-corrections-verification.json), [full report](../local/limbless-pilot-v1/stage1-authoring-v1/index.html).','','| Requirement | Stage | Status | Remaining |','| --- | --- | --- | --- |']
    for r in d['requirements']:lines.append(f"| {r['id']} | {r['stage']} | {r['status']} | {r['remaining'].replace('|','/')} |")
    (ROOT/'docs/limbless-pilot-progress.md').write_text('\n'.join(lines)+'\n')
    print('Reconciled47approved /6withheld /0unreviewed; Stage1BLOCKED on support, Stage2NOT STARTED.')
if __name__=='__main__':main()
