"""Pinned SPAR3D geometry path with joint, estimated-pose three-view input.

The public CLI treats a list as independent single-image samples. The model's
core accepts B,Nv image/camera tensors and concatenates their conditioning tokens.
Use that core explicitly, and retain the estimated-camera limitation in evidence.
"""
from pathlib import Path
import gc
import json
import math

ROOT=Path('D:/Tools/RimQud/3d-benchmark-v1')
COMPONENTS=('pdiff_image_tokenizer','pdiff_camera_embedder','pdiff_backbone',
            'image_tokenizer','point_embedder','tokenizer','camera_embedder',
            'backbone','post_processor','decoder')


def install_local_encoder_config():
    """All encoder weights come from SPAR's checkpoint, not a second download."""
    from spar3d.models.tokenizers.dinov2 import Dinov2Model,Dinov2Config
    config_path=ROOT/'weights/triposg/image_encoder_dinov2/config.json'
    config=Dinov2Config.from_json_file(str(config_path))
    assert (config.hidden_size,config.num_hidden_layers,config.patch_size)==(1024,24,14)
    def from_config(cls,identifier,*args,**kwargs):
        if identifier!='facebook/dinov2-large':raise ValueError('Unexpected SPAR encoder')
        return cls(config)
    Dinov2Model.from_pretrained=classmethod(from_config)


def make_model():
    import torch
    from accelerate import init_empty_weights
    from omegaconf import OmegaConf
    from spar3d.system import SPAR3D,SpacedDiffusion,space_timesteps,PointCloudSampler,find_class
    from bounded_weights import load_into_empty
    install_local_encoder_config()

    class StreamedSPAR3D(SPAR3D):
        def component(self,name):
            existing=getattr(self,name)
            if existing is not None:return
            print('phase: load SPAR component '+name,flush=True)
            with init_empty_weights():
                module=find_class(getattr(self.cfg,name+'_cls'))(getattr(self.cfg,name))
            evidence=load_into_empty(module,ROOT/'weights/spar3d/model.safetensors',
                                     self.device,prefix=name+'.')
            setattr(self,name,module)
            self.loading_evidence.append({'component':name,**evidence})

        def _load_pdiff_modules(self):
            if self.sampler is not None:return
            for name in COMPONENTS[:3]:self.component(name)
            self.diffusion_spaced=SpacedDiffusion(
                use_timesteps=space_timesteps(self.cfg.train_time_steps,
                    'ddim'+str(self.cfg.inference_time_steps)),**self.diffusion_kwargs)
            self.sampler=PointCloudSampler(model=self.pdiff_backbone,diffusion=self.diffusion_spaced,
                num_points=512,point_dim=6,guidance_scale=self.cfg.guidance_scale,
                clip_denoised=True,sigma_min=1e-3,sigma_max=self.cfg.sigma_max,s_churn=self.cfg.s_churn)

        def _load_main_modules(self):
            for name in COMPONENTS[3:]:self.component(name)

    cfg=OmegaConf.load(ROOT/'weights/spar3d/config.yaml')
    OmegaConf.resolve(cfg);cfg.low_vram_mode=True
    model=StreamedSPAR3D(cfg)
    model.loading_evidence=[]
    return model.to('cuda').eval()


def camera_transforms(distance):
    """Native front is +X, image up is +Z; east camera is on -Y."""
    import torch
    from spar3d.utils import default_cond_c2w
    front=default_cond_c2w(distance)
    matrices=[]
    # At -Y the native front (+X) projects to the right of the east drawing.
    for degrees in (0,-90,180):
        angle=math.radians(degrees);c=math.cos(angle);s=math.sin(angle)
        rotation=torch.tensor([[c,-s,0,0],[s,c,0,0],[0,0,1,0],[0,0,0,1]],dtype=torch.float32)
        matrices.append(rotation@front)
    return torch.stack(matrices)


def prepare_views(model,paths,out):
    import torch
    from PIL import Image
    from spar3d.utils import create_intrinsic_from_fov_rad
    from spar3d.utils import foreground_crop
    images=[Image.open(path).convert('RGBA') for path in paths]
    if len({im.size for im in images})!=1:raise ValueError('Shared-canvas views required')
    boxes=[im.getchannel('A').getbbox() for im in images]
    if any(box is None for box in boxes):raise ValueError('Empty source alpha')
    left=min(box[0] for box in boxes);top=min(box[1] for box in boxes)
    right=max(box[2] for box in boxes);bottom=max(box[3] for box in boxes)
    side=math.ceil(max(right-left,bottom-top)*1.3)
    x=math.floor((left+right-side)/2);y=math.floor((top+bottom-side)/2)
    crop=(x,y,x+side,y+side)
    nviews=len(images)
    if nviews not in (1,3):raise ValueError('One native baseline view or three experimental joint views required')
    names=('south','east','north')[:nviews]
    masks=[];rgbs=[]
    for name,image in zip(names,images):
        cropped=foreground_crop(image,crop_ratio=1.3) if nviews==1 else image.crop(crop)
        cropped.save(out/('input-'+name+'.png'))
        mask,rgb=model.prepare_image(cropped)
        masks.append(mask);rgbs.append(rgb)
    intrinsic,normed=create_intrinsic_from_fov_rad(model.cfg.default_fovy_rad,
        model.cfg.cond_image_size,model.cfg.cond_image_size)
    batch={'rgb_cond':torch.stack(rgbs)[None], 'mask_cond':torch.stack(masks)[None],
           'c2w_cond':camera_transforms(model.cfg.default_distance)[:nviews][None].to(model.device),
           'intrinsic_cond':intrinsic[None,None].repeat(1,nviews,1,1).to(model.device),
           'intrinsic_normed_cond':normed[None,None].repeat(1,nviews,1,1).to(model.device)}
    # Already resized by native prepare_image. Do not pass 5-D tensors through
    # ImageProcessor, whose convert_and_resize flattens away the view dimension.
    evidence={'protocol':'experimental_native_core_posed_multi_image' if nviews==3 else 'single_image_baseline',
              'input_views':list(map(str,paths)),'view_order':list(names),
              'shared_crop_xyxy':crop if nviews==3 else None,
              'preprocessing':'shared-canvas union crop' if nviews==3 else 'native foreground_crop(image,crop_ratio=1.3)',
              'crop_ratio':1.3,'conditioning_resolution':model.cfg.cond_image_size,
              'camera_c2w':batch['c2w_cond'].cpu().tolist(),
              'intrinsic':intrinsic.tolist(),
              'pose_estimation':'0,-90,180 degrees about native +Z; default distance/FOV; drawings are not calibrated photographs' if nviews==3 else 'native default_cond_c2w and default intrinsic',
              'joint_conditioning':f'B=1,Nv={nviews}; native image/camera tokens for both point diffusion and scene reconstruction'}
    (out/'conditioning.json').write_text(json.dumps(evidence,indent=2))
    return batch,evidence


def run(image,additional_views,out):
    import numpy as np
    import torch
    import trimesh
    from spar3d.utils import normalize_pc_bbox
    if len(additional_views) not in (0,2):raise ValueError('SPAR requires one or three views')
    model=make_model()
    batch,conditioning=prepare_views(model,[image,*additional_views],out)
    with torch.inference_mode(),torch.autocast('cuda',dtype=torch.bfloat16):
        print('phase: SPAR point diffusion with '+str(len(additional_views)+1)+' view(s)',flush=True)
        cond_tokens=model.forward_pdiff_cond(batch)
        steps=0
        for sample in model.sampler.sample_batch_progressive(1,cond_tokens,device=model.device):
            samples=sample['xstart'];steps+=1
        batch['pc_cond']=normalize_pc_bbox(samples.permute(0,2,1).float())
        torch.save(batch['pc_cond'].cpu(),out/'point-cloud.pt')
        del cond_tokens,samples,sample
        print('phase: SPAR scene reconstruction',flush=True)
        scene_codes,raw_codes=model.get_scene_codes(batch)
        torch.save(scene_codes.cpu(),out/'scene-codes.pt')
        del raw_codes
        model._unload_pdiff_modules();model._unload_main_modules()
        gc.collect();torch.cuda.empty_cache()
        # Keep the native FP32 isosurface path and full resolution160.
        print('phase: SPAR full-resolution isosurface',flush=True)
        with torch.autocast('cuda',enabled=False):mesh=model.triplane_to_meshes(scene_codes)[0]
    result=trimesh.Trimesh(vertices=mesh.v_pos.float().cpu().numpy(),
                           faces=mesh.t_pos_idx.cpu().numpy(),process=False)
    rotation=trimesh.transformations.rotation_matrix(np.radians(-90),[1,0,0])
    rotation2=trimesh.transformations.rotation_matrix(np.radians(90),[0,1,0])
    result.apply_transform(rotation2@rotation)
    result.invert() # Match native generate_mesh output orientation/winding.
    result.export(out/'mesh.glb')
    (out/'loading.json').write_text(json.dumps(model.loading_evidence,indent=2))
    return {'input_views':list(map(str,[image,*additional_views])), 'conditioning':conditioning,
            'seed':42,'point_diffusion_steps':steps,'guidance':model.cfg.guidance_scale,
            'isosurface_resolution':model.cfg.isosurface_resolution,'up_axis':'y',
            'geometry_only':True,'omitted_outputs':'material/illumination estimators, UV baking and texture maps; no geometry stage omitted',
            'loading':'native low-VRAM phase order; exact checkpoint component streaming; FP32 weights with native BF16 autocast',
            'vertices':len(result.vertices),'faces':len(result.faces)}
