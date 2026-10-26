"""Measured headless native named-view TRELLIS.2 FP8 geometry benchmark.

Use the pinned fork's published low-VRAM pipeline, sampler and FP8 checkpoint
defaults. Only local asset bindings, phase evidence and neutral export are added.
No ComfyUI server, background removal model or texture-generation model starts.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT=Path('D:/Tools/RimQud/3d-benchmark-v1')
REPO=Path('C:/Users/darka/Documents/Projects/RimQud')
SOURCE=ROOT/'sources/trellis2-fp8'
EVIDENCE=REPO/'evidence/limbless-pilot-v1/3d-benchmark-recovery-v1'
SCRATCH=Path('D:/Temp/rimqud-3d-recovery-20261025')


def sha(path):
    with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def save(path,record):path.write_text(json.dumps(record,indent=2),encoding='utf-8')


def materialize_native_rope(module):
    """Recreate the native dense-model buffer omitted by published checkpoints."""
    import torch
    from trellis2.modules.attention import RotaryPositionEmbedder
    if not hasattr(module,'rope_phases') or module.rope_phases is None:return ()
    embedder=RotaryPositionEmbedder(module.model_channels//module.num_heads,3)
    coords=torch.meshgrid(*[torch.arange(module.resolution) for _ in range(3)],indexing='ij')
    coords=torch.stack(coords,dim=-1).reshape(-1,3)
    module.rope_phases=embedder(coords)
    return ('rope_phases',)


def retire_finished_flow(module):
    """Discard native flow weights after their final use instead of duplicating to CPU."""
    module.to_empty(device='meta')
    return module


def worker(args):
    sys.path[:0]=[str(SOURCE),str(ROOT/'sources/comfyui')]
    import torch
    import trimesh
    from PIL import Image
    from trellis2.pipelines.trellis2_image_to_3d import Trellis2ImageTo3DPipeline
    torch.cuda.set_per_process_memory_fraction(9_500_000_000/torch.cuda.get_device_properties(0).total_memory)
    out=args.out
    if args.bounded_loading:
        from accelerate import init_empty_weights
        from bounded_weights import load_into_empty
        from trellis2 import models
        loading=[]
        def load_native_model(path,**options):
            base=Path(path)
            spec=json.loads(base.with_suffix('.json').read_text())
            print('phase: stream native mixed-FP8 weights '+base.name,flush=True)
            with init_empty_weights():module=getattr(models,spec['name'])(**spec['args'],**options)
            retained=materialize_native_rope(module)
            entry=load_into_empty(module,base.with_suffix('.safetensors'),'cpu',retained_buffers=retained)
            module.requires_grad_(False)
            if args.retire_flows and '_flow_' in base.name:
                import types
                module.cpu=types.MethodType(retire_finished_flow,module)
                entry['native_final_cpu_placement']='retire finished flow weights to meta; keep_models_loaded=False'
            loading.append(entry);save(out/'loading.json',loading)
            return module
        models.from_pretrained=load_native_model
    receipt=json.loads((EVIDENCE/'dinov3-download-receipt.json').read_text())
    dino=ROOT/'weights/shared/dinov3'
    assert sha(dino/'model.safetensors')==receipt['sha256'],'DINOv3 checkpoint changed'
    cfg_receipt=json.loads((EVIDENCE/'dinov3-config-receipt.json').read_text())
    assert sha(dino/'config.json')==cfg_receipt['sha256'],'DINOv3 configuration changed'
    print('phase: construct native lazy FP8 pipeline',flush=True)
    pipe=Trellis2ImageTo3DPipeline.from_pretrained(str(ROOT/'weights/trellis2-fp8'),
                                                keep_models_loaded=False,use_fp8=True)
    pipe._pretrained_args['image_cond_model']['args']['model_name']=str(dino)
    pipe._pretrained_args['models']['sparse_structure_decoder']=str(ROOT/'weights/shared/trellis-support/ckpts/ss_dec_conv3d_16l8_fp16')
    pipe.to('cuda')
    assets={}
    for name,relative in pipe._pretrained_args['models'].items():
        if name.startswith('tex_'):continue
        base=Path(relative) if Path(relative).is_absolute() else ROOT/'weights/trellis2-fp8'/relative
        for suffix in ('.json','.safetensors'):
            path=base.with_suffix(suffix)
            assert path.is_file(),f'Native required asset missing: {path}'
            assets[str(path)]=sha(path)
    save(out/'asset-binding.json',{'native_pipeline':pipe._pretrained_args,'geometry_assets':assets,
                                 'dinov3_checkpoint':receipt,'dinov3_configuration':cfg_receipt})
    paths=json.loads((out/'input-binding.json').read_text())
    images={}
    for item in paths:
        assert sha(item['path'])==item['sha256'],'Approved input changed'
        image=Image.open(item['path']).convert('RGBA')
        assert image.getchannel('A').getextrema()[0]<255,'Original alpha required'
        image=pipe.preprocess_image(image)
        image.save(out/('input-'+item['view']+'.png'));images[item['view']]=image
    # Preserve expensive native outputs before any following stage can fail.
    get_cond=pipe.get_cond;conditions=[]
    def record_cond(*values,**options):
        result=get_cond(*values,**options)
        conditions.append({'resolution':values[1] if len(values)>1 else options['resolution'],
                           'cond':{k:v.cpu() for k,v in result.items()}})
        torch.save(conditions,out/'native-conditions.pt')
        return result
    pipe.get_cond=record_cond
    sparse=pipe.sample_sparse_structure_multiview
    def record_sparse(*values,**options):
        print('phase: native three-view sparse sampling',flush=True)
        result=sparse(*values,**options)
        torch.save({'coords':result.cpu(),'cpu_rng':torch.get_rng_state(),
                    'cuda_rng':torch.cuda.get_rng_state()},out/'native-sparse.pt')
        return result
    pipe.sample_sparse_structure_multiview=record_sparse
    decode=pipe.decode_latent
    class LatentSaved(Exception):
        pass
    def record_decode(shape,texture,resolution,**options):
        assert texture is None,'Geometry benchmark must not generate textures'
        torch.save({'feats':shape.feats.cpu(),'coords':shape.coords.cpu(),'resolution':resolution},
                   out/'structured-latent.pt')
        print('phase: native full-resolution tiled mesh decoding',flush=True)
        if args.decode_separately:
            raise LatentSaved()
        return decode(shape,texture,resolution,**options)
    pipe.decode_latent=record_decode
    print('phase: native named three-view 1024 cascade',flush=True)
    try:
        meshes=pipe.run_multiview(front=images['south'],back=images['north'],left=images['east'],
                                  seed=42,pipeline_type='1024_cascade',generate_texture_slat=False,
                                  use_tiled=True,verbose=True)
    except LatentSaved:
        save(out/'worker.json',{'candidate':'trellis2-fp8','state':'latent_ready',
            'complete_candidate':False,'seed':42,'input_views':paths,
            'continuation_required':'Unchanged native tiled decoding in fresh measured process'})
        return
    assert len(meshes)==1,'Expected one joint reconstruction'
    mesh=meshes[0]
    vertices=mesh.vertices.detach().cpu().numpy()
    faces=mesh.faces.detach().cpu().numpy()
    # Match the fork's native neutral export: raw Z-up -> glTF Y-up.
    vertices=vertices[:,[0,2,1]]*[1,1,-1]
    exported=trimesh.Trimesh(vertices=vertices,faces=faces,process=False)
    exported.export(out/'mesh.glb')
    save(out/'worker.json',{'candidate':'trellis2-fp8','state':'exported','complete_candidate':True,
        'seed':42,'geometry_only':True,'up_axis':'y','input_views':paths,
        'conditioning':'native named-view spatial blending, south=front, north=back, east=left',
        'view_binding_basis':'Native default front_axis=z; east drawing faces image-right, assigned camera-left. Hand-drawn views have no measured camera calibration.',
        'pipeline_type':'1024_cascade','sparse_steps':12,'shape_steps':12,
        'sparse_structure_resolution':32,'max_num_tokens':49152,
        'precision':'native FP8 stored primitive weights with native BF16 forward casts; native FP32 DINOv3',
        'loading':'strict per-parameter assignment into native meta constructor' if args.bounded_loading else 'native full constructor and load_state_dict',
        'finished_flow_lifecycle':'discard unused flow weights rather than allocate CPU copies' if args.retire_flows else 'native CPU offload',
        'rng_scope':'Native seed_all(42) remains. Empty construction skips discarded random-parameter initialization draws; equivalence audit covers checkpoint values/dtypes and fixed-input forwards, not identical end-to-end noise to the failed native loader run.',
        'preprocessing':'native alpha-bound square crop and black RGB composition per supplied view; no generated views',
        'postprocessing':'native mesh fill_holes only; no sculpting, simplification or anatomy edits',
        'vertices':len(vertices),'faces':len(faces)})


def launch(args):
    from resources import GpuCounters,supervise
    from trials import environment
    path=EVIDENCE/'manifest.json';manifest=json.loads(path.read_text())
    if any(a['state']=='RUNNING' for a in manifest['attempts'].values()):
        raise RuntimeError('Observe the existing model workload first')
    key=f'{args.body}/trellis2-fp8/{args.label}'
    if key in manifest['attempts']:raise RuntimeError('Preserve the existing attempt')
    folder=ROOT/'recovery-20261025'/args.body/'trellis2-fp8'/args.label
    folder.mkdir(parents=True,exist_ok=False);out=folder/'artifact';out.mkdir()
    bindings=[{**manifest['inputs'][args.body][v],'view':v} for v in ('south','east','north')]
    for item in bindings:assert sha(item['path'])==item['sha256']
    save(out/'input-binding.json',bindings)
    code=folder/'code';code.mkdir();shutil.copyfile(Path(__file__),code/'trellis_fp8.py')
    shutil.copyfile(Path(__file__).with_name('bounded_weights.py'),code/'bounded_weights.py')
    attempt={'state':'RUNNING','path':str(folder),'reason':args.reason,
             'started_utc':datetime.now(timezone.utc).isoformat(),'complete_candidate':not args.decode_separately,
             'protocol':'native_named_three_view','input_views':bindings,
             'source_revision':subprocess.check_output(['git','rev-parse','HEAD'],cwd=SOURCE,text=True).strip(),
             'worker_sha256':sha(code/'trellis_fp8.py'),
             'bounded_loading':args.bounded_loading,'retire_flows':args.retire_flows,
             'decode_separately':args.decode_separately,
             'loader_sha256':sha(code/'bounded_weights.py')}
    manifest['attempts'][key]=attempt;save(path,manifest)
    gpu=GpuCounters()
    try:
        command=[str(ROOT/'envs/trellis2-fp8/Scripts/python.exe'),'-u','-B',
                 str(code/'trellis_fp8.py'),'--worker','--out',str(out)]
        if args.bounded_loading:command.append('--bounded-loading')
        if args.retire_flows:command.append('--retire-flows')
        if args.decode_separately:command.append('--decode-separately')
        result=supervise(command,
                         SOURCE,environment(args.scratch),folder/'measurement',gpu=gpu)
    finally:gpu.close()
    state=('INTERMEDIATE_EXPORTED' if args.decode_separately else 'EXPORTED') if result['exit_code']==0 else 'FAILED'
    attempt.update(state=state,result=result)
    save(path,manifest);print(json.dumps(attempt,indent=2));raise SystemExit(result['exit_code'])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--worker',action='store_true');parser.add_argument('--out',type=Path)
    parser.add_argument('--bounded-loading',action='store_true')
    parser.add_argument('--retire-flows',action='store_true')
    parser.add_argument('--decode-separately',action='store_true')
    parser.add_argument('--body',choices=['human','sheeptaur','dromad']);parser.add_argument('--label')
    parser.add_argument('--reason')
    parser.add_argument('--scratch',type=Path,default=SCRATCH)
    args=parser.parse_args()
    if args.retire_flows and not args.bounded_loading:parser.error('--retire-flows requires --bounded-loading')
    if args.worker:
        if args.out is None:parser.error('--out required')
        worker(args)
    else:
        if not all((args.body,args.label,args.reason)):parser.error('--body/--label/--reason required')
        if not args.label.replace('-','').isalnum():raise ValueError('Simple label required')
        launch(args)


if __name__=='__main__':main()
