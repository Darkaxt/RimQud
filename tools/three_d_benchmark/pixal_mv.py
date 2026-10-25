"""Sequential native Pixal3D multi-view geometry with measured phase residency.

The native run_mv geometry stages are kept in their published order. Each phase
loads only its required exact models; RNG state crosses the process boundary.
Texture sampling is omitted from this neutral-geometry comparison.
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
SOURCE=ROOT/'sources/pixal3d';WEIGHTS=ROOT/'weights/pixal3d'
EVIDENCE=REPO/'evidence/limbless-pilot-v1/3d-benchmark-recovery-v1'
SCRATCH=Path('D:/Temp/rimqud-3d-recovery-20261025')
PHASES=('ss','lr','upsample','hr','decode')


def sha(path):
    with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def save(path,value):path.write_text(json.dumps(value,indent=2),encoding='utf-8')


def worker(args):
    sys.path.insert(0,str(SOURCE))
    import gc
    import torch
    from accelerate import init_empty_weights
    from bounded_weights import load_into_empty
    from pixal3d.pipelines.pixal3d_mv_image_to_3d import Pixal3DMVImageTo3DPipeline
    from pixal3d.pipelines import samplers
    from pixal3d import models
    from pixal3d.modules.sparse import SparseTensor
    from pixal3d.trainers.flow_matching.mixins.image_conditioned_proj import DinoV3ProjMultiViewFeatureExtractor
    torch.cuda.set_per_process_memory_fraction(9_500_000_000/torch.cuda.get_device_properties(0).total_memory)
    out=args.out;cfg=json.loads((WEIGHTS/'pipeline_mv.json').read_text())['args']
    pipe=Pixal3DMVImageTo3DPipeline({})
    pipe._device=torch.device('cuda');pipe.low_vram=True
    pipe.shape_slat_normalization=cfg['shape_slat_normalization']
    for kind in ('sparse_structure','shape_slat'):
        spec=cfg[kind+'_sampler']
        setattr(pipe,kind+'_sampler',getattr(samplers,spec['name'])(**spec['args']))
        setattr(pipe,kind+'_sampler_params',spec['params'])
    loading=[]

    def load(name):
        base=WEIGHTS/cfg['models'][name];spec=json.loads(base.with_suffix('.json').read_text())
        print('phase: stream native model '+name,flush=True)
        with init_empty_weights():module=getattr(models,spec['name'])(**spec['args'])
        retained=()
        if getattr(module,'rope_phases',None) is not None:
            from pixal3d.modules.attention import RotaryPositionEmbedder
            embedder=RotaryPositionEmbedder(module.model_channels//module.num_heads,3)
            coords=torch.meshgrid(*[torch.arange(module.resolution) for _ in range(3)],indexing='ij')
            module.rope_phases=embedder(torch.stack(coords,dim=-1).reshape(-1,3));retained=('rope_phases',)
        entry=load_into_empty(module,base.with_suffix('.safetensors'),'cuda',retained_buffers=retained)
        entry['sha256']=sha(base.with_suffix('.safetensors'));loading.append(entry)
        module.requires_grad_(False);pipe.models[name]=module
        return module

    def rng_save(name):
        torch.save({'cpu':torch.get_rng_state(),'cuda':torch.cuda.get_rng_state()},out/(name+'-rng.pt'))

    def rng_restore(name):
        state=torch.load(out/(name+'-rng.pt'),weights_only=True)
        torch.set_rng_state(state['cpu']);torch.cuda.set_rng_state(state['cuda'])

    def latent_read(name):
        record=torch.load(out/(name+'.pt'),weights_only=True)
        return SparseTensor(feats=record['feats'].cuda(),coords=record['coords'].cuda())

    def latent_save(name,value):
        torch.save({'feats':value.feats.cpu(),'coords':value.coords.cpu()},out/(name+'.pt'))

    def condition(stage,coords=None,grid_override=None):
        from inference_mv import load_views,check_main_view
        # Keep native feature upsampler compilation/cache task-local.
        import os
        cache=ROOT/'cache/flex-gemm';cache.mkdir(parents=True,exist_ok=True)
        os.environ['FLEX_GEMM_AUTOTUNE_CACHE_PATH']=str(cache/'pixal-mv.json')
        from pixal_views import audit_projection
        if stage=='ss':save(out/'projection-audit.json',audit_projection())
        views=load_views(str(out/'views'));check_main_view(views)
        assert views['images'][512].shape[:2]==(1,3),'Three-view input batch required'
        options={'model_name':str(ROOT/'weights/shared/dinov3'),'image_size':512 if stage!='hr' else 1024,
                 'grid_resolution':16 if stage=='ss' else 32 if stage=='lr' else 64,
                 'multiview_fusion':'average'}
        if stage!='ss':options.update(use_naf_upsample=True,naf_target_size=512)
        extractor=DinoV3ProjMultiViewFeatureExtractor(**options).eval()
        if stage!='ss':
            import types
            native_features=extractor.extract_features
            def features_then_retire(self,image):
                print('phase: native DINO features '+stage,flush=True)
                result=native_features(image)
                expected=result.clone()
                # DINO has no more forwards in this phase. NAF and projection
                # use its output tensors and config, not its learned weights.
                self.model.to_empty(device='meta')
                assert all(p.is_meta for p in self.model.parameters())
                assert torch.equal(result,expected),'Retirement changed feature output'
                save(out/(stage+'-feature-retirement.json'),{
                    'native_feature_forward_unchanged':True,'output_equal_after_retirement':True,
                    'all_finished_backbone_parameters_meta':True,'feature_shape':list(result.shape),
                    'dtype':str(result.dtype),'no_later_backbone_forward':True})
                del expected
                torch.cuda.empty_cache()
                print('phase: DINO retired; native NAF/projection '+stage,flush=True)
                return result
            extractor.extract_features=types.MethodType(features_then_retire,extractor)
            # Native pipeline calls cpu() only after the whole extractor's last
            # forward. It is discarded immediately below; avoid copying meta
            # DINO weights or making unused CPU copies of its other buffers.
            extractor.cpu=types.MethodType(lambda self:self,extractor)
        if stage!='ss':
            import types
            def load_local_naf(self):
                if self.naf_model is None:
                    self.naf_model=torch.hub.load(str(ROOT/'cache/torch/hub/valeoai_NAF_main'),
                        'naf',source='local',pretrained=True,device=pipe.device)
                    self.naf_model.eval();self.naf_model.requires_grad_(False)
            extractor._load_naf=types.MethodType(load_local_naf,extractor)
        camera={'camera_angle_x':views['camera_angle_x'],'distance':views['camera_distance'],
                'mesh_scale':views['mesh_scale']}
        if stage=='ss':
            pipe.image_cond_model_ss=extractor
            result=pipe.get_proj_cond_ss([views],**camera)
            pipe.image_cond_model_ss=None
        else:
            # Native get_proj_cond_shape projects every R^3 point, then keeps
            # only these sparse tokens. Projection is pointwise: select the
            # identical grid points first to avoid unused multi-GB dense maps.
            from bounded_pixal_projection import sparse_condition,audit_projection_selection
            save(out/(stage+'-sparse-projection-audit.json'),audit_projection_selection())
            result=sparse_condition(pipe,extractor,views,coords,camera)
        del extractor,views;gc.collect();torch.cuda.empty_cache()
        save(out/(stage+'-conditioning.json'),{'native_joint_view_count':3,'native_fusion':'average',
            'native_extractor_options':options,'geometry_only':True})
        return result

    with torch.inference_mode():
        if args.phase=='ss':
            cond=condition('ss');load('sparse_structure_flow_model');load('sparse_structure_decoder')
            # Native run() seeds after constructing all models; restore that
            # sampling boundary after this phase's construction/feature work.
            torch.manual_seed(42)
            coords=pipe.sample_sparse_structure(cond,32)
            torch.save(coords.cpu(),out/'sparse-coordinates.pt');rng_save('ss')
        elif args.phase=='lr':
            coords=torch.load(out/'sparse-coordinates.pt',weights_only=True).cuda()
            cond=condition('lr',coords);flow=load('shape_slat_flow_model_512')
            rng_restore('ss');latent=pipe.sample_shape_slat(cond,flow,coords)
            latent_save('lr-latent',latent);rng_save('lr')
        elif args.phase=='upsample':
            decoder=load('shape_slat_decoder');decoder.low_vram=True
            latent=latent_read('lr-latent')
            coords=decoder.upsample(latent,upsample_times=4)
            # Native 1024 low-VRAM branch. At1024 the token-budget loop stops
            # at its minimum supported HR resolution without dropping tokens.
            quant=torch.cat([coords[:,:1],((coords[:,1:]+.5)/512*(1024//16)).int()],dim=1)
            coords=quant.unique(dim=0)
            torch.save(coords.cpu(),out/'hr-coordinates.pt')
            save(out/'hr-grid.json',{'resolution':1024,'grid_resolution':64,'tokens':len(coords),
                                    'max_num_tokens':49152,'native_minimum_resolution_stop':True})
        elif args.phase=='hr':
            coords=torch.load(out/'hr-coordinates.pt',weights_only=True).cuda()
            cond=condition('hr',coords,64);flow=load('shape_slat_flow_model_1024')
            rng_restore('lr')
            noise=SparseTensor(feats=torch.randn(len(coords),flow.in_channels).cuda(),coords=coords)
            latent=pipe.shape_slat_sampler.sample(flow,noise,**cond,**pipe.shape_slat_sampler_params,
                         verbose=True,tqdm_desc='Sampling HR shape SLat (native MV,1024)').samples
            std=torch.tensor(pipe.shape_slat_normalization['std'])[None].to(latent.device)
            mean=torch.tensor(pipe.shape_slat_normalization['mean'])[None].to(latent.device)
            latent=latent*std+mean
            latent_save('structured-latent',latent);rng_save('hr')
        elif args.phase=='decode':
            import trimesh
            import types
            decoder=load('shape_slat_decoder')
            # Native decode_shape_slat.cpu() occurs after the decoder's last
            # forward; discard finished weights instead of allocating an unused
            # CPU copy. Returned Mesh/subdivision tensors retain their values.
            def retire_decoder(self):return self.to_empty(device='meta')
            decoder.cpu=types.MethodType(retire_decoder,decoder)
            latent=latent_read('structured-latent')
            # Geometry branch of native decode_latent; no material/UV/remeshing.
            meshes,subs=pipe.decode_shape_slat(latent,1024)
            assert len(meshes)==1
            mesh=meshes[0]
            print('phase: native mesh decoded; release finished decoder and unused subdivision caches',flush=True)
            pipe.models.clear();del meshes,subs,latent,decoder
            gc.collect();torch.cuda.empty_cache()
            torch.save({'vertices':mesh.vertices.cpu(),'faces':mesh.faces.cpu()},out/'raw-mesh.pt')
            print('phase: native small-hole fill on released geometry',flush=True)
            mesh.fill_holes()
            vertices=mesh.vertices.cpu().numpy();faces=mesh.faces.cpu().numpy()
            # Native exporter Rx(-90) followed by inference_mv's final matrix
            # is diag(-1,+1,-1). Preserve that rigid presentation transform.
            vertices=vertices*[-1,1,-1]
            trimesh.Trimesh(vertices=vertices,faces=faces,process=False).export(out/'mesh.glb')
            save(out/'worker.json',{'candidate':'pixal3d','state':'exported','complete_candidate':True,
                'seed':42,'input_views':json.loads((out/'input-binding.json').read_text()),
                'conditioning':'Native three-view calibrated-input API with explicitly estimated cameras; native learned MV checkpoints and average projected fusion',
                'pipeline_type':'1024_cascade (published low-VRAM default)','sparse_steps':12,'shape_steps':12,
                'precision':'Native BF16 flow blocks, FP32 outer parameters/DINOv3; FP16 geometry decoder',
                'feature_lifecycle':'Retire completed DINO backbone to meta; returned features unchanged; select sparse native grid points before pointwise projection with CUDA equality audit',
                'rng':'Seed42 at native sampling boundary; exact CPU/CUDA RNG state carried between phase processes',
                'geometry_only':True,'up_axis':'y','vertices':len(vertices),'faces':len(faces),
                'postprocessing':'Native small-hole fill and rigid native export transform; no learned texture, remeshing, simplification or anatomy editing',
                'camera_limit':'Drawing cameras are estimated, not measured; identical shared crop/padding retained across views'})
    save(out/('loading-'+args.phase+'.json'),loading)


def orchestrate(args):
    stages=[]
    for phase in (('decode',) if args.resume_latent else PHASES):
        row={'phase':phase,'state':'running'};stages.append(row);save(args.out/'stages.json',stages)
        start=time.perf_counter()
        result=subprocess.run([sys.executable,'-u','-B',str(Path(__file__).resolve()),'--phase',phase,'--out',str(args.out)])
        row.update(state='exited',exit_code=result.returncode,seconds=time.perf_counter()-start)
        save(args.out/'stages.json',stages)
        if result.returncode:raise SystemExit(result.returncode)


def launch(args):
    from resources import GpuCounters,supervise
    from trials import environment
    from pixal_views import prepare
    path=EVIDENCE/'manifest.json';manifest=json.loads(path.read_text())
    if any(a['state']=='RUNNING' for a in manifest['attempts'].values()):raise RuntimeError('Observe existing model first')
    key=f'{args.body}/pixal3d/{args.label}'
    if key in manifest['attempts']:raise RuntimeError('Preserve the existing attempt')
    # Check asset identity before creating a model attempt.
    assets=json.loads((EVIDENCE/'pixal3d-mv-assets.json').read_text());assert assets['state']=='verified'
    for item in assets['files']:assert sha(WEIGHTS/item['path'])==item['sha256'],'MV checkpoint changed'
    dino=json.loads((EVIDENCE/'dinov3-download-receipt.json').read_text())
    assert sha(ROOT/'weights/shared/dinov3/model.safetensors')==dino['sha256']
    dino_config=json.loads((EVIDENCE/'dinov3-config-receipt.json').read_text())
    assert sha(ROOT/'weights/shared/dinov3/config.json')==dino_config['sha256']
    folder=ROOT/'recovery-20261025'/args.body/'pixal3d'/args.label
    folder.mkdir(parents=True,exist_ok=False);out=folder/'artifact';out.mkdir();code=folder/'code';code.mkdir()
    for name in ('pixal_mv.py','pixal_views.py','bounded_weights.py','bounded_pixal_projection.py'):
        shutil.copyfile(Path(__file__).with_name(name),code/name)
    bindings=[{**manifest['inputs'][args.body][v],'view':v} for v in ('south','east','north')]
    save(out/'input-binding.json',bindings);prepare(bindings,out/'views')
    attempt={'state':'RUNNING','path':str(folder),'reason':args.reason,'complete_candidate':True,
             'started_utc':datetime.now(timezone.utc).isoformat(),'protocol':'native_posed_three_view_estimated_cameras',
             'input_views':bindings,'source_revision':subprocess.check_output(['git','rev-parse','HEAD'],cwd=SOURCE,text=True).strip(),
             'code':{p.name:sha(p) for p in code.iterdir()},'mv_weight_revision':assets['revision']}
    if args.resume_latent:
        source_latent=args.resume_latent.resolve(strict=True)
        matches=[(k,a) for k,a in manifest['attempts'].items()
                 if k.startswith(args.body+'/pixal3d/') and not a.get('invalid_configuration') and
                 (Path(a['path'])/'artifact/structured-latent.pt').resolve()==source_latent]
        if len(matches)!=1:raise ValueError('Resume must bind one recorded native Pixal3D latent')
        parent_key,parent=matches[0]
        assert parent['input_views']==bindings and parent['result']['all_descendants_exited']
        shutil.copyfile(source_latent,out/'structured-latent.pt')
        assert sha(source_latent)==sha(out/'structured-latent.pt')
        attempt['continuation']={'attempt':parent_key,'latent_sha256':sha(source_latent)}
    manifest['attempts'][key]=attempt;save(path,manifest)
    gpu=GpuCounters()
    argv=[str(ROOT/'envs/pixal3d/Scripts/python.exe'),'-u','-B',str(code/'pixal_mv.py'),
          '--phase','all','--out',str(out)]
    if args.resume_latent:argv+=['--resume-latent',str(source_latent)]
    try:result=supervise(argv,SOURCE,environment(SCRATCH),folder/'measurement',gpu=gpu)
    finally:gpu.close()
    attempt.update(state='EXPORTED' if result['exit_code']==0 else 'FAILED',result=result)
    save(path,manifest);print(json.dumps(attempt,indent=2));raise SystemExit(result['exit_code'])


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--phase',choices=(*PHASES,'all'))
    parser.add_argument('--out',type=Path);parser.add_argument('--body',choices=['human','sheeptaur','dromad'])
    parser.add_argument('--label');parser.add_argument('--reason')
    parser.add_argument('--resume-latent',type=Path);args=parser.parse_args()
    if args.phase:
        if args.out is None:parser.error('--out required')
        if args.phase=='all':orchestrate(args)
        else:worker(args)
    else:
        if not all((args.body,args.label,args.reason)):parser.error('--body/--label/--reason required')
        if not args.label.replace('-','').isalnum():raise ValueError('Simple label required')
        launch(args)


if __name__=='__main__':main()
