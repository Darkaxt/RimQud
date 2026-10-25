"""Retrieve native multi-view Pixal3D assets omitted by the old front-only filter.

Keep the already-pinned official repository revision and existing single-view
files. This does not reset preparation state or initialize an inference model.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
from trials import ROOT,REPO,environment

EVIDENCE=REPO/'evidence/limbless-pilot-v1/3d-benchmark-recovery-v1'


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--inventory',action='store_true')
    parser.add_argument('--worker',action='store_true');parser.add_argument('--label',default='online-v2');args=parser.parse_args()
    env=environment(Path('D:/Temp/rimqud-3d-recovery-20261025'))
    # Downloads are the authorized network boundary, unlike inference workers.
    env.pop('HF_HUB_OFFLINE',None);env.pop('TRANSFORMERS_OFFLINE',None)
    env['HF_XET_NUM_CONCURRENT_RANGE_GETS']='4'
    if not args.inventory and not args.worker:
        from resources import GpuCounters,supervise
        gpu=GpuCounters()
        try:result=supervise([sys.executable,'-u','-B',str(Path(__file__).resolve()),'--worker'],
                             REPO,env,ROOT/f'recovery-20261025/downloads/pixal3d-native-mv-{args.label}',gpu=gpu)
        finally:gpu.close()
        (EVIDENCE/f'pixal3d-mv-assets-resources-{args.label}.json').write_text(json.dumps(result,indent=2))
        print(json.dumps(result,indent=2));raise SystemExit(result['exit_code'])
    os.environ.update(env)
    os.environ.pop('HF_HUB_OFFLINE',None);os.environ.pop('TRANSFORMERS_OFFLINE',None)
    os.environ['HF_HUB_DISABLE_PROGRESS_BARS']='1'
    from huggingface_hub import HfApi,snapshot_download
    # Bind the same revision as the independently recorded existing config.
    revision=(ROOT/'weights/pixal3d/.cache/huggingface/download/pipeline.json.metadata').read_text().splitlines()[0]
    assert revision=='b0cb2e1b794cab9aa0ac38a95d794a4d9337437f'
    info=HfApi().model_info('TencentARC/Pixal3D',revision=revision,files_metadata=True)
    selected=[f for f in info.siblings if f.rfilename=='pipeline_mv.json' or
              (f.rfilename.startswith('ckpts/') and '_mv' in f.rfilename and 'imgshape2tex' not in f.rfilename and
               f.rfilename.endswith(('.json','.safetensors')))]
    if not any(f.rfilename=='pipeline_mv.json' for f in selected):raise RuntimeError('Pinned revision has no native multi-view config')
    record={'repo':'TencentARC/Pixal3D','revision':revision,
            'reason':'Old preparation ignore_patterns excluded all *_mv* files despite the authorized joint-view comparison',
            'scope':'Native SS and both shape MV checkpoints plus pipeline config; texture-only MV weights are unused by the neutral geometry benchmark',
            'files':[{'path':f.rfilename,'bytes':f.size,'official_sha256':f.lfs.sha256 if f.lfs else None} for f in selected],
            'state':'inventoried','models_initialized':0}
    path=EVIDENCE/'pixal3d-mv-assets.json';path.write_text(json.dumps(record,indent=2))
    if not args.inventory:
        snapshot_download(record['repo'],revision=revision,local_dir=ROOT/'weights/pixal3d',
                          cache_dir=ROOT/'cache/huggingface/hub',allow_patterns=[f.rfilename for f in selected],max_workers=1)
        for item in record['files']:
            file=ROOT/'weights/pixal3d'/item['path']
            assert file.stat().st_size==item['bytes'],'Official asset size differs'
            with file.open('rb') as stream:item['sha256']=hashlib.file_digest(stream,'sha256').hexdigest()
            if item['official_sha256']:assert item['sha256']==item['official_sha256'],'Official asset digest differs'
        record['state']='verified';path.write_text(json.dumps(record,indent=2))
    print(json.dumps(record,indent=2))


if __name__=='__main__':main()
