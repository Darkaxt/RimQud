"""Headless, local-weight adapters. Entire process runs inside resources.supervise."""
from pathlib import Path
import argparse
import json
import sys
import time
import traceback
import faulthandler
import gc
import os
import subprocess

ROOT = Path('D:/Tools/RimQud/3d-benchmark-v1')


def triposr(source, image, out):
    import numpy as np
    import torch
    from PIL import Image
    from tsr.system import TSR
    from tsr.utils import resize_foreground
    # DINO architecture config is staged at its pinned official revision. Model
    # parameters are already in the TripoSR checkpoint; no second encoder loads.
    import tsr.models.tokenizers.image as tokenizer
    original_download = tokenizer.hf_hub_download
    def local_config(repo_id, filename, **kwargs):
        if repo_id == 'facebook/dino-vitb16' and filename == 'config.json':
            return str(ROOT/'weights/shared/dino-vitb16/config.json')
        return original_download(repo_id=repo_id, filename=filename, **kwargs)
    tokenizer.hf_hub_download = local_config
    print('phase: loading TripoSR',flush=True)
    model = TSR.from_pretrained(str(ROOT/'weights/triposr'), 'config.yaml', 'model.ckpt')
    model.renderer.set_chunk_size(8192)
    model.to('cuda').eval()
    rgba = resize_foreground(Image.open(image).convert('RGBA'), .85)
    array = np.asarray(rgba).astype(np.float32)/255
    rgb = array[:, :, :3]*array[:, :, 3:4] + .5*(1-array[:, :, 3:4])
    prepared = Image.fromarray((rgb*255).astype(np.uint8))
    prepared.save(out/'preprocessed.png')
    with torch.no_grad():
        print('phase: generating TripoSR',flush=True)
        codes = model([prepared], device='cuda')
        torch.save(codes.detach().cpu(),out/'scene-codes.pt')
        print('phase: extracting TripoSR mesh',flush=True)
        # Same density threshold and256 grid. Change only the surface extractor
        # that previously allocated worst-case multi-GB buffers on CUDA.
        from bounded_extraction import triposr_mc
        model.set_marching_cubes_resolution(256)
        model.isosurface_helper.mc_func=triposr_mc
        mesh = model.extract_mesh(codes, True, resolution=256)[0]
    mesh.export(out/'mesh.glb')
    return {'chunk_size':8192,'marching_cubes_resolution':256,'extractor':'CPU Lewiner marching cubes; same density25',
            'preprocessing':'upstream resize_foreground 0.85, existing alpha, neutral 0.5 RGB',
            'vertices':len(mesh.vertices),'faces':len(mesh.faces), 'up_axis':'z'}


def load_triposg_scheduler(weights):
    # The type hint in the pipeline names a generic Euler scheduler, but the
    # published model_index declares this custom class, with the opposite flow
    # update sign. Follow checkpoint metadata and the native from_pretrained path.
    from triposg.schedulers.scheduling_rectified_flow import RectifiedFlowScheduler
    declared=json.loads((weights/'model_index.json').read_text())['scheduler']
    if declared!=['triposg.schedulers.scheduling_rectified_flow','RectifiedFlowScheduler']:
        raise ValueError('Unexpected TripoSG scheduler binding')
    return RectifiedFlowScheduler.from_pretrained(str(weights/'scheduler'),local_files_only=True)


def triposg(source, image, out):
    import numpy as np
    import torch
    import trimesh
    sys.path.insert(0, str(source/'scripts'))
    from image_process import prepare_image
    from triposg.pipelines.pipeline_triposg import TripoSGPipeline
    from triposg.models.autoencoders import TripoSGVAEModel
    from triposg.models.transformers import TripoSGDiTModel
    from transformers import Dinov2Config,Dinov2Model,BitImageProcessor
    from accelerate import init_empty_weights
    from bounded_weights import load_into_empty
    # Every selected source has valid alpha. No unused background model loads.
    prepared = prepare_image(str(image), bg_color=np.ones(3), rmbg_net=None)
    prepared.save(out/'preprocessed.png')
    print('phase: loading TripoSG',flush=True)
    weights=ROOT/'weights/triposg'
    components={}; loading=[]
    for name,cls in [('vae',TripoSGVAEModel),('transformer',TripoSGDiTModel)]:
        config=cls.load_config(str(weights/name))
        with init_empty_weights():component=cls.from_config(config)
        loading.append(load_into_empty(component,weights/name/'diffusion_pytorch_model.safetensors','cuda',torch.float16))
        components[name]=component
    with init_empty_weights():
        encoder=Dinov2Model(Dinov2Config.from_pretrained(str(weights/'image_encoder_dinov2'),local_files_only=True))
    loading.append(load_into_empty(encoder,weights/'image_encoder_dinov2/model.safetensors','cuda',torch.float16))
    pipe=TripoSGPipeline(**components,image_encoder_dinov2=encoder,
        scheduler=load_triposg_scheduler(weights),
        feature_extractor_dinov2=BitImageProcessor.from_pretrained(str(weights/'feature_extractor_dinov2'),local_files_only=True))
    original_decode=pipe.vae.decode
    retired=[]
    def decode(z,sampled_points,*args,**kwargs):
        # Upstream flash extraction constructs later grids in FP32 even when
        # the published inference recipe makes the VAE FP16. Cast only at the
        # learned decoder boundary, preserving FP32 grid coordinates/extraction.
        if not (out/'latent.pt').exists():
            torch.save(z.detach().cpu(),out/'latent.pt')
            # Sampling has finished. Release the two completed inference
            # modules without copying their weights into the RAM budget.
            for name in ['transformer','image_encoder_dinov2']:
                getattr(pipe,name).to('meta');retired.append(name)
            gc.collect();torch.cuda.empty_cache()
        return original_decode(z.to(pipe.vae.dtype),sampled_points.to(pipe.vae.dtype),*args,**kwargs)
    pipe.vae.decode=decode
    (out/'loading.json').write_text(json.dumps(loading,indent=2))
    with torch.inference_mode():
        print('phase: generating TripoSG',flush=True)
        samples = pipe(image=prepared, generator=torch.Generator(device='cuda').manual_seed(42),
                       num_inference_steps=50, guidance_scale=7.0).samples[0]
    mesh = trimesh.Trimesh(samples[0].astype(np.float32), np.ascontiguousarray(samples[1]))
    mesh.export(out/'mesh.glb')
    return {'steps':50,'guidance':7.0,'dtype':'float16','loading':'empty modules; checkpoint tensors streamed directly to CUDA in float16',
            'scheduler':type(pipe.scheduler).__module__+'.'+type(pipe.scheduler).__name__,
            'scheduler_timesteps':pipe.scheduler.timesteps.cpu().tolist(),
            'completed_modules_retired_before_decode':retired,
            'preprocessing':'upstream prepare_image, existing alpha, white background',
            'vertices':len(mesh.vertices),'faces':len(mesh.faces), 'up_axis':'y'}


def hi3d_normals(source, image, out, additional_views=()):
    import importlib.util
    import torch
    from PIL import Image
    from hi3dgen.pipelines import Hi3DGenPipeline
    import hi3dgen.pipelines.hi3dgen as pipeline_module
    # Bind cached official local DINOv2 source. Upstream omitted os import.
    pipeline_module.os = os
    views=[image,*additional_views]
    prepared=[Hi3DGenPipeline().preprocess_image(Image.open(path),resolution=1024) for path in views]
    for i,item in enumerate(prepared):item.save(out/f'preprocessed-{i}.png')
    sys.path.insert(0,str(source/'NiRNE'))
    spec = importlib.util.spec_from_file_location('benchmark_nirne',source/'NiRNE/hubconf.py')
    hub = importlib.util.module_from_spec(spec); spec.loader.exec_module(hub)
    print('phase: loading NiRNE normal predictor',flush=True)
    # The pinned published checkpoint contains .bin weights and a custom
    # ControlNet class, while hubconf requests a nonexistent fp16 variant.
    # Bind the actual published class/files without substituting a checkpoint.
    sys.path.insert(0,str(ROOT/'weights/shared/nirne/controlnet'))
    # The checkpoint class targets the pre-reorganization Diffusers module.
    # This is the same official ControlNetOutput class at its current location.
    import diffusers.models.controlnets.controlnet as current_controlnet
    sys.modules['diffusers.models.controlnet'] = current_controlnet
    from controlnetvae import ControlNetVAEModel
    from diffusers import UNet2DConditionModel,AutoencoderKL
    base = ROOT/'weights/shared/nirne'
    kwargs={'torch_dtype':torch.float16,'local_files_only':True,'use_safetensors':False}
    controlnet=ControlNetVAEModel.from_pretrained(str(base/'controlnet'),**kwargs)
    unet=UNet2DConditionModel.from_pretrained(str(base/'unet'),**kwargs)
    vae=AutoencoderKL.from_pretrained(str(base/'vae'),**kwargs)
    normal_pipe=hub.YOSONormalsPipeline(vae=vae,unet=unet,controlnet=controlnet,t_start=0).to('cuda')
    predictor=hub.Predictor(normal_pipe)
    normals=[]
    for i,item in enumerate(prepared):
        print(f'phase: predict normal view{i}',flush=True)
        normal=predictor(item,resolution=768,match_input_resolution=True,data_type='object')
        normal.save(out/f'normal-{i}.png'); normals.append(normal)
    del predictor,normal_pipe,controlnet,unet,vae; gc.collect(); torch.cuda.empty_cache()
    return {'normal_maps':len(normals),'input_views':list(map(str,views)),'state':'normals_exported'}


def triposg_decode(latent_path,out):
    import torch
    import numpy as np
    import trimesh
    from accelerate import init_empty_weights
    from triposg.models.autoencoders import TripoSGVAEModel
    from triposg.inference_utils import flash_extract_geometry
    from bounded_weights import load_into_empty
    weights=ROOT/'weights/triposg/vae'
    with init_empty_weights():vae=TripoSGVAEModel.from_config(TripoSGVAEModel.load_config(str(weights)))
    loading=load_into_empty(vae,weights/'diffusion_pytorch_model.safetensors','cuda',torch.float16)
    (out/'loading.json').write_text(json.dumps([loading],indent=2))
    saved=torch.load(latent_path,map_location='cpu',weights_only=True)
    # Flash extraction repeats one sample across spatial query batches. The
    # saved first call contains these identical copies; recover the one sample.
    assert torch.equal(saved,saved[:1].expand_as(saved)),'Saved spatial batches differ'
    latent=saved[:1].cuda().to(torch.float16)
    del saved
    vae.set_flash_decoder()
    print('phase: decode saved TripoSG latent at upstream octree depth9',flush=True)
    with torch.inference_mode():
        samples=flash_extract_geometry(latent,vae,bounds=(-1.005,-1.005,-1.005,1.005,1.005,1.005),octree_depth=9)[0]
    if samples[0] is None:raise RuntimeError('Upstream surface extraction returned no mesh')
    mesh=trimesh.Trimesh(samples[0].astype(np.float32),np.ascontiguousarray(samples[1]))
    mesh.export(out/'mesh.glb')
    return {'continuation_from':str(latent_path),'input_generation':'unchanged saved single-image sample',
            'loading':'fresh VAE-only process; exact FP16 weights and nonpersistent float buffers',
            'octree_depth':9,'vertices':len(mesh.vertices),'faces':len(mesh.faces),'up_axis':'y'}


def hi3dgen(source, image, out, additional_views=(), normals_dir=None, defer_decode=False):
    import torch
    from PIL import Image
    from torchvision import transforms
    from hi3dgen.pipelines import Hi3DGenPipeline
    views=[image,*additional_views]
    normals_dir=normals_dir or out/'normal-stage'
    normals=[Image.open(normals_dir/f'normal-{i}.png') for i in range(len(views))]
    print('phase: loading Hi3DGen geometry',flush=True)
    import hi3dgen.models as model_factory
    from accelerate import init_empty_weights
    from bounded_weights import load_into_empty
    loading=[]
    def empty_load(path,**kwargs):
        config=json.loads(Path(path+'.json').read_text())
        with init_empty_weights():model=getattr(model_factory,config['name'])(**config['args'],**kwargs)
        if hasattr(model,'mesh_extractor') and hasattr(model.mesh_extractor,'reg_c'):
            del model.mesh_extractor.reg_c
            torch.cuda.empty_cache()
        loading.append(load_into_empty(model,path+'.safetensors','cpu'))
        return model
    model_factory.from_pretrained=empty_load
    def empty_dino(self,name):
        with init_empty_weights():
            encoder=torch.hub.load(str(ROOT/'cache/torch/hub/facebookresearch_dinov2_main'),
                                   name,source='local',pretrained=False)
        checkpoint=ROOT/'cache/torch/hub/checkpoints/dinov2_vitl14_reg4_pretrain.pth'
        state=torch.load(checkpoint,map_location='cpu',weights_only=True,mmap=True)
        encoder.load_state_dict(state,strict=True,assign=True)
        del state
        self.models['image_cond_model']=encoder.eval()
        self.image_cond_model_transform=transforms.Compose([
            transforms.Normalize(mean=[.485,.456,.406],std=[.229,.224,.225])])
        loading.append({'checkpoint':str(checkpoint),'loading':'meta initialization then mmap assignment; original FP32 preserved'})
    Hi3DGenPipeline._init_image_cond_model=empty_dino
    pipe = Hi3DGenPipeline.from_pretrained(str(ROOT/'weights/hi3dgen'))
    (out/'loading.json').write_text(json.dumps(loading,indent=2))
    # Pipeline.device otherwise follows whichever model is first in its dict.
    # Keep explicit logical CUDA device while moving only active phase modules.
    class PhasePipeline(Hi3DGenPipeline):
        @property
        def device(self):return torch.device('cuda')
    pipe.__class__=PhasePipeline
    def on(names):
        for name,model in pipe.models.items():
            if name not in names:model.cpu()
        gc.collect(); torch.cuda.empty_cache()
        for name in names:pipe.models[name].cuda()
    original_cond=pipe.get_cond
    original_sparse=pipe.sample_sparse_structure
    original_slat=pipe.sample_slat
    original_decode=pipe.decode_slat
    def retire(names):
        for name in names:del pipe.models[name]
        gc.collect();torch.cuda.empty_cache()
    def cond_phase(*args,**kwargs):
        on({'image_cond_model'})
        result=original_cond(*args,**kwargs)
        retire({'image_cond_model'})
        torch.save({k:v.cpu() for k,v in result.items()},out/'conditioning.pt')
        return result
    def sparse_phase(*args,**kwargs):
        on({'sparse_structure_flow_model','sparse_structure_decoder'})
        result=original_sparse(*args,**kwargs)
        retire({'sparse_structure_flow_model','sparse_structure_decoder'})
        torch.save(result.cpu(),out/'sparse-coordinates.pt')
        return result
    def slat_phase(*args,**kwargs):
        on({'slat_flow_model'})
        result=original_slat(*args,**kwargs)
        retire({'slat_flow_model'})
        torch.save({'feats':result.feats.cpu(),'coords':result.coords.cpu()},out/'structured-latent.pt')
        return result
    def decode_phase(*args,**kwargs):
        if defer_decode:return {'latent_saved':True}
        on({'slat_decoder_mesh'});return original_decode(*args,**kwargs)
    pipe.get_cond=cond_phase;pipe.sample_sparse_structure=sparse_phase
    pipe.sample_slat=slat_phase;pipe.decode_slat=decode_phase
    print('phase: generating Hi3DGen geometry',flush=True)
    outputs = pipe.run_multi_image(normals,seed=42,formats=['mesh'],preprocess_image=False,mode='multidiffusion',
                       sparse_structure_sampler_params={'steps':50,'cfg_strength':3},
                       slat_sampler_params={'steps':6,'cfg_strength':3})
    if defer_decode:
        return {'state':'latent_exported','sparse_steps':50,'slat_steps':6,'guidance':3,
                'input_views':list(map(str,views)),'normal_resolution':768,
                'conditioning':'native run_multi_image multidiffusion; three normal maps; no calibrated cameras'}
    mesh = outputs['mesh'][0].to_trimesh(transform_pose=True)
    mesh.export(out/'mesh.glb')
    return {'sparse_steps':50,'slat_steps':6,'guidance':3,'normal_resolution':768,'input_views':list(map(str,views)),
            'conditioning':'native run_multi_image multidiffusion; three normal maps; no calibrated cameras',
            'loading':'empty modules, tensor-streamed checkpoints, active-phase CUDA residency',
            'preprocessing':'upstream alpha crop1024; NiRNE768 per view; predictor released before geometry load',
            'vertices':len(mesh.vertices),'faces':len(mesh.faces),'up_axis':'y'}


def hi3d_decode(latent_path,out):
    """Continue the exact saved sample with only the mesh decoder resident."""
    os.environ['SPCONV_ALGO']='native'
    import torch
    import hi3dgen.models as model_factory
    from hi3dgen.modules.sparse import SparseTensor
    from accelerate import init_empty_weights
    from bounded_weights import load_into_empty
    from bounded_norm import sparse_forward
    from hi3dgen.modules.sparse.norm import SparseGroupNorm32
    SparseGroupNorm32.forward=sparse_forward
    path=ROOT/'weights/hi3dgen/ckpts/slat_dec_mesh_swin8_B_64l8m256c_fp16'
    config=json.loads(Path(str(path)+'.json').read_text())
    with init_empty_weights():decoder=getattr(model_factory,config['name'])(**config['args'])
    # Source search confirms reg_c is assigned once and never read: its current
    # marching-cubes extractor uses only reg_v. Release this unused 256^3 x8
    # int64 cube table, rather than reducing the actual decoder resolution.
    unused_bytes=decoder.mesh_extractor.reg_c.numel()*decoder.mesh_extractor.reg_c.element_size()
    del decoder.mesh_extractor.reg_c
    torch.cuda.empty_cache()
    print(f'phase: released unused cube table {unused_bytes} bytes',flush=True)
    loading=load_into_empty(decoder,str(path)+'.safetensors','cuda')
    (out/'loading.json').write_text(json.dumps([loading],indent=2))
    saved=torch.load(latent_path,map_location='cpu',weights_only=True)
    latent=SparseTensor(feats=saved['feats'].cuda(),coords=saved['coords'].cuda())
    del saved
    print('phase: decode saved Hi3DGen three-view latent',flush=True)
    with torch.inference_mode():result=decoder(latent)[0]
    mesh=result.to_trimesh(transform_pose=True)
    mesh.export(out/'mesh.glb')
    return {'continuation_from':str(latent_path),'input_generation':'unchanged saved native three-view latent',
            'loading':'fresh decoder-only process; same checkpoint, precision and resolution; complete-group FP32 normalization; unused cube table released',
            'unused_cube_table_bytes_released':unused_bytes,
            'vertices':len(mesh.vertices),'faces':len(mesh.faces),'up_axis':'y'}


def hi3d_stages(args):
    """One supervised job; each native phase exits before the next one starts."""
    common=[sys.executable,'-u','-B',__file__,'--candidate','hi3dgen','--input',str(args.input)]
    if args.additional_views:common+=['--additional-views',*map(str,args.additional_views)]
    normal=args.out/'normal-stage'; geometry=args.out/'geometry-stage'
    stages=[('normals',common+['--out',str(normal),'--normal-only']),
            ('geometry',common+['--out',str(geometry),'--geometry-only','--normals-dir',str(normal)]),
            ('decode',common+['--out',str(args.out),'--resume-latent',str(geometry/'structured-latent.pt')])]
    state={'recipe':'sequential normal, native three-view sampling, fresh decoder processes',
           'input_views':list(map(str,[args.input,*(args.additional_views or [])])),'stages':[]}
    start=time.perf_counter()
    for name,command in stages:
        phase={'name':name,'state':'running','argv':command}
        state['stages'].append(phase)
        (args.out/'stages.json').write_text(json.dumps(state,indent=2))
        phase_start=time.perf_counter()
        completed=subprocess.run(command,check=False)
        phase.update(state='exited',exit_code=completed.returncode,duration_seconds=time.perf_counter()-phase_start)
        state['duration_seconds']=time.perf_counter()-start
        (args.out/'stages.json').write_text(json.dumps(state,indent=2))
        if completed.returncode:raise SystemExit(completed.returncode)
    result=json.loads((args.out/'worker.json').read_text())
    geometry_record=json.loads((geometry/'worker.json').read_text())
    for key in ['sparse_steps','slat_steps','guidance','input_views','normal_resolution','conditioning']:
        result[key]=geometry_record[key]
    result['worker_duration_seconds']=time.perf_counter()-start
    result['loading']=state['recipe']
    (args.out/'worker.json').write_text(json.dumps(result,indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--candidate', required=True, choices=['triposr','triposg','hi3dgen','spar3d'])
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--additional-views',nargs=2,type=Path)
    parser.add_argument('--normal-only',action='store_true')
    parser.add_argument('--resume-latent',type=Path)
    parser.add_argument('--geometry-only',action='store_true')
    parser.add_argument('--normals-dir',type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    source = ROOT/'sources'/args.candidate
    sys.path.insert(0, str(source))
    if args.candidate=='hi3dgen' and not (args.normal_only or args.resume_latent or args.geometry_only):
        hi3d_stages(args)
        return
    started = time.perf_counter()
    record = {'candidate':args.candidate, 'seed':42, 'state':'initializing',
              'input':str(args.input)}
    torch = None
    faulthandler.enable()
    # Fatal stacks remain enabled. The v5 native Python crash interrupted the
    # timed traceback writer itself; use phase/progress logs for live diagnostics
    # rather than asynchronously walking Python frames during native inference.
    try:
        print('phase: importing torch',flush=True)
        import torch
        print('phase: initializing CUDA accounting',flush=True)
        torch.manual_seed(42)
        torch.cuda.set_per_process_memory_fraction(9_500_000_000/torch.cuda.get_device_properties(0).total_memory)
        torch.cuda.reset_peak_memory_stats()
        if args.resume_latent:
            if args.candidate=='hi3dgen':result=hi3d_decode(args.resume_latent,args.out)
            elif args.candidate=='triposg':result=triposg_decode(args.resume_latent,args.out)
            else:raise ValueError('This candidate has no resumable latent adapter')
        elif args.candidate=='spar3d':
            from spar3d_adapter import run
            result=run(args.input,args.additional_views or [],args.out)
        elif args.candidate=='hi3dgen':
            if args.normal_only:result=hi3d_normals(source,args.input,args.out,args.additional_views or [])
            else:result=hi3dgen(source,args.input,args.out,args.additional_views or [],
                              normals_dir=args.normals_dir,defer_decode=args.geometry_only)
        else:result=globals()[args.candidate](source,args.input,args.out)
        record.update(result,state=result.get('state','exported'))
    except BaseException as error:
        record.update(state='failed',error=repr(error))
        traceback.print_exc()
        raise
    finally:
        record['worker_duration_seconds'] = time.perf_counter()-started
        if torch is not None and torch.cuda.is_initialized():
            record['torch_peak_allocated_bytes'] = torch.cuda.max_memory_allocated()
            record['torch_peak_reserved_bytes'] = torch.cuda.max_memory_reserved()
        (args.out/'worker.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
        print(json.dumps(record),flush=True)


if __name__ == '__main__':
    main()
