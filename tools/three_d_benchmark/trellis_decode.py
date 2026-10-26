"""Resume a bound TRELLIS.2 latent with only the unchanged native decoder loaded."""
import argparse
from datetime import datetime,timezone
import json
from pathlib import Path
import shutil
import sys
from trellis_fp8 import ROOT,REPO,SOURCE,EVIDENCE,sha,save,materialize_native_rope

def worker(args):
    sys.path[:0]=[str(SOURCE),str(ROOT/'sources/comfyui')]
    import torch
    import trimesh
    from accelerate import init_empty_weights
    from bounded_weights import load_into_empty
    from trellis2 import models
    from trellis2.modules.sparse import SparseTensor
    from trellis2.pipelines.trellis2_image_to_3d import Trellis2ImageTo3DPipeline
    torch.cuda.set_per_process_memory_fraction(9_500_000_000/torch.cuda.get_device_properties(0).total_memory)
    parent=args.resume_latent.parent
    binding=json.loads((parent/'asset-binding.json').read_text())
    def load_native(path,**options):
        base=Path(path)
        assert str(base.with_suffix('.safetensors')) in binding['geometry_assets']
        assert sha(base.with_suffix('.safetensors'))==binding['geometry_assets'][str(base.with_suffix('.safetensors'))]
        assert sha(base.with_suffix('.json'))==binding['geometry_assets'][str(base.with_suffix('.json'))]
        spec=json.loads(base.with_suffix('.json').read_text())
        with init_empty_weights():module=getattr(models,spec['name'])(**spec['args'],**options)
        entry=load_into_empty(module,base.with_suffix('.safetensors'),'cpu',retained_buffers=materialize_native_rope(module))
        module.requires_grad_(False);save(args.out/'loading.json',entry)
        return module
    models.from_pretrained=load_native
    pipe=Trellis2ImageTo3DPipeline.from_pretrained(str(ROOT/'weights/trellis2-fp8'),keep_models_loaded=False,use_fp8=True)
    pipe.to('cuda')
    latent=torch.load(args.resume_latent,map_location='cpu',weights_only=True)
    sparse=SparseTensor(feats=latent['feats'].cuda(),coords=latent['coords'].cuda())
    resolution=latent['resolution'];del latent
    print('phase: isolated native tiled decode of unchanged saved latent',flush=True)
    with torch.inference_mode():meshes=pipe.decode_latent(sparse,None,resolution,use_tiled=True)
    assert len(meshes)==1
    mesh=meshes[0]
    vertices=mesh.vertices.detach().cpu().numpy()[:,[0,2,1]]*[1,1,-1]
    faces=mesh.faces.detach().cpu().numpy()
    trimesh.Trimesh(vertices=vertices,faces=faces,process=False).export(args.out/'mesh.glb')
    save(args.out/'worker.json',{'candidate':'trellis2-fp8','complete_candidate':True,'state':'exported',
        'geometry_only':True,'up_axis':'y','seed':42,'resolution':resolution,
        'input_views':json.loads((args.out/'input-binding.json').read_text()),
        'continuation':'Unchanged saved native three-view latent; decoder alone in fresh process; no resampling',
        'latent_sha256':sha(args.resume_latent),'vertices':len(vertices),'faces':len(faces),
        'postprocessing':'Same native tiled decoder and native fill_holes; no sculpting or simplification'})

def launch(args):
    from resources import GpuCounters,supervise
    from trials import environment
    manifest_path=EVIDENCE/'manifest.json';manifest=json.loads(manifest_path.read_text())
    assert not any(a['state']=='RUNNING' for a in manifest['attempts'].values())
    parent=manifest['attempts'][args.parent];body,candidate=args.parent.split('/')[:2]
    assert candidate=='trellis2-fp8'
    parent_artifact=Path(parent['path'])/'artifact';latent=parent_artifact/'structured-latent.pt'
    assert latent.is_file()
    key=f'{body}/{candidate}/{args.label}';assert key not in manifest['attempts']
    folder=ROOT/'recovery-20261025'/body/candidate/args.label
    out=folder/'artifact';out.mkdir(parents=True,exist_ok=False)
    for name in ('input-binding.json','asset-binding.json'):shutil.copyfile(parent_artifact/name,out/name)
    for item in json.loads((out/'input-binding.json').read_text()):assert sha(item['path'])==item['sha256']
    code=folder/'code';code.mkdir()
    for name in ('trellis_decode.py','trellis_fp8.py','bounded_weights.py'):
        shutil.copyfile(Path(__file__).with_name(name),code/name)
    attempt={'state':'RUNNING','path':str(folder),'started_utc':datetime.now(timezone.utc).isoformat(),
        'complete_candidate':True,'protocol':'native_named_three_view','reason':args.reason,
        'input_views':parent['input_views'],'source_revision':parent['source_revision'],
        'worker_sha256':sha(code/'trellis_decode.py'),
        'continuation':{'attempt':args.parent,'latent_sha256':sha(latent)}}
    manifest['attempts'][key]=attempt;save(manifest_path,manifest)
    command=[str(ROOT/'envs/trellis2-fp8/Scripts/python.exe'),'-u','-B',str(code/'trellis_decode.py'),
        '--worker','--resume-latent',str(latent),'--out',str(out)]
    gpu=GpuCounters()
    try:result=supervise(command,SOURCE,environment(args.scratch),folder/'measurement',gpu=gpu)
    finally:gpu.close()
    attempt.update(state='EXPORTED' if result['exit_code']==0 else 'FAILED',result=result)
    save(manifest_path,manifest);print(json.dumps({'attempt':key,'state':attempt['state'],'result':result},indent=2))
    raise SystemExit(result['exit_code'])

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--worker',action='store_true');parser.add_argument('--resume-latent',type=Path)
    parser.add_argument('--out',type=Path);parser.add_argument('--parent');parser.add_argument('--label')
    parser.add_argument('--reason');parser.add_argument('--scratch',type=Path)
    args=parser.parse_args()
    if args.worker:worker(args)
    else:
        assert all((args.parent,args.label,args.reason,args.scratch))
        assert args.label.replace('-','').isalnum()
        launch(args)

if __name__=='__main__':main()
