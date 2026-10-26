"""Measured native Hi3D 512 refinement with exact cached conditioning and bounded loading."""
import argparse
from datetime import datetime,timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys

ROOT=Path('D:/Tools/RimQud/3d-benchmark-v1')
REPO=Path('C:/Users/darka/Documents/Projects/RimQud')
SOURCE=ROOT/'sources/hi3d-v1'
EVIDENCE=REPO/'evidence/limbless-pilot-v1/hi3d-v1-followup'
COARSE=REPO/'evidence/limbless-pilot-v1/3d-benchmark-recovery-v1'

def sha(path):
    result=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):result.update(block)
    return result.hexdigest()

def save(path,value):Path(path).write_text(json.dumps(value,indent=2),encoding='utf-8')

def pixels(image):
    return hashlib.sha256((image.mode+str(image.size)).encode()+image.tobytes()).hexdigest()

def flash_audit():
    import torch
    import flash_attn
    torch.manual_seed(42)
    errors=[]
    for length in (16,31):
        qkv=torch.randn(length,3,4,32,device='cuda',dtype=torch.float16)
        cumulative=torch.tensor([0,length],device='cuda',dtype=torch.int32)
        actual=flash_attn.flash_attn_varlen_qkvpacked_func(qkv,cumulative,length)
        q,k,v=(qkv[:,i].transpose(0,1).unsqueeze(0) for i in range(3))
        expected=torch.nn.functional.scaled_dot_product_attention(q,k,v).squeeze(0).transpose(0,1)
        error=float((actual-expected).abs().max());assert error<.01,error
        errors.append(error)
    q=torch.randn(12,4,32,device='cuda',dtype=torch.float16)
    kv=torch.randn(19,2,4,32,device='cuda',dtype=torch.float16)
    actual=flash_attn.flash_attn_varlen_kvpacked_func(q,kv,
        torch.tensor([0,12],device='cuda',dtype=torch.int32),
        torch.tensor([0,19],device='cuda',dtype=torch.int32),12,19)
    expected=torch.nn.functional.scaled_dot_product_attention(q.transpose(0,1).unsqueeze(0),
        kv[:,0].transpose(0,1).unsqueeze(0),kv[:,1].transpose(0,1).unsqueeze(0)).squeeze(0).transpose(0,1)
    cross_error=float((actual-expected).abs().max());assert cross_error<.01,cross_error
    return {'flash_attn':flash_attn.__version__,'self_attention_max_abs_errors':errors,'cross_attention_max_abs_error':cross_error,
        'purpose':'Actual Windows CUDA binary and packed variable-length kernel check; not a model fidelity score'}

def worker(args):
    import torch
    from PIL import Image
    from sparc3d.utils.image import prepare_image
    torch.cuda.set_per_process_memory_fraction(9_500_000_000/torch.cuda.get_device_properties(0).total_memory)
    out=args.out;binding=json.loads((out/'input-binding.json').read_text())
    assert sha(binding['image']['path'])==binding['image']['sha256']
    assert sha(binding['coarse_mesh'])==binding['coarse_mesh_sha256']
    prepared=prepare_image(Image.open(binding['image']['path']))
    if args.bounded_norm:
        from hi3d_bounded_norm import audit_and_install
        save(out/'norm-audit.json',audit_and_install())
    receipts=json.loads((EVIDENCE/'asset-receipts.json').read_text())
    for item in receipts:
        relevant=(item['repository'] in ('facebook/dinov2-large','openai/clip-vit-large-patch14')) if args.phase=='condition' else item['repository']=='hi3d-official/Hi3Dv1.0'
        if relevant:assert sha(item['path'])==item['sha256'],item['path']
    if args.phase=='decode':
        import trimesh
        from sparc3d import Sparc3DPipeline
        from sparc3d.pipelines import loader
        from sparc3d.nn.sparse.basic import SparseTensor
        continuation=json.loads((out/'decode-continuation.json').read_text())
        assert sha(args.decode_latent)==continuation['latent_sha256']
        pipe=Sparc3DPipeline(transformer_512=None,transformer_1024_loader=lambda:None,
            vae=loader.load_vae(ROOT/'weights/hi3d-v1'),conditioner=None,scheduler=None)
        pipe.vae.to('cuda');pipe._device=torch.device('cuda')
        data=torch.load(args.decode_latent,map_location='cpu',weights_only=True)
        latents=SparseTensor(feats=data['feats'].cuda(),coords=data['coords'].cuda())
        structure=data['structure_resolution'];del data
        print('phase: isolated native high-resolution VAE and mesh extraction',flush=True)
        decoded=pipe._decode_latents(latents,structure)
        mesh=pipe._postprocess_mesh(pipe._extract_mesh(decoded),target_face_count=1_000_000)
        mesh.export(out/'mesh.glb')
        save(out/'worker.json',{'candidate':'hi3d-v1','state':'exported','complete_candidate':True,
            'geometry_only':True,'up_axis':'y','seed':42,'resolution':args.resolution,
            'vertices':len(mesh.vertices),'faces':len(mesh.faces),'input_binding':binding,
            'decode_continuation':continuation,'method':'Native VAE, extraction and postprocessing on unchanged saved latent; no resampling'})
    elif args.phase=='condition':
        audit=flash_audit();save(out/'kernel-audit.json',audit)
        from sparc3d.models.conditioners.image import ImageConditioner
        print('phase: native FP32 DINOv2/CLIP conditioning',flush=True)
        conditioner=ImageConditioner(local_files_only=True,dino_model_id=ROOT/'weights/shared/hi3d-dinov2',
            clip_model_id=ROOT/'weights/shared/hi3d-clip').to('cuda')
        condition=conditioner(prepared).detach().cpu()
        assert list(condition.shape)==[1,2917,2048] and condition.dtype==torch.float32
        torch.save(condition,out/'condition.pt');prepared.save(out/'prepared.png')
        save(out/'conditioning.json',{'condition_sha256':sha(out/'condition.pt'),
            'prepared_pixels_sha256':pixels(prepared),'shape':list(condition.shape),'dtype':str(condition.dtype),
            'native_method':'Unmodified ImageConditioner.forward on unmodified prepare_image output'})
    else:
        import gc
        import trimesh
        from accelerate import init_empty_weights
        from bounded_weights import load_into_empty
        from sparc3d import Sparc3DPipeline
        from sparc3d.pipelines import loader
        from sparc3d.models.transformers import Sparc3DTransformer,Sparc3DTransformerConfig
        condition_record=json.loads((out/'conditioning.json').read_text())
        assert condition_record['prepared_pixels_sha256']==pixels(prepared)
        assert condition_record['condition_sha256']==sha(out/'condition.pt')
        class CachedConditioner(torch.nn.Module):
            def __init__(self):
                super().__init__()
                self.register_buffer('condition',torch.load(out/'condition.pt',map_location='cpu',weights_only=True))
            def forward(self,image):
                assert pixels(image)==condition_record['prepared_pixels_sha256']
                return self.condition
        loading=[]
        def load_transformer(root,name):
            config=Sparc3DTransformerConfig.from_dict(json.loads((root/name/'config.json').read_text()))
            with init_empty_weights():model=Sparc3DTransformer(config)
            item=load_into_empty(model,root/name/'model.safetensors','cuda')
            loading.append(item);save(out/'loading.json',loading)
            return model.requires_grad_(False)
        loader.load_transformer=load_transformer
        loader.load_conditioner=lambda **kwargs:CachedConditioner().eval()
        def progress(event):
            print(f'phase: native refinement pass{event.pass_index+1}/{event.num_passes} step{event.step}/{event.num_inference_steps}',flush=True)
        if args.continue_pass:
            root=ROOT/'weights/hi3d-v1'
            pipe=Sparc3DPipeline(transformer_512=None,transformer_1024=load_transformer(root,'transformer_1024'),
                vae=loader.load_vae(root),conditioner=CachedConditioner(),scheduler=loader.load_scheduler(root),
                progress_callback=progress)
            pipe.vae.to('cuda');pipe.conditioner.to('cuda');pipe._device=torch.device('cuda')
        else:
            pipe=Sparc3DPipeline.from_pretrained(ROOT/'weights/hi3d-v1',local_files_only=True,progress_callback=progress).to('cuda')
        sample=pipe._sample_latents
        def record_latent(transformer,*values,**options):
            result=sample(transformer,*values,**options)
            stage_resolution=transformer.config.resolution*8
            torch.save({'feats':result.feats.cpu(),'coords':result.coords.cpu(),
                'generator_state':values[4].get_state(),'structure_resolution':transformer.config.resolution},
                out/f'native-latent-{stage_resolution}.pt')
            # No later 512 pass uses these weights, or the flow's sparse caches.
            # Native VAE reads only feats/coords and reconstructs its own Point.
            transformer.to_empty(device='meta');result._spatial_cache.clear()
            gc.collect();torch.cuda.empty_cache()
            print('phase: native VAE decoding; finished flow weights retired',flush=True)
            return result
        pipe._sample_latents=record_latent
        extract=pipe._extract_mesh;extracted=[]
        def record_mesh(decoded):
            mesh=extract(decoded);stage=((1024,) if args.continue_pass else (512,1024))[len(extracted)]
            mesh.export(out/f'native-pass-{stage}.glb');extracted.append(stage)
            return mesh
        pipe._extract_mesh=record_mesh
        print(f'phase: native voxelization and {args.resolution} refinement, seed42, 25 updates/pass',flush=True)
        if args.continue_pass:
            record=json.loads((out/'pass-continuation.json').read_text())
            assert sha(args.continue_pass/'native-pass-512.glb')==record['mesh_sha256']
            assert sha(args.continue_pass/'native-latent-512.pt')==record['latent_sha256']
            mesh=trimesh.load(args.continue_pass/'native-pass-512.glb',force='mesh',process=False)
            state=torch.load(args.continue_pass/'native-latent-512.pt',map_location='cpu',weights_only=True)['generator_state']
            generator=torch.Generator(device='cpu');generator.set_state(state)
            coords=pipe._adaptive_voxelize(mesh,128,90_000)
            torch.save(coords.cpu(),out/'continued-coordinates.pt')
            result=pipe.refine_voxels(Image.open(binding['image']['path']),coords,
                structure_resolution=128,resolution=1024,num_inference_steps=25,generator=generator)
        else:
            mesh=trimesh.load(binding['coarse_mesh'],force='mesh',process=False)
            result=pipe(Image.open(binding['image']['path']),mesh,resolution=args.resolution,num_inference_steps=25,seed=42)
        assert result.resolution==args.resolution and len(result.mesh.faces)>0
        result.mesh.export(out/'mesh.glb')
        save(out/'worker.json',{'candidate':'hi3d-v1','state':'exported','complete_candidate':True,
            'geometry_only':True,'up_axis':'y','seed':42,'resolution':args.resolution,'scheduler_updates_per_pass':25,
            'vertices':len(result.mesh.vertices),'faces':len(result.mesh.faces),
            'input_binding':binding,'conditioning':'Native single-image DINOv2/CLIP FP32 features cached exactly between measured jobs',
            'loading':'Strict original mixed-dtype tensors streamed into meta constructors; no quantization',
            'postprocessing':'Unmodified Hi3D native component filtering, hole filling, simplification and unit-radius normalization',
            'pass_continuation':str(args.continue_pass) if args.continue_pass else None,
            'bounded_norm':args.bounded_norm,
            'runtime':'Experimental native Windows Python3.10 torch2.8+cu128, real FlashAttention2.7.4.post1 kernels; upstream validation used Linux torch2.5+cu124'})
    save(out/('allocator-'+args.phase+'.json'),{'peak_allocated':torch.cuda.max_memory_allocated(),
        'peak_reserved':torch.cuda.max_memory_reserved(),'torch':torch.__version__,'cuda':torch.version.cuda})

def launch(args):
    from resources import GpuCounters,supervise
    from trials import environment
    summary=json.loads((COARSE/'verified-results.json').read_text())
    matches=[r for r in summary['exports'] if r['body']==args.body and r['candidate']=='triposg']
    assert len(matches)==1 and matches[0]['proof_verified']
    coarse=matches[0];coarse_path=Path(coarse['independent_review'])
    review=json.loads(coarse_path.read_text())
    source_manifest=json.loads((COARSE/'manifest.json').read_text())
    coarse_artifact=Path(source_manifest['attempts'][coarse['attempt']]['path'])/'artifact'
    mesh=coarse_artifact/'mesh.glb'
    assert sha(mesh)==coarse['mesh_sha256']
    assert json.loads((coarse_artifact/'proof/proof.json').read_text())['mesh_sha256']==sha(mesh)
    binding={'body':args.body,'image':source_manifest['inputs'][args.body]['south'],
        'source_drawings':source_manifest['inputs'][args.body],'coarse_mesh':str(mesh),
        'coarse_mesh_sha256':sha(mesh),'coarse_proof':str(coarse_artifact/'proof/proof.json'),
        'coarse_review':str(coarse_path),'conditioning_support':'One front reference, native Hi3D API; side/back used for evaluation'}
    target=EVIDENCE/'manifest.json'
    manifest=json.loads(target.read_text()) if target.exists() else {'schema':'rimqud.hi3d-refinement.v1','status':'ACTIVE','attempts':{}}
    assert not any(a['state']=='RUNNING' for a in manifest['attempts'].values())
    key=f'{args.body}/{args.label}';assert key not in manifest['attempts']
    folder=ROOT/'refinement-20261026'/args.body/'hi3d-v1'/args.label
    out=folder/'artifact';out.mkdir(parents=True,exist_ok=False);save(out/'input-binding.json',binding)
    code=folder/'code';code.mkdir()
    for name in ('hi3d_trial.py','bounded_weights.py','hi3d_bounded_norm.py'):shutil.copyfile(Path(__file__).with_name(name),code/name)
    phases=['condition','refine']
    if args.resume_condition:
        for name in ('condition.pt','conditioning.json','prepared.png','kernel-audit.json'):
            shutil.copyfile(args.resume_condition/name,out/name)
        prior=json.loads((args.resume_condition/'input-binding.json').read_text())
        assert prior['image']['sha256']==binding['image']['sha256']
        phases=['refine']
    continuation=None
    if args.continue_pass:
        assert args.resolution==1024 and args.resume_condition
        continuation={'artifact':str(args.continue_pass),'mesh_sha256':sha(args.continue_pass/'native-pass-512.glb'),
            'latent_sha256':sha(args.continue_pass/'native-latent-512.pt'),
            'method':'Fresh native128 support from exact saved first-pass mesh; restore CPU generator state at that pass boundary; no resampling first pass'}
        save(out/'pass-continuation.json',continuation)
    decode_continuation=None
    if args.decode_latent:
        assert args.resolution==1024
        decode_continuation={'path':str(args.decode_latent),'latent_sha256':sha(args.decode_latent),
            'method':'Exact sampled native1024 latent in fresh VAE-only process'}
        save(out/'decode-continuation.json',decode_continuation)
        phases=['decode']
    attempt={'state':'RUNNING','path':str(folder),'started_utc':datetime.now(timezone.utc).isoformat(),
        'reason':args.reason,'resolution':args.resolution,'bounded_norm':args.bounded_norm,
        'resource_profile':'vram10GB_ram_measured_only' if args.unlimited_ram else 'ram10GB_vram10GB',
        'worker_sha256':sha(code/'hi3d_trial.py'),'norm_helper_sha256':sha(code/'hi3d_bounded_norm.py'),'input_binding':binding,
        'resume_condition':str(args.resume_condition) if args.resume_condition else None,
        'pass_continuation':continuation,'decode_continuation':decode_continuation,'phases':{}}
    manifest['attempts'][key]=attempt;save(target,manifest)
    env=environment(args.scratch)
    env.update(CUDA_PATH=str(ROOT/'cuda-12.8'),CUDA_HOME=str(ROOT/'cuda-12.8'),
        PATH=str(ROOT/'cuda-12.8/bin')+os.pathsep+env['PATH'],MAX_JOBS='1',
        TRITON_CACHE_DIR=str(ROOT/'cache/triton-hi3d'),PYTHONPATH=str(SOURCE))
    gpu=GpuCounters()
    try:
        for phase in phases:
            print('launch measured phase: '+phase,flush=True)
            command=[str(ROOT/'envs/hi3d-v1/Scripts/python.exe'),'-u','-B',str(code/'hi3d_trial.py'),
                '--worker','--phase',phase,'--out',str(out),'--resolution',str(args.resolution)]
            if args.continue_pass:command+=['--continue-pass',str(args.continue_pass)]
            if args.bounded_norm:command.append('--bounded-norm')
            if args.decode_latent:command+=['--decode-latent',str(args.decode_latent)]
            result=supervise(command,SOURCE,env,folder/('measurement-'+phase),
                ram_limit=None if args.unlimited_ram else 10_000_000_000,
                vram_limit=10_000_000_000,gpu=gpu)
            attempt['phases'][phase]=result;save(target,manifest)
            if result['exit_code']!=0:break
    finally:gpu.close()
    attempt['state']='EXPORTED' if result['exit_code']==0 and (out/'mesh.glb').is_file() else 'FAILED'
    save(target,manifest)
    print(json.dumps({'attempt':key,'state':attempt['state'],'phases':attempt['phases']},indent=2))
    raise SystemExit(result['exit_code'])

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--worker',action='store_true');parser.add_argument('--phase',choices=['condition','refine','decode'])
    parser.add_argument('--out',type=Path);parser.add_argument('--body',choices=['human','sheeptaur','dromad'])
    parser.add_argument('--label');parser.add_argument('--scratch',type=Path);parser.add_argument('--reason')
    parser.add_argument('--resume-condition',type=Path)
    parser.add_argument('--resolution',type=int,choices=[512,1024],default=512)
    parser.add_argument('--continue-pass',type=Path)
    parser.add_argument('--bounded-norm',action='store_true')
    parser.add_argument('--unlimited-ram',action='store_true')
    parser.add_argument('--decode-latent',type=Path)
    args=parser.parse_args()
    if args.worker:worker(args)
    else:
        assert all((args.body,args.label,args.scratch,args.reason))
        assert args.label.replace('-','').isalnum()
        launch(args)
