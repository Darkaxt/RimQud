"""Complete the native ReconViaGen v0.5 mesh-conditioned hybrid geometry.

Continue the hash-bound native VGGT/DINOv2 coarse result. Native decimation,
hole filling and surface voxelization feed the published TRELLIS.2 shape flow,
joint adaptive-guidance fusion of all three drawings, and geometry decoder.
"""
import argparse
from datetime import datetime,timezone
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
WEIGHTS=ROOT/'weights/shared/trellis2-base'
EVIDENCE=REPO/'evidence/limbless-pilot-v1/3d-benchmark-recovery-v1'
SCRATCH=Path('D:/Temp/rimqud-3d-recovery-20261025')
PHASES=('voxelize','condition','lr','upsample','hr','decode')


def sha(path):
    with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def save(path,value):path.write_text(json.dumps(value,indent=2),encoding='utf-8')


def worker(args):
    sys.path[:0]=[str(SOURCE),str(SOURCE/'wheels/TRELLIS.2')]
    print('phase: import native hybrid dependencies '+args.phase,flush=True)
    import torch
    import trimesh
    from accelerate import init_empty_weights
    from bounded_weights import load_into_empty
    from trellis2.pipelines.trellis2_image_to_3d import Trellis2ImageTo3DPipeline
    from trellis2.pipelines import samplers
    from trellis2.modules.sparse import SparseTensor
    from trellis2 import models
    if not args.uncapped:
        torch.cuda.set_per_process_memory_fraction(9_500_000_000/torch.cuda.get_device_properties(0).total_memory)
    out=args.out;cfg=json.loads((WEIGHTS/'pipeline.json').read_text())['args']
    pipe=Trellis2ImageTo3DPipeline({});pipe._device=torch.device('cuda');pipe.low_vram=True
    pipe.shape_slat_normalization=cfg['shape_slat_normalization']
    spec=cfg['shape_slat_sampler']
    pipe.shape_slat_sampler=getattr(samplers,spec['name'])(**spec['args'])
    pipe.shape_slat_sampler_params=spec['params']
    loading=[]

    def load(name):
        base=WEIGHTS/cfg['models'][name];config=json.loads(base.with_suffix('.json').read_text())
        print('phase: stream native hybrid model '+name,flush=True)
        with init_empty_weights():module=getattr(models,config['name'])(**config['args'])
        entry=load_into_empty(module,base.with_suffix('.safetensors'),'cuda')
        entry['sha256']=sha(base.with_suffix('.safetensors'));loading.append(entry)
        module.requires_grad_(False);pipe.models[name]=module
        return module

    with torch.inference_mode():
        if args.phase=='voxelize':
            from types import SimpleNamespace
            from trellis.pipelines.trellis_hybrid_pipeline import TrellisHybridPipeline
            mesh=trimesh.load(out/'coarse.glb',force='mesh',process=False)
            # Invert MeshExtractResult.to_trimesh(transform_pose=True), which
            # exported raw Z-up vertices as (x,z,-y). No geometry editing.
            raw=mesh.vertices[:,[0,2,1]]*[1,-1,1]
            result=SimpleNamespace(vertices=torch.tensor(raw,dtype=torch.float32),
                                   faces=torch.tensor(mesh.faces,dtype=torch.int32))
            print('phase: native decimate(.95), hole fill(256/200), Open3D surface grid32',flush=True)
            coords=TrellisHybridPipeline._mesh_to_surface_coords(result,32,torch.device('cuda'))
            assert len(coords)>0,'Empty native hybrid surface'
            torch.save(coords.cpu(),out/'hybrid-coordinates.pt')
            save(out/'voxelization.json',{'native_method':'TrellisHybridPipeline._mesh_to_surface_coords',
                'simplify_ratio':.95,'fill_holes_max_hole_size':.04,'fill_holes_max_hole_nbe':55,
                'fill_holes_resolution':256,'fill_holes_num_views':200,'target_grid':32,'tokens':len(coords)})
        elif args.phase=='condition':
            from PIL import Image
            from types import SimpleNamespace
            from trellis.pipelines.trellis_hybrid_pipeline import TrellisHybridPipeline
            from trellis2.modules.image_feature_extractor import DinoV3FeatureExtractor
            feature=DinoV3FeatureExtractor(str(ROOT/'weights/shared/dinov3'));feature.model.requires_grad_(False)
            pipe.image_cond_model=feature
            hybrid=SimpleNamespace(trellis2_pipeline=pipe)
            conditions={512:[],1024:[]}
            for binding in json.loads((out/'input-binding.json').read_text()):
                assert sha(binding['path'])==binding['sha256'],'Bound drawing changed'
                image=TrellisHybridPipeline.preprocess_image(hybrid,Image.open(binding['path']).convert('RGBA'))
                image.save(out/('input-'+binding['view']+'.png'))
                for resolution in (512,1024):
                    cond=pipe.get_cond([image],resolution)
                    conditions[resolution].append({key:value.cpu() for key,value in cond.items()})
            assert all(len(values)==3 for values in conditions.values())
            torch.save(conditions,out/'native-conditions.pt')
        elif args.phase in ('lr','hr'):
            resolution=512 if args.phase=='lr' else 1024
            flow=load('shape_slat_flow_model_'+str(resolution))
            coord_file='hybrid-coordinates.pt' if args.phase=='lr' else 'hr-coordinates.pt'
            coords=torch.load(out/coord_file,weights_only=True).cuda()
            conditions=[{key:value.cuda() for key,value in item.items()} for item in
                        torch.load(out/'native-conditions.pt',weights_only=True)[resolution]]
            # Continue the recorded coarse run's CPU RNG after its SS draw and
            # exactly its one native SLat noise draw; the Euler loop is deterministic.
            rng_file='coarse-sampling-rng.pt' if args.phase=='lr' else 'lr-rng.pt'
            rng=torch.load(out/rng_file,weights_only=True)
            torch.set_rng_state(rng['cpu']);torch.cuda.set_rng_state(rng['cuda'])
            if args.phase=='lr':
                coarse=torch.load(out/'coarse-latent.pt',weights_only=True)
                torch.randn(coarse['coords'].shape[0],8)
            noise=SparseTensor(feats=torch.randn(len(coords),flow.in_channels).cuda(),coords=coords)
            latent=pipe._multi_image_sample(pipe.shape_slat_sampler,flow,noise,conditions,
                pipe.shape_slat_sampler_params,{},strategy='adaptive_guidance_weight',
                verbose=True,tqdm_desc=f'Native hybrid shape{resolution}, three-view adaptive guidance')
            std=torch.tensor(cfg['shape_slat_normalization']['std'])[None].cuda()
            mean=torch.tensor(cfg['shape_slat_normalization']['mean'])[None].cuda()
            latent=latent*std+mean
            latent_file='lr-latent.pt' if args.phase=='lr' else 'structured-latent.pt'
            torch.save({'feats':latent.feats.cpu(),'coords':latent.coords.cpu(),'resolution':resolution},out/latent_file)
            torch.save({'cpu':torch.get_rng_state(),'cuda':torch.cuda.get_rng_state()},out/(args.phase+'-rng.pt'))
        elif args.phase=='upsample':
            decoder=load('shape_slat_decoder');decoder.low_vram=True
            record=torch.load(out/'lr-latent.pt',weights_only=True)
            sparse=SparseTensor(feats=record['feats'].cuda(),coords=record['coords'].cuda())
            raw=decoder.upsample(sparse,upsample_times=4)
            coords=torch.cat([raw[:,:1],((raw[:,1:]+.5)/512*(1024//16)).int()],dim=1).unique(dim=0)
            torch.save(coords.cpu(),out/'hr-coordinates.pt')
            save(out/'hr-grid.json',{'resolution':1024,'tokens':len(coords),'max_num_tokens':49152,
                                    'native_minimum_resolution_stop':True})
        elif args.phase=='decode':
            import gc
            load('shape_slat_decoder')
            latent=torch.load(out/'structured-latent.pt',weights_only=True)
            sparse=SparseTensor(feats=latent['feats'].cuda(),coords=latent['coords'].cuda())
            meshes,subs=pipe.decode_shape_slat(sparse,1024);assert len(meshes)==1
            mesh=meshes[0]
            print('phase: native mesh decoded; release finished decoder and unused subdivision caches',flush=True)
            pipe.models.clear()
            del meshes,subs,sparse,latent
            gc.collect();torch.cuda.empty_cache()
            torch.save({'vertices':mesh.vertices.cpu(),'faces':mesh.faces.cpu()},out/'raw-mesh.pt')
            print('phase: native small-hole fill on released geometry',flush=True)
            mesh.fill_holes()
            vertices=mesh.vertices.cpu().numpy()[:,[0,2,1]]*[1,1,-1]
            faces=mesh.faces.cpu().numpy()
            trimesh.Trimesh(vertices=vertices,faces=faces,process=False).export(out/'mesh.glb')
            save(out/'worker.json',{'candidate':'reconviagen-v05','state':'exported','complete_candidate':True,
                'pipeline_type':'native1024_cascade mesh-conditioned hybrid, geometry only',
                'conditioning':'Native VGGT/DINOv2 joint coarse mesh then native three-view DINOv3 adaptive_guidance_weight',
                'seed':42,'shape_steps':cfg['shape_slat_sampler']['params']['steps'],
                'precision':'Native BF16 flow primitives, FP32 outer parameters/DINOv3, FP16 geometry decoder',
                'rng':'Continue recorded coarse SS RNG through its one native SLat noise draw; no seed search',
                'input_views':json.loads((out/'input-binding.json').read_text()),'geometry_only':True,'up_axis':'y',
                'vertices':len(vertices),'faces':len(faces),
                'postprocessing':'Published coarse decimation/hole-fill/voxelization plus native final small-hole fill and rigid export transform; no sculpting or anatomy editing'})
    save(out/('loading-'+args.phase+'.json'),loading)


def orchestrate(args):
    stages=[]
    for phase in (('decode',) if args.resume_latent else PHASES):
        row={'phase':phase,'state':'running'};stages.append(row);save(args.out/'stages.json',stages)
        start=time.perf_counter()
        argv=[sys.executable,'-u','-B',str(Path(__file__).resolve()),'--phase',phase,'--out',str(args.out)]
        if args.uncapped:argv.append('--uncapped')
        result=subprocess.run(argv)
        row.update(state='exited',exit_code=result.returncode,seconds=time.perf_counter()-start)
        save(args.out/'stages.json',stages)
        if result.returncode:raise SystemExit(result.returncode)


def launch(args):
    from resources import GpuCounters,supervise
    from trials import environment
    path=EVIDENCE/'manifest.json';manifest=json.loads(path.read_text())
    if any(a['state']=='RUNNING' for a in manifest['attempts'].values()):raise RuntimeError('Observe existing workload first')
    parent=manifest['attempts'][args.coarse_attempt]
    assert parent['state']=='INTERMEDIATE_EXPORTED' and parent['result']['all_descendants_exited']
    body,candidate=args.coarse_attempt.split('/')[:2];assert candidate=='reconviagen-v05'
    actual_revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=SOURCE,text=True).strip()
    assert actual_revision==parent['source_revision'],'Native hybrid source changed'
    assets=json.loads((REPO/'evidence/limbless-pilot-v1/3d-benchmark-setup-v1/asset-downloads.json').read_text())
    geometry_cfg=json.loads((WEIGHTS/'pipeline.json').read_text())['args']
    needed={'pipeline.json'}
    for name in ('shape_slat_flow_model_512','shape_slat_flow_model_1024','shape_slat_decoder'):
        needed.update(geometry_cfg['models'][name]+suffix for suffix in ('.json','.safetensors'))
    expected_assets={item['path'].replace('\\','/'):item for item in assets['trellis2-base']['files']}
    for relative in sorted(needed):
        assert sha(WEIGHTS/relative)==expected_assets[relative]['sha256'],'Native hybrid weight/config changed'
    for filename,receipt_name in (('model.safetensors','dinov3-download-receipt.json'),
                                  ('config.json','dinov3-config-receipt.json')):
        receipt=json.loads((EVIDENCE/receipt_name).read_text())
        assert sha(ROOT/'weights/shared/dinov3'/filename)==receipt['sha256'],'DINOv3 asset changed'
    key=f'{body}/reconviagen-v05/{args.label}'
    if key in manifest['attempts']:raise RuntimeError('Preserve existing attempt')
    coarse=Path(parent['path'])/'artifact';mesh=coarse/'mesh.glb'
    expected=json.loads((coarse/'proof/proof.json').read_text())['mesh_sha256']
    assert sha(mesh)==expected,'Reviewed coarse mesh changed'
    latent=coarse/'structured-latent.pt'
    # Fresh coarse runs own their SS RNG; a decode-only coarse continuation
    # keeps that RNG with its recorded parent sampling attempt.
    rng=coarse/'sampling-rng.pt'
    if not rng.is_file():
        rng=Path(manifest['attempts'][parent['continuation']['attempt']]['path'])/'artifact/sampling-rng.pt'
    assert rng.is_file(),'Recorded coarse SS RNG is required'
    folder=ROOT/'recovery-20261025'/body/candidate/args.label;folder.mkdir(parents=True,exist_ok=False)
    out=folder/'artifact';out.mkdir();code=folder/'code';code.mkdir()
    for name in ('recon_hybrid.py','bounded_weights.py'):shutil.copyfile(Path(__file__).with_name(name),code/name)
    for src,name in ((mesh,'coarse.glb'),(latent,'coarse-latent.pt'),(rng,'coarse-sampling-rng.pt')):
        shutil.copyfile(src,out/name);assert sha(src)==sha(out/name)
    save(out/'input-binding.json',parent['input_views'])
    attempt={'state':'RUNNING','path':str(folder),'reason':args.reason,'complete_candidate':True,
        'started_utc':datetime.now(timezone.utc).isoformat(),'protocol':'native_three_view_full_mesh_hybrid1024_cascade',
        'input_views':parent['input_views'],'source_revision':parent['source_revision'],
        'resource_profile':'uncapped' if args.uncapped else 'benchmark_10GB',
        'code':{p.name:sha(p) for p in code.iterdir()},
        'geometry_asset_revision':assets['trellis2-base']['revision'],
        'geometry_assets':{name:expected_assets[name] for name in sorted(needed)},
        'continuation':{'attempt':args.coarse_attempt,'mesh_sha256':expected,'mesh_path':str(mesh)}}
    if args.resume_latent:
        source_latent=args.resume_latent.resolve(strict=True)
        matches=[(k,a) for k,a in manifest['attempts'].items()
                 if k.startswith(body+'/reconviagen-v05/') and a.get('complete_candidate') and
                 (Path(a['path'])/'artifact/structured-latent.pt').resolve()==source_latent]
        if len(matches)!=1:raise ValueError('Resume must bind one recorded full hybrid latent')
        parent_key,hybrid_parent=matches[0]
        assert hybrid_parent['input_views']==parent['input_views'] and hybrid_parent['result']['all_descendants_exited']
        shutil.copyfile(source_latent,out/'structured-latent.pt')
        assert sha(source_latent)==sha(out/'structured-latent.pt')
        attempt['continuation']={'attempt':parent_key,'latent_sha256':sha(source_latent)}
    manifest['attempts'][key]=attempt;save(path,manifest)
    gpu=GpuCounters()
    argv=[str(ROOT/'envs/reconviagen-v05/Scripts/python.exe'),'-u','-B',
          str(code/'recon_hybrid.py'),'--phase','all','--out',str(out)]
    if args.resume_latent:argv+=['--resume-latent',str(source_latent)]
    if args.uncapped:argv.append('--uncapped')
    limits={'ram_limit':None,'vram_limit':None} if args.uncapped else {}
    try:result=supervise(argv,SOURCE,environment(args.scratch),folder/'measurement',gpu=gpu,**limits)
    finally:gpu.close()
    attempt.update(state='EXPORTED' if result['exit_code']==0 else 'FAILED',result=result)
    save(path,manifest);print(json.dumps(attempt,indent=2));raise SystemExit(result['exit_code'])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phase',choices=(*PHASES,'all'));parser.add_argument('--out',type=Path)
    parser.add_argument('--coarse-attempt');parser.add_argument('--label');parser.add_argument('--reason')
    parser.add_argument('--resume-latent',type=Path)
    parser.add_argument('--uncapped',action='store_true',help='Explicitly authorized measurement-only RAM/VRAM profile')
    parser.add_argument('--scratch',type=Path,default=SCRATCH)
    args=parser.parse_args()
    if args.phase:
        if args.out is None:parser.error('--out required')
        if args.phase=='all':orchestrate(args)
        else:worker(args)
    else:
        if not all((args.coarse_attempt,args.label,args.reason)):parser.error('Coarse attempt, label and reason required')
        if not args.label.replace('-','').isalnum():raise ValueError('Simple label required')
        launch(args)


if __name__=='__main__':main()
