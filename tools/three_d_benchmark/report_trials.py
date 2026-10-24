"""Reconcile the actual sequential trial evidence; never invent quality scores."""
import ast
from pathlib import Path
import hashlib
import json
import subprocess
import psutil
from trials import ROOT,OUT,EVIDENCE,REPO,SCRATCH,sha


def main():
    manifest_path=EVIDENCE/'manifest.json'
    manifest=json.loads(manifest_path.read_text())
    review=json.loads((EVIDENCE/'review-human-outcomes.json').read_text())
    assert review['mesh_inventory']['mesh_glb_count']==0
    assert not review['accepted'] and not review['B10']['eligible_for_quality_ranking']
    verified=[]
    metrics=[]
    for body,views in manifest['inputs'].items():
        for view,binding in views.items():
            assert sha(binding['path'])==binding['sha256']==sha(binding['source'])
    for key,attempt in manifest['attempts'].items():
        assert attempt['state']=='FAILED'
        for item in attempt.get('setup_history',[])+[attempt]:
            path=Path(item['path'])
            result=json.loads((path/'result.json').read_text())
            assert result==item['result'] and result['all_descendants_exited']
            assert result['exit_code']!=0 and not list(path.rglob('*.glb'))
            for pid in result['seen_pids']:
                if psutil.pid_exists(pid):
                    # PID reuse cannot establish an original consumer. Verify
                    # that no currently live PID still runs our exact worker.
                    process=psutil.Process(pid)
                    assert 'trial_worker.py' not in ' '.join(process.cmdline())
                    assert str(OUT/'code') not in ' '.join(process.cmdline())
            if item.get('worker_source'):
                assert sha(item['worker_source'])==item['worker_sha256']
            verified.append(str(path/'result.json'))
        r=attempt['result']
        metrics.append({'candidate':key.split('/')[1], 'body':'human', 'outcome':'FAILED_NO_MESH',
            'seconds':r['duration_seconds'],'sampled_private_GB':r['peak_private_sum']/1e9,
            'sampled_resident_GB':r['peak_working_set_sum']/1e9,
            'sampled_dedicated_GPU_GB':r['peak_sampled_dedicated_gpu']/1e9,
            'raw_job_peak_GB':r['peak_job_committed_bytes']/1e9,
            'raw_peak_may_include_denied_requests':True,'score':None,'refinement_hours':None})
    access=json.loads((EVIDENCE/'access.json').read_text())
    assert all(not v['accessible'] and v['status']==401 for v in access['access'].values())
    setup=json.loads((EVIDENCE.parent/'3d-benchmark-setup-v1/preparation.json').read_text())
    revisions={}
    for key,candidate in setup['candidates'].items():
        actual=subprocess.check_output(['git','-C',candidate['source'],'rev-parse','HEAD'],text=True).strip()
        assert actual==candidate['revision']
        revisions[key]=actual
    for script in Path(__file__).parent.glob('*.py'):
        ast.parse(script.read_text(encoding='utf-8'),filename=str(script))
    audit=json.loads((EVIDENCE/'allocation-audit/audit.json').read_text())
    assert audit['exit_code']==0 and audit['all_descendants_exited']
    assert audit['limit_readback']['limit']<=9_900_000_000
    assert audit['peak_job_committed_bytes']>audit['ram_limit_bytes']
    cleanup=json.loads((EVIDENCE/'cleanup.json').read_text())
    assert cleanup['state']=='applied' and not SCRATCH.exists()
    manifest.update(state='BLOCKED',available_human_trials_finished=True,
        quality_ranking=[],species_trials_started=False,
        blocked_criteria=['B07','B09','B10'],
        blockers=[
            {'criterion':'B07/B09/B10','type':'trial outcome',
             'reason':'No exported human mesh from the three accessible candidates',
             'resolution':'A successful mesh under unchanged limits from an accessible candidate and a recorded new trial recipe',
             'dependent_work':'Anatomical scoring, refinement estimate, ranking and species comparison'},
            {'criterion':'B06/B07/B09/B10','type':'external access',
             'reason':'Official gated checkpoint HEAD returns401 for SPAR3D and DINOv3',
             'resolution':'User account receives official access; no gated terms accepted by the agent',
             'dependent_work':'Remaining four candidate trials and a complete comparison'}])
    manifest_path.write_text(json.dumps(manifest,indent=2))
    result={'schema':'rimqud.3d-trial-verification.v1','state':'BLOCKED',
            'verified_inputs':9,'verified_attempt_results':verified,'source_revisions':revisions,
            'limits_unchanged':True,'no_geometry_exports':True,'no_owned_trial_processes_remain':True,
            'full_benchmark_complete':False,'scratch_cleanup_verified':True,
            'metrics':metrics,'independent_review':str(EVIDENCE/'review-human-outcomes.json'),
            'criteria':{'B01':'verified exact shared front per body; side/back reserved',
                        'B02':'pinned preparation sources and checkpoints retained; NiRNE missing artifacts repaired',
                        'B03':'limits applied; all attempts failed; no successful compliance/quality pass',
                        'B04':'native and sampled accounting retained with denied-allocation peak caveat',
                        'B05':'existing six-check audit plus actual large-denial diagnostic',
                        'B06':'available attempts retained; four candidates blocked by access',
                        'B07':'BLOCKED: no mesh','B08':'resume recorded','B09':'BLOCKED: no mesh to score',
                        'B10':'BLOCKED: no successful generator to rank or transfer'}}
    (EVIDENCE/'verification.json').write_text(json.dumps(result,indent=2))
    rows='\n'.join(f"| {m['candidate']} | {m['seconds']:.1f} | {m['sampled_private_GB']:.2f} | {m['sampled_resident_GB']:.2f} | {m['sampled_dedicated_GPU_GB']:.2f} | No mesh |" for m in metrics)
    report=f'''# 3D reconstruction trial report v1

**BLOCKED: no candidate can yet be selected.** Three accessible candidates were
tested sequentially on the exact same human male standard front image. None
exported geometry. Four more candidates could not start because their official
gated dependencies still return401. The full comparison is incomplete.

| Candidate | Trial seconds | Sampled private GB | Sampled resident GB | Sampled dedicated GPU GB | Outcome |
|---|---:|---:|---:|---:|---|
{rows}

GB is decimal. Times cover launch, imports, loading and attempted export, not
just inference. Hi3DGen also had a129.4-second failed pre-inference import setup
attempt, retained separately; the displayed88.1-second trial follows that repair.
Cold/warm import caches differ. These failed paths do not support an efficiency
ranking. Sampled maxima are not exhaustive peaks.

- **TripoSR:** generated a latent scene, then CUDA allocation failed during
  torchmcubes extraction at the standard256 resolution. No exported mesh.
- **TripoSG:** Windows access violation in safetensors loading before generation.
  Exact cause remains unresolved; this does not establish poor geometry.
- **Hi3DGen:** the staging filter initially omitted NiRNE's actual`.bin` weights
  and custom code. These were downloaded at the original pin. An old Diffusers
  import was bound to the same current class. It produced a normal map, then
  crashed initializing the geometry model near the native commitment ceiling.
  A normal map is not a3D conversion, and crash cause is not conclusively isolated.
- **SPAR3D:** official model checkpoint access returns401.
- **Pixal3D / TRELLIS.2 FP8 / ReconViaGen v0.5:** mandatory official DINOv3 access
  returns401. Pixal's stock background model also returns401, although the source
  alpha branch would not need background removal. No mirror bypass was used.

The requested independent agent inspected the actual logs, result records and
file inventories. Its[review](review-human-outcomes.json) accepts no conversion.
Fidelity scores and refinement-hour estimates are**null**, since there is no mesh
to inspect. There is no justified winner or refinement-cost comparison.

The10GB RAM and dedicated-VRAM ceilings were unchanged. The Windows Job limit
reads back9,899,999,232 bytes after page rounding; GPU counters sampled owned
processes every100ms, with an additional9.5GB PyTorch allocator budget. This is
not a hard driver-level VRAM quota. The audit discovered that raw Windows job
peak can count a rejected request: a200MB VirtualAlloc returned NULL/error1455
under an81MB cap, private bytes stayed10.8MB, yet raw job peak reported213MB.
Thus TripoSG's raw13.85GB counter is not proof of a successful13.85GB commitment.
Raw counters, private/resident samples, GPU samples and errors are retained
separately in the[verification](verification.json).

**Sheeptaur and Dromad have not started.** Their exact source views are bound and
hashed, but no successful human generator is available for the transfer comparison.
Scoring, ranking and species follow-through remain blocked. Official access to
the remaining checkpoints, or a separately recorded low-memory loading/extraction
recipe and new trial, would make further comparison actionable. These results
do not prove that the models universally require more memory or produce poor shapes.

Durable raw evidence:
`D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/`.
All recorded model process trees have exited. No inference server, game rollout,
or production sprite replacement was performed. Existing Stage1 remains unfinished.
'''
    # Keep the generated report readable; identifiers inside backticks retain
    # their exact spelling, while surrounding prose uses normal spacing.
    for before,after in [('return401','return 401'),('a129.4','a 129.4'),
                         ('displayed88.1','displayed 88.1'),('standard256','standard 256'),
                         ('actual`.bin`','actual `.bin`'),('a3D','a 3D'),
                         ('Its[review]','Its [review]'),('returns401','returns 401'),('are**null**','are **null**'),
                         ('The10GB','The 10 GB'),('back9,899','back 9,899'),
                         ('every100ms','every 100 ms'),('additional9.5GB','additional 9.5 GB'),
                         ('a200MB','a 200 MB'),('an81MB','an 81 MB'),('stayed10.8MB','stayed 10.8 MB'),
                         ('reported213MB','reported 213 MB'),('raw13.85GB','raw 13.85 GB'),
                         ('successful13.85GB','successful 13.85 GB'),('in the[verification]','in the [verification]'),
                         ('Stage1','Stage 1')]:
        report=report.replace(before,after)
    (EVIDENCE/'report.md').write_text(report,encoding='utf-8')
    print(json.dumps({'verification':str(EVIDENCE/'verification.json'),
                      'report':str(EVIDENCE/'report.md'),'state':'BLOCKED','meshes':0},indent=2))


if __name__=='__main__':main()
