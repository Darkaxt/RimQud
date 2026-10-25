"""Reconcile actual exported meshes, immutable telemetry and independent reviews."""
import hashlib
import json
from pathlib import Path

REPO=Path(__file__).resolve().parents[2]
EVIDENCE=REPO/'evidence/limbless-pilot-v1/3d-benchmark-recovery-v1'


def sha(path):
    with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def link(label,path):return f'[{label}](<{Path(path).as_posix()}>)'


def main():
    record=json.loads((EVIDENCE/'manifest.json').read_text())
    attempts=record['attempts']
    for views in record['inputs'].values():
        for item in views.values():
            assert sha(item['path'])==item['sha256'],'Bound source changed'
            assert sha(item['source'])==item['sha256'],'Approved source changed'
    reviews={}
    for path in sorted(EVIDENCE.glob('review-*.json')):
        review=json.loads(path.read_text());prior=reviews.get(review['mesh_sha256'])
        if prior is None or review.get('assessment_revision',1)>prior[1].get('assessment_revision',1):
            reviews[review['mesh_sha256']]=(path,review)
    selected={}
    for key,attempt in attempts.items():
        if attempt['state'] in ('EXPORTED','INTERMEDIATE_EXPORTED') and not attempt.get('invalid_configuration'):
            body,candidate=key.split('/')[:2]
            protocol=attempt.get('protocol','single_image_baseline' if candidate=='triposr' else 'unknown')
            profile=attempt.get('resource_profile','benchmark_10GB')
            selected[(body,candidate,protocol,profile)]=(key,attempt)
    rows=[];sections={}
    for (body,candidate,protocol,profile),(key,attempt) in sorted(selected.items()):
        artifact=Path(attempt['path'])/'artifact';mesh=artifact/'mesh.glb'
        assert mesh.is_file(),'Successful model process has no mesh'
        mesh_sha=sha(mesh)
        chain=[attempt];cursor=attempt
        while cursor.get('continuation'):
            parent=attempts[cursor['continuation']['attempt']]
            continuation=cursor['continuation']
            if 'mesh_sha256' in continuation:
                assert sha(continuation['mesh_path'])==continuation['mesh_sha256'],'Coarse mesh drift'
            else:
                latent=Path(cursor['result']['argv'][cursor['result']['argv'].index('--resume-latent')+1])
                assert sha(latent)==continuation['latent_sha256'],'Latent drift'
            chain.append(parent);cursor=parent
        results=[a['result'] for a in chain]
        assert all(r['all_descendants_exited'] for r in results),'Owned model process remains'
        metrics={name:max(r[name] for r in results) for name in [
            'peak_private_sum','peak_working_set_sum','peak_sampled_dedicated_gpu','peak_job_committed_bytes']}
        if profile=='uncapped':
            own_result=attempt['result']
            assert all(own_result[k] is None for k in ('ram_limit_bytes','vram_limit_bytes','native_job_commit_limit_bytes'))
        else:
            assert all(metrics[k]<=10_000_000_000 for k in metrics if k!='peak_job_committed_bytes')
        seconds=sum(r['duration_seconds'] for r in results)
        proof_path=artifact/'proof/proof.json';verified=False
        if proof_path.exists():
            proof=json.loads(proof_path.read_text())
            assert proof['mesh_sha256']==mesh_sha and proof['geometry_only']
            assert len(proof['renders'])==8 and all(Path(p).is_file() for p in proof['renders'])
            assert (artifact/'inspection.blend').is_file()
            verified=True
        pair=reviews.get(mesh_sha);review=pair[1] if pair else None
        if review:
            inspected=review['inspected']
            reviewed_renders=inspected.get('geometry_only_renders',inspected.get('original_size_geometry_only_renders',[]))
            assert verified and len(reviewed_renders)==8
            review_root=Path(inspected.get('artifact_root',artifact))
            if all(Path(p).parent==Path('.') for p in reviewed_renders):
                # Legacy reviews list filenames relative to their explicit proof.
                reviewed_proof=Path(inspected['proof']).resolve()
                assert reviewed_proof==proof_path.resolve(), 'Review proof belongs to another artifact'
                review_root=reviewed_proof.parent
            reviewed_paths={(Path(p) if Path(p).is_absolute() else review_root/p).resolve() for p in reviewed_renders}
            expected_paths={Path(p).resolve() for p in proof['renders']}
            assert reviewed_paths==expected_paths, (key, 'Review must cover this exact artifact', sorted(map(str,reviewed_paths-expected_paths)))
            assert all(p.is_file() for p in reviewed_paths)
            assert len(review['inspected']['source_drawings'])==3
            # Both the original drawing and its hash-verified benchmark copy
            # identify the same approved view. Reviewers may inspect either.
            reviewed_sources={Path(p).resolve() for p in inspected['source_drawings']}
            for view in ['south','east','north']:
                bound=record['inputs'][body][view]
                assert len(reviewed_sources & {Path(bound[name]).resolve() for name in ['source','path']})==1, 'Review must cover each bound source view exactly once'
            if inspected.get('additional_geometry_renders'):
                extra_proof=json.loads((artifact/inspected['additional_proof']).read_text())
                assert extra_proof['mesh_sha256']==mesh_sha and extra_proof['geometry_unchanged']
                extra_paths={(artifact/p).resolve() for p in inspected['additional_geometry_renders']}
                assert extra_paths=={Path(p).resolve() for p in extra_proof['renders']}
                assert all(p.is_file() for p in extra_paths)
        score=review['scores']['total'] if review else None
        hours=review.get('refinement_hours') if review else None
        protocol=attempt.get('protocol','single_image_baseline' if candidate=='triposr' else 'unknown')
        row={'body':body,'candidate':candidate,'attempt':key,'protocol':protocol,
             'resource_profile':profile,
             'complete_candidate':attempt.get('complete_candidate',True),
             'mesh_sha256':mesh_sha,'metrics':metrics,'duration_seconds_including_parent':seconds,
             'proof_verified':verified,'independent_review':str(pair[0]) if pair else None,
             'score':score,'accepted':review['accepted'] if review else None,'refinement_hours':hours,
             'acceptance_scope':review.get('acceptance_scope') if review else None,
             'ready_garment_fitting_verified':review.get('ready_garment_fitting_verified',False) if review else False,
             'production_approved':review.get('production_approved',False) if review else False,
             'replacement_hours':review.get('replacement_hours') if review else None}
        user_design=None
        acceptance_path=EVIDENCE/'user-sheeptaur-triposg-design-acceptance.json'
        if acceptance_path.exists():
            acceptance=json.loads(acceptance_path.read_text())
            if acceptance['mesh_sha256']==mesh_sha:
                user_design=acceptance;row['user_design_acceptance']=str(acceptance_path)
        rows.append(row)
        orientation=(review or {}).get('orientation') or (review or {}).get('inspected',{}).get('orientation') or {}
        front=orientation.get('front') or orientation.get('likely_front') or ('000' if candidate=='triposr' else '270')
        section=[f'## {body.title()} — {candidate}',
                 f"Protocol: {protocol}. Score: {score if score is not None else 'awaiting review'}/100.",
                 link('Mesh GLB',mesh)+' · '+link('Rotatable Blender inspection',artifact/'inspection.blend')]
        if profile=='uncapped':
            section += ['**Uncapped extension; excluded from the10GB ranking.** No configured RAM/VRAM limits. '
                        f"Own run{attempt['result']['duration_seconds']:.1f}s; chain{seconds:.1f}s; "
                        f"sampled peak private{metrics['peak_private_sum']/1e9:.2f}GB/dedicatedGPU{metrics['peak_sampled_dedicated_gpu']/1e9:.2f}GB. "
                        'Physical hardware limits and measurement qualifications still apply.']
        if not row['complete_candidate']:
            section += ['**Intermediate only.** This is ReconViaGen\'s native VGGT/DINOv2 coarse geometry, not a completed full hybrid result. It is excluded from completed-candidate ranking.']
        user_coarse_path=EVIDENCE/'user-human-reconviagen-coarse-assessment.json'
        if user_coarse_path.exists():
            user_coarse=json.loads(user_coarse_path.read_text())
            if user_coarse['mesh_sha256']==mesh_sha:
                row['user_visual_assessment']=str(user_coarse_path)
                section += ['**User visual assessment: promising overall volume from the supplied oblique view; pants fitting requires correction.** '+user_coarse['decision']+' '+user_coarse['acceptance_scope'],
                            '**Pants fitting blocker:** '+user_coarse['pants_fitting_blocker'],
                            '**User priority:** '+user_coarse['priority_decision'],
                            link('User assessment and required cleanup',user_coarse_path)]
        if user_design:
            section += ['**User visual assessment: retain this design candidate, including its upper-back wool.** '+user_design['assessment_reconciliation'],
                        link('User design acceptance',acceptance_path)]
        for rejection_path in EVIDENCE.glob('user-human-spar3d*-rejection.json'):
            rejection=json.loads(rejection_path.read_text())
            if rejection['mesh_sha256']==mesh_sha:
                row['user_rejection']=str(rejection_path)
                section += ['**User assessment: rejected.** '+rejection['decision'],link('User rejection',rejection_path)]
        if review:
            label='Current independent design assessment' if review.get('assessment_revision',1)>1 else 'Independent source-fidelity review'
            section += [review['decision'],link(label,pair[0])]
        if review and review.get('scoring_note'):section += [review['scoring_note']]
        if body=='sheeptaur' and mesh_sha=='b7fa3ca6a67b9b8cfd524bb5322bd33affa3295fcaa6ad0a96b31e2e922be0c5':
            section += ['**Primary anatomy failure: six legs instead of four.** The user identified three leg positions along each side. This rejects the fitting base regardless of its aggregate score.',
                        link('User correction',EVIDENCE/'user-sheeptaur-six-leg-finding.json')]
        if verified:
            section += [f'![Front geometry](<{(artifact/f"proof/azimuth-{front}.png").as_posix()}>)',
                        f'![Oblique geometry](<{(artifact/"proof/azimuth-315.png").as_posix()}>)']
        section += ['Source views: '+ ' · '.join(link(view,record['inputs'][body][view]['path'])
                                               for view in ['south','east','north'])]
        sections[(body,candidate,protocol,profile)]='\n\n'.join(section)
    rows.sort(key=lambda r:({'human':0,'sheeptaur':1,'dromad':2}[r['body']],
                           -(r['score'] if r['score'] is not None else -1),r['candidate']))
    uncapped_rows=[r for r in rows if r['resource_profile']=='uncapped']
    intermediate_rows=[r for r in rows if not r['complete_candidate'] and r['resource_profile']!='uncapped']
    rows=[r for r in rows if r['complete_candidate'] and r['resource_profile']!='uncapped']
    cumulative={}
    for key,attempt in attempts.items():
        candidate=key.split('/')[1]
        cumulative[candidate]=cumulative.get(candidate,0)+attempt.get('result',{}).get('duration_seconds',0)
    access=json.loads((EVIDENCE/'access-status.json').read_text())
    dino_ready=access['dinov3'].get('weights_downloaded',False) and access['dinov3'].get('checkpoint_access_confirmed',False)
    reviewed_human={row['candidate'] for row in rows if row['body']=='human' and row['independent_review']}
    selection_path=EVIDENCE/'selection.json'
    selection=json.loads(selection_path.read_text(encoding='utf-8')) if selection_path.exists() else None
    aggregates=[]
    status='ACTIVE'
    if selection:
        assert selection['status']=='COMPLETE' and not selection['remaining_benchmark_requirements']
        assert reviewed_human=={'triposg','pixal3d','spar3d','hi3dgen','triposr','reconviagen-v05','trellis2-fp8'}
        assert all(r['proof_verified'] and r['independent_review'] for r in rows+intermediate_rows+uncapped_rows)
        assert all(a['state'] in ('EXPORTED','INTERMEDIATE_EXPORTED','FAILED') for a in attempts.values())
        assert all(a['result']['all_descendants_exited'] for a in attempts.values() if a.get('result'))
        assert selection['schema']=='rimqud.3d-benchmark-selection.v2'
        pool=rows+[r for r in uncapped_rows if r['complete_candidate']]
        for candidate in selection['aggregate_candidates']:
            fixtures=[]
            for body in ('human','sheeptaur','dromad'):
                matches=[r for r in pool if r['candidate']==candidate and r['body']==body]
                assert len(matches)==1, 'Aggregate must bind one reviewed full export per fixture'
                fixture=matches[0]
                assert fixture['score'] is not None and fixture['independent_review'] and fixture['proof_verified']
                fixtures.append(fixture)
            hours=[r['refinement_hours'] or r['replacement_hours'] for r in fixtures]
            assert all(hours), 'Do not invent missing refinement estimates'
            aggregates.append({'candidate':candidate,'mean_score':sum(r['score'] for r in fixtures)/3,
                'mean_refinement_hours':{bound:sum(h[bound] for h in hours)/3 for bound in ('minimum','maximum')},
                'mean_observed_seconds':sum(r['duration_seconds_including_parent'] for r in fixtures)/3,
                'peak_private_sum':max(r['metrics']['peak_private_sum'] for r in fixtures),
                'peak_sampled_dedicated_gpu':max(r['metrics']['peak_sampled_dedicated_gpu'] for r in fixtures),
                'fixtures':[{k:r[k] for k in ('body','attempt','mesh_sha256','resource_profile','score','accepted')} for r in fixtures]})
        aggregates.sort(key=lambda r:-r['mean_score'])
        assert selection['winner']=={'primary':aggregates[0]['candidate'],'fallback':aggregates[1]['candidate']}
        status='COMPLETE'
    pending=[name for name in ('pixal3d','reconviagen-v05','trellis2-fp8') if name not in reviewed_human]
    remaining_models=(('Official DINOv3 access and checkpoint are verified. '
                       +('Complete human geometry and independent review remain required for: '+', '.join(pending)+'. ' if pending else 'All required human pipelines have geometry and independent review. ')
                       +'Required species challenges and final comparison remain to reconcile.')
                      if dino_ready else 'Pixal3D, ReconViaGen and TRELLIS.2 await verified official DINOv3 checkpoint access and complete generation.')
    summary={'status':status,'parent_stage':1,'parent_stage_status':'ACTIVE','exports':rows,'access':access,
             'uncapped_extension_exports':uncapped_rows,
             'aggregate_ranking':aggregates,
             'intermediate_exports':intermediate_rows,
             'invalid_configuration_attempts':{k:a['invalid_configuration'] for k,a in attempts.items() if a.get('invalid_configuration')},
             'cumulative_corrective_seconds_by_candidate':cumulative,
             'winner':selection['winner'] if selection else None,
             'selection':selection,
             'remaining':('No benchmark acceptance work remains. Selected meshes still require the separately scoped authoring/fitting work; parent Stage1 remains ACTIVE.' if selection else f"SPAR3D human geometry failed under both experimental joint-core three-view and documented front-only protocols; its Sheeptaur baseline also failed volumetric reconstruction. No further SPAR3D trials planned. {remaining_models} {sum(bool(r['independent_review']) for r in rows)} of {len(rows)} current selected exports have independent reviews.")}
    (EVIDENCE/'verified-results.json').write_text(json.dumps(summary,indent=2))
    table=['| Body | Model / protocol | Score | Refinement | Private RAM / dedicated VRAM* | Time |',
           '|---|---|---:|---|---|---:|']
    for row in rows:
        h=row['refinement_hours'];replacement=row['replacement_hours']
        hours=(f"{h['minimum']}–{h['maximum']} h" if h else
               f"replace: {replacement['minimum']}–{replacement['maximum']} h" if replacement else 'pending')
        m=row['metrics'];score=row['score'] if row['score'] is not None else 'pending'
        table.append(f"| {row['body']} | {row['candidate']} / {row['protocol']} | {score} | {hours} | "
                     f"{m['peak_private_sum']/1e9:.2f} / {m['peak_sampled_dedicated_gpu']/1e9:.2f} GB | {row['duration_seconds_including_parent']:.1f}s |")
    aggregate_table=['| Generator | Human | Sheeptaur | Dromad | Mean /100 | Mean estimated cleanup |',
                     '|---|---:|---:|---:|---:|---|']
    for item in aggregates:
        scores=[str(r['score']) for r in item['fixtures']];hours=item['mean_refinement_hours']
        aggregate_table.append(f"| {item['candidate']} | {' | '.join(scores)} | {item['mean_score']:.1f} | {hours['minimum']:.1f}-{hours['maximum']:.1f} h |")
    text=[f'# Three-view reconstruction benchmark — {status}',
          'Stage1 remains ACTIVE. These are experimental reconstructions, not approved production fitting meshes. The user-adjusted TripoSG Sheeptaur is accepted as an experimental authoring candidate; ready garment fitting and production approval remain unverified.',
          (selection['decision']+'\n\n'+selection['limitations'] if selection else 'No final benchmark winner has been selected.'),
          *(['\n'.join(aggregate_table),selection['new_shape_policy']+'\n\n'+selection['fallback_trigger'],
             'Aggregate includes the authorized uncapped ReconViaGen Sheeptaur full export. It is separate from the original budgeted table below; fixture rejection findings remain unchanged.'] if aggregates else []),
          '\n'.join(table),
          '*Sampled process-tree maxima; dedicated VRAM is not an instantaneous hard quota. Native private-commit enforcement and all-descendant exit were checked. Raw OS job peak can include denied allocations. Times include the parent run when decoding continued a saved latent; earlier exploratory repairs are recorded separately.',
          ('DINOv3: authenticated official checkpoint access confirmed and CLI download independently size/SHA256 verified. The shared access blocker is resolved; native complete-model exports are included below.' if dino_ready else 'DINOv3: repository-author approval was pending at the last successful authenticated check; later access failures did not establish new approval or denial.')+' SPAR3D: official checkpoint independently hash-verified and human geometry exported under both recorded protocols. Failed runs remain in manifest.json and their persistent directories.',
          'Earlier TripoSG fragment outputs used a generic scheduler instead of the checkpoint-declared custom scheduler, whose flow update has the opposite sign. Those artifacts and reviews are preserved, but excluded from model-quality ranking. The corrected scheduler is verified by triposg-scheduler-audit.json; the table includes fresh corrected runs.',
          *[sections[(r['body'],r['candidate'],r['protocol'],r['resource_profile'])] for r in rows],
          *(['# Native pipeline intermediates — excluded from final ranking',
             *[sections[(r['body'],r['candidate'],r['protocol'],r['resource_profile'])] for r in intermediate_rows]] if intermediate_rows else []),
          *(['# Uncapped Sheeptaur extension — separate from10GB benchmark',
             link('Extension outcome and recommendation',EVIDENCE/'uncapped-sheeptaur.md'),
             *[sections[(r['body'],r['candidate'],r['protocol'],r['resource_profile'])] for r in uncapped_rows]] if uncapped_rows else [])]
    (EVIDENCE/'REPORT.md').write_text('\n\n'.join(text)+'\n',encoding='utf-8')
    print(json.dumps({'exports_verified':len(rows),'all_exports_reviewed':all(r['independent_review'] for r in rows),
                      'intermediate_exports_verified':len(intermediate_rows),
                      'all_intermediates_reviewed':all(r['independent_review'] for r in intermediate_rows),
                      'uncapped_exports_verified':len(uncapped_rows),
                      'all_uncapped_exports_reviewed':all(r['independent_review'] for r in uncapped_rows),
                      'status':status,'report':str(EVIDENCE/'REPORT.md')}))


if __name__=='__main__':main()
