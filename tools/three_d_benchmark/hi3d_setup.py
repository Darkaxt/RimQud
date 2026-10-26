"""Pin official Hi3D assets and a task-local Windows compatibility environment."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import urllib.request
from trellis_fp8 import ROOT,REPO,sha,save
from trials import environment

SOURCE=ROOT/'sources/hi3d-v1'
EVIDENCE=REPO/'evidence/limbless-pilot-v1/hi3d-v1-followup'
SCRATCH=Path('D:/Temp/rimqud-model-followup-20261026/hi3d-setup')
ENV=ROOT/'envs/hi3d-v1'
FLASH='flash_attn-2.7.4.post1+cu124torch2.8-cp310-cp310-win_amd64.whl'
FLASH_URL='https://github.com/mjun0812/flash-attention-prebuild-wheels/releases/download/v0.4.19/'+FLASH
FLASH_SHA='59ded1df8372b3fdae353ebed4330a191555f762efaa1e6efc68876f8a62bb5c'

def env():
    values=environment(SCRATCH)
    for key in ('HF_HUB_OFFLINE','TRANSFORMERS_OFFLINE'):values.pop(key,None)
    values.update(UV_PYTHON_INSTALL_DIR=str(ROOT/'python'),UV_CACHE_DIR=str(ROOT/'cache/uv'),
        PIP_CACHE_DIR=str(ROOT/'cache/pip'),UV_LINK_MODE='copy',
        HF_TOKEN_PATH=str(Path.home()/'.cache/huggingface/token'),
        HF_XET_NUM_CONCURRENT_RANGE_GETS='4',TRITON_CACHE_DIR=str(ROOT/'cache/triton-hi3d'))
    return values

def run(label,argv):
    print('setup: '+label,flush=True)
    with (EVIDENCE/(label+'.log')).open('w',encoding='utf-8') as log:
        result=subprocess.run(list(map(str,argv)),env=env(),stdout=log,stderr=subprocess.STDOUT,cwd=SOURCE)
    assert result.returncode==0,f'{label} failed; inspect {EVIDENCE/(label+".log")}'

def assets():
    os.environ.update(env())
    from huggingface_hub import HfApi,hf_hub_download
    api=HfApi();receipts=[]
    requests=[('hi3d-official/Hi3Dv1.0',ROOT/'weights/hi3d-v1',[
        'model_index.json','scheduler/scheduler_config.json','vae/config.json','vae/model.safetensors',
        'transformer_512/config.json','transformer_512/model.safetensors',
        'transformer_1024/config.json','transformer_1024/model.safetensors']),
        ('facebook/dinov2-large',ROOT/'weights/shared/hi3d-dinov2',None),
        ('openai/clip-vit-large-patch14',ROOT/'weights/shared/hi3d-clip',None)]
    for repository,destination,selected in requests:
        info=api.model_info(repository,files_metadata=True)
        siblings={entry.rfilename:entry for entry in info.siblings}
        if selected is None:
            selected=[name for name in siblings if '/' not in name and name.endswith(('.json','.txt'))]
            selected=[name for name in selected if name not in ('README.md',)]
            weight='model.safetensors' if 'model.safetensors' in siblings else 'pytorch_model.bin'
            assert weight in siblings
            selected.append(weight)
        assert all(name in siblings for name in selected),(repository,selected)
        for name in selected:
            entry=siblings[name]
            print(json.dumps({'download':repository,'file':name,'bytes':entry.size,'revision':info.sha}),flush=True)
            path=Path(hf_hub_download(repository,name,revision=info.sha,local_dir=destination))
            digest=sha(path)
            if entry.lfs:assert digest==entry.lfs.sha256
            assert path.stat().st_size==entry.size
            receipts.append({'repository':repository,'revision':info.sha,'file':name,
                'path':str(path),'bytes':entry.size,'sha256':digest})
            save(EVIDENCE/'asset-receipts.json',receipts)
    flash=ROOT/'packages/hi3d-v1'/FLASH
    flash.parent.mkdir(parents=True,exist_ok=True)
    if not flash.exists():urllib.request.urlretrieve(FLASH_URL,flash)
    assert sha(flash)==FLASH_SHA
    receipts.append({'repository':'mjun0812/flash-attention-prebuild-wheels','revision':'v0.4.19',
        'file':FLASH,'path':str(flash),'url':FLASH_URL,'bytes':flash.stat().st_size,'sha256':FLASH_SHA})
    save(EVIDENCE/'asset-receipts.json',receipts)
    revision=subprocess.check_output(['git','-C',str(SOURCE),'rev-parse','HEAD'],text=True).strip()
    save(EVIDENCE/'source.json',{'upstream':'https://github.com/hi3d-official/Hi3Dv1.0',
        'revision':revision,'path':str(SOURCE),'license_sha256':sha(SOURCE/'LICENSE'),
        'official_stack':'Linux Python3.10 torch2.5.0+cu124 spconv-cu1202.3.6 flash-attn2.7.4.post1',
        'test_stack':'Experimental native Windows Python3.10 torch2.8+cu128 spconv-cu1262.3.8 triton-windows3.4.0.post21 and community FlashAttention2.7.4.post1 wheel; no model/attention-math substitution'})
    print(json.dumps({'downloaded_files':len(receipts),'total_bytes':sum(r['bytes'] for r in receipts)}))

def packages():
    uv=shutil.which('uv');assert uv
    python=ENV/'Scripts/python.exe'
    if not python.exists():run('create-environment',[uv,'venv','--python','3.10',ENV])
    run('install-torch',[uv,'pip','install','--python',python,'torch==2.8.0','torchvision==0.23.0',
        '--index-url','https://download.pytorch.org/whl/cu128'])
    run('install-dependencies',[uv,'pip','install','--python',python,'numpy==1.26.4','pillow==12.0.0',
        'trimesh==4.10.1','pyfqmr==0.5.0','transformers==4.46.3','safetensors==0.7.0',
        'huggingface-hub==0.36.0','accelerate==1.13.0','spconv-cu126==2.3.8',
        'triton-windows==3.4.0.post21','psutil==7.2.2','setuptools==80.9.0','wheel==0.45.1','einops==0.8.1'])
    run('install-flash',[uv,'pip','install','--python',python,'--no-deps',ROOT/'packages/hi3d-v1'/FLASH])
    run('install-hi3d',[uv,'pip','install','--python',python,'--no-deps','--no-build-isolation','-e',SOURCE])
    run('dependency-check',[uv,'pip','check','--python',python])
    run('packages-lock',[uv,'pip','freeze','--python',python])
    run('python-version',[python,'--version'])
    print(json.dumps({'python':str(python),'state':'INSTALLED_INFERENCE_UNTESTED'}))

def finish():
    # Preserve the first dependency-check failure; install its precise missing
    # requirement and record a distinct check, without replaying Torch setup.
    uv=shutil.which('uv');python=ENV/'Scripts/python.exe'
    run('install-required-einops',[uv,'pip','install','--python',python,'einops==0.8.1'])
    run('dependency-check-v2',[uv,'pip','check','--python',python])
    run('packages-lock',[uv,'pip','freeze','--python',python])
    run('python-version',[python,'--version'])
    print(json.dumps({'python':str(python),'state':'INSTALLED_INFERENCE_UNTESTED'}))

def repair_flash():
    uv=shutil.which('uv');python=ENV/'Scripts/python.exe';wheel=ROOT/'packages/hi3d-v1'/FLASH
    assert sha(wheel)==FLASH_SHA
    checks=json.loads((EVIDENCE/'flash-link-diagnosis-v2.json').read_text())
    assert all(m.get('loaded') and not m.get('missing_symbols') for m in checks['modules'].values())
    run('install-flash-v2',[uv,'pip','install','--python',python,'--no-deps','--reinstall-package','flash-attn',wheel])
    run('dependency-check-v3',[uv,'pip','check','--python',python])
    run('packages-lock-v2',[uv,'pip','freeze','--python',python])
    source=json.loads((EVIDENCE/'source.json').read_text())
    source['kernel_repair']={'wheel':str(wheel),'sha256':FLASH_SHA,'producer':FLASH_URL,
        'reason':'Original wheel imports missing c10 TypeMeta.toScalarType and c10_cuda.SetDevice symbols; producer build has zero unresolved imports against actual runtime',
        'runtime_difference':'FlashAttention2.7.4.post1 kernels built with CUDA12.4; Torch remains2.8.0+cu128; actual GPU validation still required'}
    save(EVIDENCE/'source.json',source)
    print(json.dumps({'state':'FLASH_BINARY_REPLACED_GPU_CHECK_REQUIRED','path':str(wheel)}))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('phase',choices=['assets','packages','finish','repair-flash'])
    args=parser.parse_args();EVIDENCE.mkdir(parents=True,exist_ok=True)
    {'assets':assets,'packages':packages,'finish':finish,'repair-flash':repair_flash}[args.phase]()
