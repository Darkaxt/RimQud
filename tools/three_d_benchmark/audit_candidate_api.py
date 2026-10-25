"""Exercise exact headless pipeline imports and native bindings after resume.

This is setup diagnosis, not a generated conversion or an inference success.
Each candidate runs in its own audited process tree; no UI/server starts.
"""
import argparse
import importlib
import json
from pathlib import Path
import sys
from resources import GpuCounters,supervise
from trials import ROOT,REPO,environment

EVIDENCE=REPO/'evidence/limbless-pilot-v1/3d-benchmark-recovery-v1'
SCRATCH=Path('D:/Temp/rimqud-3d-recovery-20261025')
MODULES={
    'pixal3d':['pixal3d.pipelines.pixal3d_mv_image_to_3d','pixal3d.modules.image_feature_extractor'],
    'reconviagen-v05':['trellis.pipelines.trellis_hybrid_pipeline','trellis.utils.postprocessing_utils'],
    'trellis2-fp8':['trellis2.pipelines.trellis2_image_to_3d','trellis2.models'],
}


def worker(candidate,label):
    sys.path.insert(0,str(ROOT/'sources'/candidate))
    if candidate=='trellis2-fp8':
        # Match the already-prepared fork's native folder_paths/comfy imports.
        # No ComfyUI server is started.
        sys.path.insert(1,str(ROOT/'sources/comfyui'))
    results=[]
    for name in MODULES[candidate]:
        print('phase: importing '+name,flush=True)
        module=importlib.import_module(name)
        results.append({'module':name,'file':str(module.__file__)})
    import torch
    record={'candidate':candidate,'label':label,'modules':results,'state':'passed',
            'cuda_initialized':torch.cuda.is_initialized(),'model_inference':False,
            'note':'Actual pipeline import paths, not a complete generation or checkpoint validation'}
    (EVIDENCE/(candidate+'-api-'+label+'.json')).write_text(json.dumps(record,indent=2))
    print(json.dumps(record),flush=True)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--candidate',required=True,choices=MODULES)
    parser.add_argument('--label',required=True);parser.add_argument('--worker',action='store_true')
    args=parser.parse_args()
    if not args.label.replace('-','').isalnum():raise ValueError('Simple label required')
    if args.worker:worker(args.candidate,args.label);return
    output=ROOT/'recovery-20261025/setup'/('headless-api-'+args.label)/args.candidate
    if output.exists():raise RuntimeError('Preserve the original diagnostic; use a new correction label')
    gpu=GpuCounters()
    try:
        result=supervise([str(ROOT/'envs'/args.candidate/'Scripts/python.exe'),'-u','-B',str(Path(__file__).resolve()),
                          '--candidate',args.candidate,'--label',args.label,'--worker'],
                         ROOT/'sources'/args.candidate,environment(SCRATCH),output,gpu=gpu)
    finally:gpu.close()
    (EVIDENCE/(args.candidate+'-api-'+args.label+'-resources.json')).write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2));raise SystemExit(result['exit_code'])


if __name__=='__main__':main()
