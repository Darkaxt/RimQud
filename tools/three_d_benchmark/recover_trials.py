"""Recorded corrective trials; preserves the complete failed first pass."""
import argparse
from datetime import datetime,timezone
import json
from pathlib import Path
import shutil
from resources import GpuCounters,supervise
from trials import ROOT,REPO,sha,environment

OUT=ROOT/'recovery-20261025'
EVIDENCE=REPO/'evidence/limbless-pilot-v1/3d-benchmark-recovery-v1'
SCRATCH=Path('D:/Temp/rimqud-3d-recovery-20261025')


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--candidate',choices=['triposr','triposg','hi3dgen','spar3d'],required=True)
    parser.add_argument('--body',choices=['human','sheeptaur','dromad'],required=True)
    parser.add_argument('--label',required=True)
    parser.add_argument('--reason',required=True)
    parser.add_argument('--resume-latent',type=Path)
    parser.add_argument('--single-image-baseline',action='store_true')
    args=parser.parse_args()
    if args.single_image_baseline and args.candidate!='spar3d':
        raise ValueError('Explicit baseline override is currently for SPAR3D only')
    if not args.label.replace('-','').isalnum():raise ValueError('Simple explicit label required')
    EVIDENCE.mkdir(parents=True,exist_ok=True)
    previous=json.loads((EVIDENCE.parent/'3d-benchmark-trials-v1/manifest.json').read_text())
    path=EVIDENCE/'manifest.json'
    record=json.loads(path.read_text()) if path.exists() else {
        'state':'ACTIVE','authority':'user corrective instruction2026-10-25',
        'inputs':previous['inputs'],'attempts':{},'resource_limits_unchanged':True}
    for body_views in record['inputs'].values():
        for binding in body_views.values():binding['role']='inference_and_evaluation'
    for attempt in record['attempts'].values():
        if attempt.get('protocol')=='native_multi_image':
            for binding in attempt['input_views']:binding['role']='inference_and_evaluation'
    if any(a['state']=='RUNNING' for a in record['attempts'].values()):
        raise RuntimeError('An existing corrective trial must be reconciled first')
    key=f'{args.body}/{args.candidate}/{args.label}'
    if key in record['attempts']:raise RuntimeError('Original operation already recorded; inspect it')
    weights_receipt=None
    if args.candidate=='spar3d':
        weights_receipt=json.loads((EVIDENCE/'spar3d-download-receipt.json').read_text())
        checkpoint=ROOT/'weights/spar3d/model.safetensors'
        if weights_receipt['state']!='verified' or checkpoint.stat().st_size!=weights_receipt['size']:
            raise RuntimeError('Complete official checkpoint verification before recording an inference attempt')
    binding=record['inputs'][args.body]['south']
    assert sha(binding['path'])==binding['sha256']
    bindings=[record['inputs'][args.body][view] for view in ['south','east','north']]
    for item in bindings:assert sha(item['path'])==item['sha256']
    continuation=None
    if args.resume_latent:
        if args.candidate not in ['hi3dgen','triposg']:raise ValueError('Candidate has no resumable latent')
        latent=args.resume_latent.resolve(strict=True)
        parent=[(k,a) for k,a in record['attempts'].items()
                if latent in [(Path(a['path'])/'artifact/structured-latent.pt').resolve(),
                              (Path(a['path'])/'artifact/geometry-stage/structured-latent.pt').resolve(),
                              (Path(a['path'])/'artifact/latent.pt').resolve()]]
        if len(parent)!=1:raise ValueError('Latent must belong to one recorded attempt')
        parent_key,parent_attempt=parent[0]
        if parent_attempt['input_views']!=(bindings if args.candidate=='hi3dgen' else [binding]):
            raise ValueError('Continuation input binding differs')
        continuation={'attempt':parent_key,'latent_sha256':sha(latent),
                      'parent_duration_seconds':parent_attempt['result']['duration_seconds']}
    code=OUT/'code'/args.label/args.candidate
    code.mkdir(parents=True,exist_ok=False)
    helpers=['trial_worker.py','bounded_extraction.py','bounded_weights.py','bounded_norm.py','spar3d_adapter.py']
    for name in helpers:shutil.copyfile(Path(__file__).with_name(name),code/name)
    output=OUT/args.body/args.candidate/args.label
    argv=[str(ROOT/'envs'/args.candidate/'Scripts/python.exe'),'-u','-B',str(code/'trial_worker.py'),
          '--candidate',args.candidate,'--input',binding['path'],'--out',str(output/'artifact')]
    multi=args.candidate in ['hi3dgen','spar3d'] and not args.single_image_baseline
    if multi:
        argv+=['--additional-views',bindings[1]['path'],bindings[2]['path']]
    if args.resume_latent:argv+=['--resume-latent',str(latent)]
    record['attempts'][key]={'state':'RUNNING','reason':args.reason,'path':str(output),
        'started_utc':datetime.now(timezone.utc).isoformat(),
        'input_sha256':binding['sha256'],'code':{n:sha(code/n) for n in helpers}}
    record['attempts'][key]['input_views']=(bindings if multi else [binding])
    record['attempts'][key]['protocol']=('experimental_native_core_posed_multi_image' if args.candidate=='spar3d' and multi else
                                       'native_multi_image' if args.candidate=='hi3dgen' else 'single_image_baseline')
    if weights_receipt:
        record['attempts'][key]['checkpoint']={k:weights_receipt[k] for k in ['repo','revision','size','sha256']}
    if continuation:record['attempts'][key]['continuation']=continuation
    path.write_text(json.dumps(record,indent=2))
    gpu=GpuCounters()
    try:result=supervise(argv,ROOT/'sources'/args.candidate,environment(SCRATCH),output,gpu=gpu)
    finally:gpu.close()
    record['attempts'][key].update(state='EXPORTED' if result['exit_code']==0 else 'FAILED',result=result)
    path.write_text(json.dumps(record,indent=2))
    print(json.dumps(record['attempts'][key],indent=2))


if __name__=='__main__':main()
