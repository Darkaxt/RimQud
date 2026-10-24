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
        print('phase: extracting TripoSR mesh',flush=True)
        mesh = model.extract_mesh(codes, True, resolution=256)[0]
    mesh.export(out/'mesh.glb')
    return {'chunk_size':8192,'marching_cubes_resolution':256,
            'preprocessing':'upstream resize_foreground 0.85, existing alpha, neutral 0.5 RGB',
            'vertices':len(mesh.vertices),'faces':len(mesh.faces), 'up_axis':'z'}


def triposg(source, image, out):
    import numpy as np
    import torch
    import trimesh
    sys.path.insert(0, str(source/'scripts'))
    from image_process import prepare_image
    from triposg.pipelines.pipeline_triposg import TripoSGPipeline
    # Every selected source has valid alpha. No unused background model loads.
    prepared = prepare_image(str(image), bg_color=np.ones(3), rmbg_net=None)
    prepared.save(out/'preprocessed.png')
    print('phase: loading TripoSG',flush=True)
    pipe = TripoSGPipeline.from_pretrained(str(ROOT/'weights/triposg'),
                                         torch_dtype=torch.float16, local_files_only=True)
    pipe.to('cuda', torch.float16)
    with torch.inference_mode():
        print('phase: generating TripoSG',flush=True)
        samples = pipe(image=prepared, generator=torch.Generator(device='cuda').manual_seed(42),
                       num_inference_steps=50, guidance_scale=7.0).samples[0]
    mesh = trimesh.Trimesh(samples[0].astype(np.float32), np.ascontiguousarray(samples[1]))
    mesh.export(out/'mesh.glb')
    return {'steps':50,'guidance':7.0,'dtype':'float16',
            'preprocessing':'upstream prepare_image, existing alpha, white background',
            'vertices':len(mesh.vertices),'faces':len(mesh.faces), 'up_axis':'y'}


def hi3dgen(source, image, out):
    import importlib.util
    import torch
    from PIL import Image
    from hi3dgen.pipelines import Hi3DGenPipeline
    import hi3dgen.pipelines.hi3dgen as pipeline_module
    # Bind cached official local DINOv2 source. Upstream omitted os import.
    pipeline_module.os = os
    prepared = Hi3DGenPipeline().preprocess_image(Image.open(image),resolution=1024)
    prepared.save(out/'preprocessed.png')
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
    normal = predictor(prepared,resolution=768,match_input_resolution=True,data_type='object')
    normal.save(out/'normal.png')
    del predictor,normal_pipe,controlnet,unet,vae; gc.collect(); torch.cuda.empty_cache()
    print('phase: loading Hi3DGen geometry',flush=True)
    pipe = Hi3DGenPipeline.from_pretrained(str(ROOT/'weights/hi3dgen'))
    pipe.cuda()
    print('phase: generating Hi3DGen geometry',flush=True)
    outputs = pipe.run(normal,seed=42,formats=['mesh'],preprocess_image=False,
                       sparse_structure_sampler_params={'steps':50,'cfg_strength':3},
                       slat_sampler_params={'steps':6,'cfg_strength':3})
    mesh = outputs['mesh'][0].to_trimesh(transform_pose=True)
    mesh.export(out/'mesh.glb')
    return {'sparse_steps':50,'slat_steps':6,'guidance':3,'normal_resolution':768,
            'preprocessing':'upstream alpha crop1024; NiRNE768; predictor released before geometry load',
            'vertices':len(mesh.vertices),'faces':len(mesh.faces),'up_axis':'y'}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--candidate', required=True, choices=['triposr','triposg','hi3dgen'])
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    source = ROOT/'sources'/args.candidate
    sys.path.insert(0, str(source))
    started = time.perf_counter()
    record = {'candidate':args.candidate, 'seed':42, 'state':'initializing',
              'input':str(args.input)}
    torch = None
    faulthandler.enable()
    # Diagnostic stacks only: never cancels, retries or declares completion.
    faulthandler.dump_traceback_later(60,repeat=True)
    try:
        print('phase: importing torch',flush=True)
        import torch
        print('phase: initializing CUDA accounting',flush=True)
        torch.manual_seed(42)
        torch.cuda.set_per_process_memory_fraction(9_500_000_000/torch.cuda.get_device_properties(0).total_memory)
        torch.cuda.reset_peak_memory_stats()
        record.update(globals()[args.candidate](source,args.input,args.out),state='exported')
    except BaseException as error:
        record.update(state='failed',error=repr(error))
        traceback.print_exc()
        raise
    finally:
        faulthandler.cancel_dump_traceback_later()
        record['worker_duration_seconds'] = time.perf_counter()-started
        if torch is not None and torch.cuda.is_initialized():
            record['torch_peak_allocated_bytes'] = torch.cuda.max_memory_allocated()
            record['torch_peak_reserved_bytes'] = torch.cuda.max_memory_reserved()
        (args.out/'worker.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
        print(json.dumps(record),flush=True)


if __name__ == '__main__':
    main()
