"""Compare actual native FlexiCubes meshes before/after surface-only normalization."""
import argparse
import json
from pathlib import Path
import sys

ROOT=Path('D:/Tools/RimQud/3d-benchmark-v1')
REPO=Path('C:/Users/darka/Documents/Projects/RimQud')
EVIDENCE=REPO/'evidence/limbless-pilot-v1/3d-benchmark-recovery-v1'


def worker():
    import torch
    from types import MethodType
    from bounded_flexicubes import normalize_surface_weights
    sys.path[:0]=[str(ROOT/'sources/reconviagen-v05'),str(ROOT/'sources/reconviagen-v05/wheels/vggt')]
    from trellis.representations.mesh.flexicube import FlexiCubes
    from trellis.representations.mesh.utils_cube import construct_dense_grid
    torch.manual_seed(42);checks=[]
    with torch.inference_mode():
        for mode in ('default','learned','mixed'):
            resolution=13
            verts,cubes=construct_dense_grid(resolution,'cuda')
            verts=verts.float()/resolution-.5
            field=((verts-torch.tensor([.025,-.035,.01],device='cuda'))/
                   torch.tensor([.31,.23,.4],device='cuda')).square().sum(-1)-1
            beta=None if mode=='default' else torch.randn(len(cubes),12,device='cuda')
            alpha=None if mode!='learned' else torch.randn(len(cubes),8,device='cuda')
            gamma=None if mode=='default' else torch.randn(len(cubes),device='cuda')
            colors=torch.rand(len(verts),3,device='cuda') if mode=='learned' else None
            native=FlexiCubes('cuda');compact=FlexiCubes('cuda')
            compact._normalize_weights=MethodType(normalize_surface_weights,compact)
            mask,_=native._identify_surf_cubes(field,cubes)
            norm_original=native._normalize_weights(beta,alpha,gamma,mask,.99)
            norm_compact=compact._normalize_weights(beta,alpha,gamma,mask,.99)
            norm_error=max((a-b).abs().max().item() for a,b in zip(norm_original,norm_compact))
            for left,right in zip(norm_original,norm_compact):
                torch.testing.assert_close(left,right,atol=2e-7,rtol=2e-7)
            expected=native(verts,field,cubes,resolution,beta=beta,alpha=alpha,gamma_f=gamma,voxelgrid_colors=colors)
            repeat=native(verts,field,cubes,resolution,beta=beta,alpha=alpha,gamma_f=gamma,voxelgrid_colors=colors)
            actual=compact(verts,field,cubes,resolution,beta=beta,alpha=alpha,gamma_f=gamma,voxelgrid_colors=colors)
            for left,right in zip(expected,actual):
                if left is None:assert right is None
                elif not left.is_floating_point():assert torch.equal(left,right)
                else:torch.testing.assert_close(left,right,atol=2e-6,rtol=2e-6)
            if colors is not None:
                neutral=compact(verts,field,cubes,resolution,beta=beta,alpha=alpha,gamma_f=gamma,voxelgrid_colors=None)
                torch.testing.assert_close(neutral[0],actual[0],atol=2e-6,rtol=2e-6)
                assert torch.equal(neutral[1],actual[1])
            assert len(expected[0])>0 and len(expected[1])>0
            checks.append({'mode':mode,'resolution':resolution,'vertices':len(actual[0]),
                           'faces':len(actual[1]),'bit_exact_faces':True,
                           'normalization_max_absolute_error':norm_error,
                           'coordinate_max_absolute_error':(expected[0]-actual[0]).abs().max().item(),
                           'native_repeat_coordinate_max_absolute_error':(expected[0]-repeat[0]).abs().max().item(),
                           'unused_color_omission_geometry_verified':colors is not None})
    record={'state':'passed','native_full_mesher_compared':True,'checks':checks,
            'coordinate_tolerance':{'absolute':2e-6,'relative':2e-6},
            'limits':'GPU reductions have floating-point roundoff; exact face indices required, coordinate differences and native self-variation reported',
            'change':'Gather surface rows before the same pointwise weight normalization; no topology, grid or field changes'}
    (EVIDENCE/'recon-flexicubes-audit.json').write_text(json.dumps(record,indent=2))
    print(json.dumps(record),flush=True)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--worker',action='store_true')
    parser.add_argument('--label',required=True);args=parser.parse_args()
    if not args.label.replace('-','').isalnum():raise ValueError('Simple diagnostic label required')
    if args.worker:worker();return
    from resources import GpuCounters,supervise
    from trials import environment
    gpu=GpuCounters()
    try:
        result=supervise([str(ROOT/'envs/reconviagen-v05/Scripts/python.exe'),'-u','-B',str(Path(__file__).resolve()),'--worker','--label',args.label],
            REPO,environment(Path('D:/Temp/rimqud-3d-recovery-20261025')),
            ROOT/'recovery-20261025/setup'/('recon-flexicubes-audit-'+args.label),gpu=gpu)
    finally:gpu.close()
    (EVIDENCE/('recon-flexicubes-audit-'+args.label+'-resources.json')).write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2));raise SystemExit(result['exit_code'])


if __name__=='__main__':main()
