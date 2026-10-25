"""Measured native ReconViaGen coarse geometry; not the completed v0.5 hybrid.

Use the published VGGT/DINOv2 -> SS -> SLat -> mesh equations and checkpoint
defaults. Each completed phase exits before the next loads its weights. The
later TRELLIS.2/DINOv3 shape stage remains a required, separately tracked step.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

ROOT=Path('D:/Tools/RimQud/3d-benchmark-v1')
REPO=Path('C:/Users/darka/Documents/Projects/RimQud')
SOURCE=ROOT/'sources/reconviagen-v05'
WEIGHTS=ROOT/'weights/shared/recon-vggt'
EVIDENCE=REPO/'evidence/limbless-pilot-v1/3d-benchmark-recovery-v1'
PHASES=('features','conditioning','sparse','slat','decode')


def sha(path):
    with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def save_json(path,value):path.write_text(json.dumps(value,indent=2),encoding='utf-8')


def worker(args):
    import gc
    import torch
    from accelerate import init_empty_weights
    from bounded_weights import load_into_empty
    if not args.uncapped:
        torch.cuda.set_per_process_memory_fraction(9_500_000_000/torch.cuda.get_device_properties(0).total_memory)
    sys.path[:0]=[str(SOURCE),str(SOURCE/'wheels/vggt')]
    from trellis.pipelines.trellis_image_to_3d import TrellisVGGTTo3DPipeline
    from trellis.pipelines import samplers
    from trellis import models
    from torchvision import transforms
    cfg=json.loads((WEIGHTS/'pipeline.json').read_text())['args']
    out=args.out
    loading=[]

    class PhasePipeline(TrellisVGGTTo3DPipeline):
        @property
        def device(self):return torch.device('cuda')
    pipe=PhasePipeline()
    pipe.models={}
    pipe.VGGT_dtype=torch.bfloat16 if torch.cuda.get_device_capability()[0]>=8 else torch.float16
    for kind in ('sparse_structure','slat'):
        spec=cfg[kind+'_sampler']
        setattr(pipe,kind+'_sampler',getattr(samplers,spec['name'])(**spec['args']))
        setattr(pipe,kind+'_sampler_params',spec['params'])
    pipe.slat_normalization=cfg['slat_normalization']

    def load(name):
        print('phase: load '+name,flush=True)
        base=WEIGHTS/cfg['models'][name]
        spec=json.loads(base.with_suffix('.json').read_text())
        with init_empty_weights():module=getattr(models,spec['name'])(**spec['args'])
        # Recon's dense reg_c is read by FlexiCubes. Unlike Hi3DGen, it must stay.
        loading.append(load_into_empty(module,base.with_suffix('.safetensors'),'cuda'))
        loading[-1]['sha256']=sha(base.with_suffix('.safetensors'))
        pipe.models[name]=module
        if name in ('sparse_structure_vggt_cond','slat_vggt_cond'):
            setattr(pipe,name,module)
        return module

    def retire(name):
        del pipe.models[name]
        if hasattr(pipe,name):delattr(pipe,name)
        gc.collect();torch.cuda.empty_cache()

    with torch.inference_mode():
        if args.phase=='features':
            from PIL import Image
            from types import SimpleNamespace
            from trellis.pipelines.trellis_hybrid_pipeline import TrellisHybridPipeline
            from vggt.models.aggregator import Aggregator
            paths=json.loads((out/'input-binding.json').read_text())
            hybrid=SimpleNamespace(trellis2_pipeline=SimpleNamespace(low_vram=True))
            images=[]
            for item in paths:
                assert sha(item['path'])==item['sha256'],'Input drift'
                image=Image.open(item['path']).convert('RGBA')
                assert image.getchannel('A').getextrema()[0]<255,'Real alpha required'
                prepared=TrellisHybridPipeline.preprocess_image(hybrid,image)
                prepared.save(out/('input-'+item['view']+'.png'));images.append(prepared)
            vg_dir=ROOT/'weights/shared/vggt-object'
            vg_cfg=json.loads((vg_dir/'config.json').read_text())
            print('phase: load native VGGT aggregator',flush=True)
            with init_empty_weights():aggregator=Aggregator(**vg_cfg)
            loading.append(load_into_empty(aggregator,vg_dir/'model.safetensors','cuda',prefix='aggregator.'))
            loading[-1]['sha256']=sha(vg_dir/'model.safetensors')
            # Inference needs no parameter gradients. PyTorch's autocast cache
            # otherwise retains BF16 copies of all FP32 gradient-bearing leaves.
            # Native-block audit proves bit-exact outputs with FP32 values intact.
            aggregator.requires_grad_(False)
            loading[-1]['inference_parameters_frozen']=True
            loading[-1]['weight_precision']='original FP32; native BF16 autocast unchanged'
            pipe.VGGT_model=SimpleNamespace(aggregator=aggregator)
            print('phase: joint three-view VGGT features',flush=True)
            tokens,_=pipe.vggt_feat(images)
            assert tokens[0].shape[0:2]==(1,3),'Joint VGGT view batch lost'
            torch.save([t.cpu() for t in tokens],out/'vggt-features.pt')
            del tokens,aggregator,pipe.VGGT_model
            gc.collect();torch.cuda.empty_cache()
            print('phase: native DINOv2 features',flush=True)
            with init_empty_weights():
                encoder=torch.hub.load(str(ROOT/'cache/torch/hub/facebookresearch_dinov2_main'),
                    cfg['image_cond_model'],source='local',pretrained=False)
            dino=ROOT/'cache/torch/hub/checkpoints/dinov2_vitl14_reg4_pretrain.pth'
            state=torch.load(dino,map_location='cpu',weights_only=True,mmap=True)
            encoder.load_state_dict(state,strict=True,assign=True)
            del state
            pipe.models['image_cond_model']=encoder.eval().cuda()
            pipe.image_cond_model_transform=transforms.Compose([
                transforms.Normalize(mean=[.485,.456,.406],std=[.229,.224,.225])])
            encoded=pipe.encode_image(images).reshape(1,3,-1,1024)
            torch.save(encoded.cpu(),out/'dino-features.pt')
            loading.append({'checkpoint':str(dino),'sha256':sha(dino),
                            'loading':'native FP32 meta/mmap assignment'})
        elif args.phase=='conditioning':
            tokens=[t.cuda() for t in torch.load(out/'vggt-features.pt',weights_only=True)]
            encoded=torch.load(out/'dino-features.pt',weights_only=True).cuda()
            load('sparse_structure_vggt_cond')
            ss=pipe.get_ss_cond(encoded[:,:,5:],tokens,1)
            torch.save({k:v.cpu() for k,v in ss.items()},out/'ss-conditioning.pt')
            del ss;retire('sparse_structure_vggt_cond')
            load('slat_vggt_cond')
            slat=pipe.get_slat_cond(encoded,tokens,1)
            assert len(slat['cond'])==3,'Native per-view SLat conditioning lost'
            torch.save({k:[v.cpu() for v in values] for k,values in slat.items()},out/'slat-conditioning.pt')
        elif args.phase=='sparse':
            flow=load('sparse_structure_flow_model');load('sparse_structure_decoder')
            cond={k:v.cuda() for k,v in torch.load(out/'ss-conditioning.pt',weights_only=True).items()}
            # Native run() seeds immediately before deterministic feature work;
            # CPU noise generation therefore starts from seed42 here as well.
            torch.manual_seed(42)
            noise=torch.randn(1,flow.in_channels,flow.resolution,flow.resolution,flow.resolution).cuda()
            coords=pipe.sample_sparse_structure(cond,noise=noise)
            torch.save(coords.cpu(),out/'sparse-coordinates.pt')
            torch.save({'cpu':torch.get_rng_state(),'cuda':torch.cuda.get_rng_state()},out/'sampling-rng.pt')
        elif args.phase=='slat':
            load('slat_flow_model')
            cond={k:[v.cuda() for v in values] for k,values in
                  torch.load(out/'slat-conditioning.pt',weights_only=True).items()}
            coords=torch.load(out/'sparse-coordinates.pt',weights_only=True).cuda()
            rng=torch.load(out/'sampling-rng.pt',weights_only=True)
            torch.set_rng_state(rng['cpu']);torch.cuda.set_rng_state(rng['cuda'])
            slat=pipe.sample_slat(cond,coords)
            torch.save({'feats':slat.feats.cpu(),'coords':slat.coords.cpu()},out/'structured-latent.pt')
        elif args.phase=='decode':
            from trellis.modules.sparse import SparseTensor
            from trellis.representations.mesh.flexicube import FlexiCubes
            from bounded_flexicubes import normalize_surface_weights
            FlexiCubes._normalize_weights=normalize_surface_weights
            load('slat_decoder_mesh')
            # Keep the trained feature layout/output layer; omit only the dense
            # color interpolation unused by this neutral geometry benchmark.
            # Full-mesher audit verifies unchanged geometry and face indices.
            pipe.models['slat_decoder_mesh'].mesh_extractor.use_color=False
            latent=torch.load(out/'structured-latent.pt',weights_only=True)
            slat=SparseTensor(feats=latent['feats'].cuda(),coords=latent['coords'].cuda())
            mesh=pipe.decode_slat(slat,['mesh'])['mesh'][0].to_trimesh(transform_pose=True)
            mesh.export(out/'mesh.glb')
            save_json(out/'worker.json',{'candidate':'reconviagen-v05','state':'intermediate_exported',
                'complete_candidate':False,'geometry_stage':'native VGGT/DINOv2 coarse mesh',
                'required_remaining_stage':'native TRELLIS.2/DINOv3 hybrid shape reconstruction and final decoding',
                'seed':42,'sparse_steps':25,'slat_steps':25,'guidance':5,'rescale_t':3,
                'input_views':json.loads((out/'input-binding.json').read_text()),
                'conditioning':'native VGGT joint batch of three drawings and both native learned view-fusion modules',
                'geometry_only':True,'up_axis':'y','vertices':len(mesh.vertices),'faces':len(mesh.faces)})
    save_json(out/('loading-'+args.phase+'.json'),loading)


def orchestrate(args):
    stages=[]
    for phase in (('decode',) if args.resume_latent else PHASES):
        entry={'phase':phase,'state':'running'};stages.append(entry)
        save_json(args.out/'stages.json',stages)
        start=time.perf_counter()
        argv=[sys.executable,'-u','-B',str(Path(__file__).resolve()),'--phase',phase,'--out',str(args.out)]
        if args.uncapped:argv.append('--uncapped')
        result=subprocess.run(argv,check=False)
        entry.update(state='exited',exit_code=result.returncode,seconds=time.perf_counter()-start)
        save_json(args.out/'stages.json',stages)
        if result.returncode:raise SystemExit(result.returncode)


def launch(args):
    from resources import GpuCounters,supervise
    from trials import environment
    manifest_path=EVIDENCE/'manifest.json'
    manifest=json.loads(manifest_path.read_text())
    if any(a['state']=='RUNNING' for a in manifest['attempts'].values()):
        raise RuntimeError('Observe the existing workload first')
    key=f'{args.body}/reconviagen-v05/{args.label}'
    if key in manifest['attempts']:raise RuntimeError('Preserve the recorded attempt')
    folder=ROOT/'recovery-20261025'/args.body/'reconviagen-v05'/args.label
    folder.mkdir(parents=True,exist_ok=False)
    out=folder/'artifact';out.mkdir()
    bindings=[{**manifest['inputs'][args.body][v],'view':v} for v in ('south','east','north')]
    for item in bindings:assert sha(item['path'])==item['sha256']
    save_json(out/'input-binding.json',bindings)
    code=folder/'code';code.mkdir()
    for name in ('recon_coarse.py','bounded_weights.py','bounded_flexicubes.py'):
        shutil.copyfile(Path(__file__).with_name(name),code/name)
    attempt={'state':'RUNNING','path':str(folder),'reason':args.reason,
        'started_utc':datetime.now(timezone.utc).isoformat(),'protocol':'native_multi_image_coarse_intermediate',
        'complete_candidate':False,'input_views':bindings,
        'resource_profile':'uncapped' if args.uncapped else 'benchmark_10GB',
        'source_revision':subprocess.check_output(['git','rev-parse','HEAD'],cwd=SOURCE,text=True).strip(),
        'code':{p.name:sha(p) for p in code.iterdir()}}
    if args.resume_latent:
        latent=args.resume_latent.resolve(strict=True)
        matches=[(k,a) for k,a in manifest['attempts'].items()
                 if k.startswith(args.body+'/reconviagen-v05/') and
                 (Path(a['path'])/'artifact/structured-latent.pt').resolve()==latent]
        if len(matches)!=1:raise ValueError('Continuation must bind one recorded ReconViaGen latent')
        parent_key,parent=matches[0]
        assert parent['input_views']==bindings,'Continuation input views differ'
        assert parent['result']['all_descendants_exited'],'Observe the original workload first'
        attempt['continuation']={'attempt':parent_key,'latent_sha256':sha(latent)}
        shutil.copyfile(latent,out/'structured-latent.pt')
        assert sha(out/'structured-latent.pt')==sha(latent),'Latent copy differs'
    manifest['attempts'][key]=attempt;save_json(manifest_path,manifest)
    gpu=GpuCounters()
    try:
        argv=[str(ROOT/'envs/reconviagen-v05/Scripts/python.exe'),'-u','-B',
            str(code/'recon_coarse.py'),'--phase','all','--out',str(out)]
        if args.resume_latent:argv+=['--resume-latent',str(latent)]
        if args.uncapped:argv.append('--uncapped')
        limits={'ram_limit':None,'vram_limit':None} if args.uncapped else {}
        result=supervise(argv,SOURCE,
            environment(args.scratch),folder/'measurement',gpu=gpu,**limits)
    finally:gpu.close()
    attempt.update(state='INTERMEDIATE_EXPORTED' if result['exit_code']==0 else 'FAILED',result=result)
    save_json(manifest_path,manifest);print(json.dumps(attempt,indent=2))
    raise SystemExit(result['exit_code'])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phase',choices=(*PHASES,'all'))
    parser.add_argument('--out',type=Path)
    parser.add_argument('--resume-latent',type=Path)
    parser.add_argument('--body',choices=['human','sheeptaur','dromad'])
    parser.add_argument('--label');parser.add_argument('--reason')
    parser.add_argument('--uncapped',action='store_true',help='Explicitly authorized measurement-only RAM/VRAM profile')
    parser.add_argument('--scratch',type=Path,default=Path('D:/Temp/rimqud-3d-recovery-20261025'))
    args=parser.parse_args()
    if args.phase:
        if args.out is None:parser.error('--out required for phase worker')
        if args.phase=='all':orchestrate(args)
        else:worker(args)
    else:
        if not all((args.body,args.label,args.reason)):parser.error('--body/--label/--reason required')
        if not args.label.replace('-','').isalnum():raise ValueError('Simple label required')
        launch(args)


if __name__=='__main__':main()
