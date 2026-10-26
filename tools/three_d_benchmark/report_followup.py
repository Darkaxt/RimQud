"""Verify bound TRELLIS.2 follow-up artifacts and reconcile the existing ranking."""
import json
from pathlib import Path
from trellis_fp8 import EVIDENCE,sha,save

manifest=json.loads((EVIDENCE/'manifest.json').read_text())
fixtures=[]
for body,label,review_name in [
    ('human','retire-flows-three-view-v4','review-human-trellis2-fp8-three-view.json'),
    ('sheeptaur','isolated-decode-v6','review-sheeptaur-trellis2-fp8-followup.json'),
    ('dromad','isolated-decode-v6','review-dromad-trellis2-fp8-followup.json')]:
    key=f'{body}/trellis2-fp8/{label}';attempt=manifest['attempts'][key]
    assert attempt['state']=='EXPORTED' and attempt['complete_candidate']
    artifact=Path(attempt['path'])/'artifact'
    proof=json.loads((artifact/'proof/proof.json').read_text())
    review=json.loads((EVIDENCE/review_name).read_text())
    digest=sha(artifact/'mesh.glb')
    assert digest==proof['mesh_sha256']==review['mesh_sha256']
    assert proof['geometry_only'] and len(proof['renders'])==8
    assert {Path(p).resolve() for p in proof['renders']}=={Path(p).resolve() for p in review['inspected']['geometry_only_renders']}
    assert all(Path(p).is_file() for p in proof['renders'])
    assert (artifact/'inspection.blend').is_file()
    for view in ('south','east','north'):
        item=manifest['inputs'][body][view]
        assert sha(item['path'])==sha(item['source'])==item['sha256']
        assert len({Path(item['path']).resolve(),Path(item['source']).resolve()} &
                   {Path(p).resolve() for p in review['inspected']['source_drawings']})==1
    scores=review['scores']
    assert sum(scores[k]['score'] for k in ('silhouette_proportions','anatomical_volumes','continuity_novel_angles','unwanted_invented_geometry'))==scores['total']
    chain=[attempt];cursor=attempt
    while cursor.get('continuation'):
        continuation=cursor['continuation'];cursor=manifest['attempts'][continuation['attempt']]
        assert sha(Path(cursor['path'])/'artifact/structured-latent.pt')==continuation['latent_sha256']
        chain.append(cursor)
    results=[a['result'] for a in chain]
    assert all(r['all_descendants_exited'] for r in results)
    assert all(r['ram_limit_bytes']==r['vram_limit_bytes']==10_000_000_000 for r in results)
    peaks={k:max(r[k] for r in results) for k in ('peak_private_sum','peak_working_set_sum','peak_sampled_dedicated_gpu','peak_job_committed_bytes')}
    assert peaks['peak_private_sum']<=10_000_000_000 and peaks['peak_sampled_dedicated_gpu']<=10_000_000_000
    if body=='sheeptaur':
        legs=json.loads((artifact/'leg-audit/proof.json').read_text())
        assert legs['mesh_sha256']==digest and legs['geometry_unchanged']
        assert len(legs['renders'])==4 and all(Path(p).is_file() for p in legs['renders'])
    fixtures.append({'body':body,'attempt':key,'artifact':str(artifact),'mesh_sha256':digest,
        'score':scores['total'],'refinement_hours':review['refinement_hours'],'review':str(EVIDENCE/review_name),
        'duration_seconds_including_parent':sum(r['duration_seconds'] for r in results),
        'peaks':peaks,'ready_for_fitting':review.get('ready_garment_fitting_verified',False)})

mean=sum(f['score'] for f in fixtures)/3
selection_path=EVIDENCE/'selection.json';selection=json.loads(selection_path.read_text())
assert selection['winner']=={'primary':'triposg','fallback':'reconviagen-v05'}
# Reuse the verified prior aggregates, then reconcile the complete report below.
prior=json.loads((EVIDENCE/'verified-results.json').read_text())
ranking=[(r['candidate'],r['mean_score']) for r in prior['aggregate_ranking'] if r['candidate']!='trellis2-fp8']
ranking.append(('trellis2-fp8',mean))
ranking.sort(key=lambda item:-item[1])
assert [r[0] for r in ranking[:2]]==['triposg','reconviagen-v05'],'New evidence changes selection; reconcile explicitly before publishing'
if 'trellis2-fp8' not in selection['aggregate_candidates']:selection['aggregate_candidates'].append('trellis2-fp8')
selection['followup_20261026']={'authority':'User authorized remaining TRELLIS.2 and Hi3D v1.0 tests',
    'trellis_scores':{f['body']:f['score'] for f in fixtures},'trellis_mean':mean,
    'decision':'Default and fallback unchanged. Raw TRELLIS.2 Sheeptaur visually rejected by user; scores are retained as independent estimates, not fitting approval.',
    'hi3d_v1_scope':'Separate refinement evaluation; not a coarse-generator average'}
save(selection_path,selection)
feedback=json.loads((EVIDENCE/'user-trellis2-sheeptaur-rejection.json').read_text())
assert feedback['mesh_sha256']==fixtures[1]['mesh_sha256'] and not feedback['raw_mesh_visually_accepted']
hi3d_report=EVIDENCE.parent/'hi3d-v1-followup/verified-results.json'
hi3d=json.loads(hi3d_report.read_text()) if hi3d_report.is_file() else None
hi3d_status=hi3d['experiment_status'] if hi3d else 'NOT STARTED'
record={'schema':'rimqud.benchmark-followup.v1','trellis_status':'COMPLETE','hi3d_v1_status':hi3d_status,
    'hi3d_verified_results':str(hi3d_report) if hi3d else None,
    'fixtures':fixtures,'trellis_mean':mean,'selection':selection['winner'],
    'user_sheeptaur_rejection':feedback,'production_approved':False,
    'resource_note':'Parent sampling and fresh decode are sequential measured jobs; maxima are not summed. Raw native job peak can include a denied allocation. Dedicated GPU use is sampled, not an exhaustive high-water mark.'}
save(EVIDENCE/'followup-20261026.json',record)
lines=['# Remaining model tests — 2026-10-26','',f'TRELLIS.2: COMPLETE. Hi3D v1.0 experiment: {hi3d_status}.',
    '', '| Fixture | Score /100 | Estimated remaining cleanup | Private RAM peak | Sampled dedicated GPU | Total time |',
    '|---|---:|---|---:|---:|---:|']
for f in fixtures:
    h=f['refinement_hours'];p=f['peaks']
    lines.append(f"| {f['body']} | {f['score']} | {h['minimum']}-{h['maximum']} h | {p['peak_private_sum']/1e9:.2f} GB | {p['peak_sampled_dedicated_gpu']/1e9:.2f} GB | {f['duration_seconds_including_parent']:.1f} s |")
lines += ['',f'Three-fixture mean: {mean:.1f}/100. TripoSG remains the default (76.7); ReconViaGen remains the sole execution-failure fallback (73.0).',
    '', 'The user rejects the raw TRELLIS.2 Sheeptaur appearance. Four principal animal legs do not excuse invented human arms, chest strips and plated wool. Its independent score is preserved; no raw fitting approval is implied.',
    '', 'The initial Sheeptaur run failed during sparse-convolution decoding near its job commitment ceiling. Its exact saved latent exported in a fresh decoder process. Dromad used this same split deliberately; neither result was resampled or sculpted.',
    '',record['resource_note'],'']
for f in fixtures:
    artifact=Path(f['artifact'])
    lines += [f"## {f['body'].title()}",f"[Review](<{f['review']}>) · [GLB](<{(artifact/'mesh.glb').as_posix()}>) · [Blender scene](<{(artifact/'inspection.blend').as_posix()}>)",'']
if hi3d:
    lines += ['## Hi3D v1.0 refinement', '',
        'All three native512 meshes exported and independently reviewed. No net improvement in clothing-fitting utility or cleanup effort was established. Scores before/after: human79/72, Sheeptaur79/74, Dromad72/58. These refinement comparisons are separate from generator ranking.', '',
        'With RAM uncapped, human1024 sampling completed but native VAE decoding exceeded the retained10GB VRAM limit. Fresh VAE-only decoding of the saved latent also exceeded it at10.17GB; no final1024 mesh or quality score exists. Quantized Apple-only transformer releases were found, but no usable NVIDIA Windows replacement was verified.', '',
        f"[Hi3D measured results and release search](<{(hi3d_report.parent/'REPORT.md').as_posix()}>)", '']
(EVIDENCE/'FOLLOWUP-20261026.md').write_text('\n'.join(lines),encoding='utf-8')
print(json.dumps({'trellis_mean':mean,'fixtures':[{k:f[k] for k in ('body','score','peaks')} for f in fixtures],'selection':selection['winner']}))
