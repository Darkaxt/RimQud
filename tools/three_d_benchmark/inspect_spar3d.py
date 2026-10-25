"""CPU/meta architecture and actual three-view conditioning checks before inference."""
import argparse
import gc
import json
from pathlib import Path
import sys
from resources import GpuCounters,supervise
from trials import ROOT,REPO,environment

SCRATCH=Path('D:/Temp/rimqud-3d-recovery-20261025')
EVIDENCE=REPO/'evidence/limbless-pilot-v1/3d-benchmark-recovery-v1'


def worker():
    import torch
    from accelerate import init_empty_weights
    from accelerate.utils import find_tied_parameters
    from omegaconf import OmegaConf
    from types import SimpleNamespace
    sys.path.insert(0,str(ROOT/'sources/spar3d'))
    from spar3d.system import SPAR3D
    from spar3d.models.utils import find_class
    from spar3d_adapter import install_local_encoder_config,COMPONENTS,camera_transforms,prepare_views
    from bounded_weights import checkpoint_header
    install_local_encoder_config()
    cfg=OmegaConf.load(ROOT/'weights/spar3d/config.yaml')
    checkpoint=ROOT/'weights/spar3d/model.safetensors'
    if not checkpoint.exists():checkpoint=checkpoint.with_suffix('.safetensors.partial')
    header,_=checkpoint_header(checkpoint)
    components=[]
    for name in COMPONENTS:
        print('inspect: '+name,flush=True)
        with init_empty_weights():module=find_class(cfg[name+'_cls'])(cfg[name])
        expected=module.state_dict()
        entries={k[len(name)+1:]:v for k,v in header.items() if k.startswith(name+'.')}
        tied=find_tied_parameters(module)
        aliases={k for group in tied if set(group)&set(entries) for k in group}
        missing=set(expected)-set(entries)-aliases;extra=set(entries)-set(expected)
        assert not missing and not extra,(name,missing,extra)
        for key,value in entries.items():assert list(expected[key].shape)==value['shape'],(name,key)
        assert all(value.is_meta for value in module.parameters()),'No real weight allocation intended'
        components.append({'name':name,'checkpoint_tensors':len(entries),'tied_groups':len(tied),'exact_shapes':True})
        del module,expected;gc.collect()
    cameras=camera_transforms(2.2)
    assert torch.allclose(cameras[:,2,1],torch.ones(3)),'Image up must remain +Z'
    assert torch.allclose(torch.linalg.det(cameras[:,:3,:3]),torch.ones(3))
    assert torch.allclose(cameras[1,:3,0],torch.tensor([1.,0.,0.]),atol=1e-6),'East front must project right'
    assert torch.allclose(cameras[:, :3,3],torch.tensor([[2.2,0,0],[0,-2.2,0],[-2.2,0,0]]),atol=1e-6)
    fake=SimpleNamespace(cfg=SimpleNamespace(cond_image_size=512,background_color=[.5,.5,.5],
                                            default_distance=2.2,default_fovy_rad=.591627),device='cpu')
    fake.prepare_image=SPAR3D.prepare_image.__get__(fake)
    folder=SCRATCH/'spar-conditioning-check';folder.mkdir(exist_ok=True)
    paths=[ROOT/'trials-20261025/inputs/human'/('body-'+v+'.png') for v in ['south','east','north']]
    batch,conditioning=prepare_views(fake,paths,folder)
    assert batch['rgb_cond'].shape==(1,3,512,512,3)
    assert batch['mask_cond'].shape==(1,3,512,512,1)
    assert batch['c2w_cond'].shape==(1,3,4,4)
    assert batch['intrinsic_cond'].shape==(1,3,3,3)
    assert not torch.equal(batch['rgb_cond'][0,0],batch['rgb_cond'][0,1])
    record={'state':'passed','inference_run':False,'checkpoint_header_only':True,
            'components':components,'conditioning':conditioning,
            'camera_orientation_verified':True,'joint_batch_shapes_verified':True}
    (EVIDENCE/'spar3d-adapter-inspection.json').write_text(json.dumps(record,indent=2))
    print(json.dumps(record),flush=True)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--worker',action='store_true')
    args=parser.parse_args()
    if args.worker:worker();return
    gpu=GpuCounters()
    try:
        result=supervise([str(ROOT/'envs/spar3d/Scripts/python.exe'),'-u','-B',str(Path(__file__).resolve()),'--worker'],
                         REPO,environment(SCRATCH),ROOT/'recovery-20261025/setup/spar3d-adapter-inspection-v2',gpu=gpu)
    finally:gpu.close()
    (EVIDENCE/'spar3d-adapter-inspection-v2-resources.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))
    raise SystemExit(result['exit_code'])


if __name__=='__main__':main()
