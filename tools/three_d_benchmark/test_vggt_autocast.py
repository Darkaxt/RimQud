"""Check native VGGT inference freezing: exact outputs, no FP32 weight changes.

PyTorch2.8 cached_cast caches BF16 copies only for FP32 leaves requiring gradients.
This measures that mechanism on an actual VGGT block, not a replacement network.
"""
import argparse
import json
from pathlib import Path
import sys

ROOT=Path('D:/Tools/RimQud/3d-benchmark-v1')
REPO=Path('C:/Users/darka/Documents/Projects/RimQud')
EVIDENCE=REPO/'evidence/limbless-pilot-v1/3d-benchmark-recovery-v1'


def worker():
    import torch
    sys.path.insert(0,str(ROOT/'sources/reconviagen-v05/wheels/vggt'))
    from vggt.layers.block import Block
    torch.manual_seed(42)
    with torch.inference_mode():
        block=Block(dim=256,num_heads=4,qk_norm=True,init_values=.01).eval().cuda()
        state={k:v.cpu().clone() for k,v in block.state_dict().items()}
        image=torch.randn(3,529,256,device='cuda')
        checks=[];outputs=[]
        for frozen in (False,True):
            block.requires_grad_(not frozen)
            torch.cuda.synchronize();torch.cuda.empty_cache()
            before=torch.cuda.memory_allocated()
            with torch.autocast('cuda',dtype=torch.bfloat16):
                output=block(image)
                torch.cuda.synchronize()
                live=torch.cuda.memory_allocated()-before
                outputs.append(output.cpu())
            del output
            checks.append({'frozen':frozen,'live_forward_extra_bytes_inside_autocast':live})
        torch.testing.assert_close(outputs[0],outputs[1],atol=0,rtol=0)
        assert checks[0]['live_forward_extra_bytes_inside_autocast']>checks[1]['live_forward_extra_bytes_inside_autocast']
        for name,value in block.state_dict().items():
            assert value.dtype==torch.float32 and torch.equal(value.cpu(),state[name]),name
        record={'state':'passed','native_component':'vggt.layers.block.Block',
            'torch_version':torch.__version__,'cuda':torch.version.cuda,'all_weights_unchanged_fp32':True,
            'bit_exact_outputs':True,'max_absolute_error':(outputs[0]-outputs[1]).abs().max().item(),
            'checks':checks,'model_inference':False,
            'source':'https://github.com/pytorch/pytorch/blob/v2.8.0/aten/src/ATen/autocast_mode.cpp#L110-L129'}
        (EVIDENCE/'vggt-autocast-audit.json').write_text(json.dumps(record,indent=2))
        print(json.dumps(record),flush=True)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--worker',action='store_true');args=parser.parse_args()
    if args.worker:worker();return
    from resources import GpuCounters,supervise
    from trials import environment
    gpu=GpuCounters()
    try:
        result=supervise([str(ROOT/'envs/reconviagen-v05/Scripts/python.exe'),'-u','-B',str(Path(__file__).resolve()),'--worker'],
            REPO,environment(Path('D:/Temp/rimqud-3d-recovery-20261025')),
            ROOT/'recovery-20261025/setup/vggt-autocast-audit-v1',gpu=gpu)
    finally:gpu.close()
    (EVIDENCE/'vggt-autocast-audit-resources.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2));raise SystemExit(result['exit_code'])


if __name__=='__main__':main()
