"""Explicit sequential trials using the audited native process-tree supervisor."""
from pathlib import Path
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
import shutil
import subprocess
import sys
from resources import GpuCounters, supervise

REPO = Path(__file__).resolve().parents[2]
ROOT = Path('D:/Tools/RimQud/3d-benchmark-v1')
OUT = ROOT/'trials-20261025'
EVIDENCE = REPO/'evidence/limbless-pilot-v1/3d-benchmark-trials-v1'
SCRATCH = Path('D:/Temp/rimqud-3d-trials-20261025')
BODIES = {'human':'human-fixtures/human-male-standard',
          'sheeptaur':'sheeptaur/male/standard','dromad':'dromad/male/standard'}


def sha(path):
    return hashlib.file_digest(Path(path).open('rb'),'sha256').hexdigest()


def environment(scratch=SCRATCH):
    env = os.environ.copy()
    scratch.mkdir(parents=True,exist_ok=True)
    env.update({key:str(scratch) for key in ['TEMP','TMP','TMPDIR']})
    env.update(HF_HOME=str(ROOT/'cache/huggingface'),TORCH_HOME=str(ROOT/'cache/torch'),
               HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1', PYTHONDONTWRITEBYTECODE='1',
               U2NET_HOME=str(ROOT/'cache/u2net'),OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',
               ATTN_BACKEND='xformers',SPCONV_ALGO='native',
               PYTORCH_CUDA_ALLOC_CONF='',NO_ALBUMENTATIONS_UPDATE='1')
    return env


def initialize():
    from PIL import Image
    EVIDENCE.mkdir(parents=True,exist_ok=True)
    target = EVIDENCE/'manifest.json'
    if target.exists():
        return json.loads(target.read_text())
    record = {'schema':'rimqud.3d-trials.v1','state':'ACTIVE','launch_authorized':True,
              'authority':'user resume 2026-10-25; docs/3d-model-benchmark.md',
              'ram_limit_bytes':10_000_000_000,'vram_limit_bytes':10_000_000_000,
              'scratch':str(SCRATCH),'cleanup_transaction':'5ca3566f3b57530a55ae1a50d1b09366',
              'created_utc':datetime.now(timezone.utc).isoformat(),'inputs':{},'attempts':{}}
    for body, suffix in BODIES.items():
        record['inputs'][body] = {}
        for view in ['south','east','north']:
            src = REPO/'local/limbless-pilot-v1/bodies'/suffix/f'body-{view}.png'
            dst = OUT/'inputs'/body/src.name
            dst.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(src,dst)
            im = Image.open(dst)
            if im.mode != 'RGBA' or im.getextrema()[3][0] == im.getextrema()[3][1]:
                raise RuntimeError(f'Expected nontrivial source alpha: {src}')
            record['inputs'][body][view] = {'source':str(src),'path':str(dst),'sha256':sha(dst),
                                           'role':'inference' if view=='south' else 'evaluation_only'}
    target.write_text(json.dumps(record,indent=2))
    return record


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--initialize',action='store_true')
    parser.add_argument('--candidate',choices=['triposr','triposg','hi3dgen'])
    parser.add_argument('--body',choices=BODIES,default='human')
    parser.add_argument('--repair-setup',help='Explicit diagnosis for a failed pre-inference adapter; preserves original evidence')
    args = parser.parse_args()
    record = initialize()
    if args.initialize:
        print(json.dumps(record,indent=2)); return
    if not args.candidate:
        parser.error('--candidate required')
    key = f'{args.body}/{args.candidate}'
    history=[]
    if key in record['attempts']:
        previous=record['attempts'][key]
        worker_path=Path(previous['path'])/'artifact/worker.json'
        worker=json.loads(worker_path.read_text()) if worker_path.exists() else {}
        # No resource/OOM/crash/quality retry: only a diagnosed import incompatibility
        # that prevented this adapter from reaching model initialization.
        if (not args.repair_setup or previous['state']!='FAILED' or
            not worker.get('error','').startswith('ModuleNotFoundError(')):
            raise RuntimeError(f'Attempt already recorded: {key}; inspect original result')
        history=previous.pop('setup_history',[])+[previous]
    binding = record['inputs'][args.body]['south']
    if sha(binding['path']) != binding['sha256']:
        raise RuntimeError('Input drift')
    out = OUT/args.body/(args.candidate+ (f'-setup{len(history)+1}' if history else ''))
    worker_source=Path(__file__).with_name('trial_worker.py')
    worker_hash=sha(worker_source)
    worker_copy=OUT/'code'/f'worker-{worker_hash}.py'
    worker_copy.parent.mkdir(parents=True,exist_ok=True)
    if not worker_copy.exists():shutil.copyfile(worker_source,worker_copy)
    argv = [str(ROOT/'envs'/args.candidate/'Scripts/python.exe'),'-u','-B',
            str(worker_copy),'--candidate',args.candidate,
            '--input',binding['path'],'--out',str(out/'artifact')]
    record['attempts'][key] = {'state':'RUNNING','path':str(out),'input_sha256':binding['sha256'],
                              'worker_sha256':worker_hash,'worker_source':str(worker_copy),
                              'setup_history':history,'setup_repair':args.repair_setup}
    (EVIDENCE/'manifest.json').write_text(json.dumps(record,indent=2))
    gpu = GpuCounters()
    try:
        result = supervise(argv,str(ROOT/'sources'/args.candidate),environment(),out,gpu=gpu)
    finally:
        gpu.close()
    record['attempts'][key].update(state='EXPORTED' if result['exit_code']==0 else 'FAILED',result=result)
    (EVIDENCE/'manifest.json').write_text(json.dumps(record,indent=2))
    print(json.dumps(record['attempts'][key],indent=2))


if __name__ == '__main__':
    main()
