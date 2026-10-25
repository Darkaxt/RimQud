"""Compare native mixed-FP8 model loading and the bounded meta assignment.

Exercise the pinned fork's real dense SS and sparse SLat forward classes with
small native configurations, including complex RoPE buffers and FP8 wrappers.
This is a loading-equivalence diagnostic, not a benchmark conversion.
"""
import argparse
import json
from pathlib import Path
import sys
from trials import ROOT,REPO,environment

EVIDENCE=REPO/'evidence/limbless-pilot-v1/3d-benchmark-recovery-v1'


def worker(label):
    sys.path[:0]=[str(ROOT/'sources/trellis2-fp8'),str(ROOT/'sources/comfyui')]
    import torch
    from accelerate import init_empty_weights
    from safetensors.torch import save_file,load_file
    from bounded_weights import load_into_empty
    from trellis_fp8 import materialize_native_rope,retire_finished_flow
    from trellis2.models import SparseStructureFlowModel,SLatFlowModel
    from trellis2.modules.sparse import SparseTensor
    folder=Path('D:/Temp/rimqud-3d-recovery-20261025/fp8-loader-audit')/label;folder.mkdir(parents=True,exist_ok=True)
    records=[]
    torch.manual_seed(42)
    spec=dict(resolution=4,in_channels=2,model_channels=64,cond_channels=32,
              out_channels=2,num_blocks=2,num_heads=4,mlp_ratio=2,pe_mode='rope',
              share_mod=True,initialization='scaled',qk_rms_norm=True,qk_rms_norm_cross=True,
              dtype='float8_e4m3fn')
    for cls in (SparseStructureFlowModel,SLatFlowModel):
        source=cls(**spec).eval()
        for parameter in source.parameters():
            parameter.data.copy_((torch.randn(parameter.shape)*.02).to(parameter.dtype))
        path=folder/(cls.__name__+'.safetensors')
        # The real published SS checkpoint omits its deterministic RoPE buffer.
        missing={'rope_phases'} if cls is SparseStructureFlowModel else set()
        save_file({k:v.contiguous() for k,v in source.state_dict().items() if k not in missing},path)
        # Reproduce native model.load_state_dict(load_file()) before comparison.
        reference=cls(**spec).eval();incompatible=reference.load_state_dict(load_file(path),strict=False)
        assert set(incompatible.missing_keys)==missing and not incompatible.unexpected_keys
        with init_empty_weights():bounded=cls(**spec)
        retained=materialize_native_rope(bounded)
        load=load_into_empty(bounded,path,'cpu',retained_buffers=retained)
        for name,value in reference.state_dict().items():
            other=bounded.state_dict()[name]
            assert value.dtype==other.dtype,(name,'dtype')
            assert torch.equal(value.contiguous().view(torch.uint8),other.contiguous().view(torch.uint8)),(name,'value')
        reference.cuda();bounded.cuda()
        t=torch.tensor([.5],device='cuda');cond=torch.randn(1,9,32,device='cuda')
        if cls is SparseStructureFlowModel:
            x=torch.randn(1,2,4,4,4,device='cuda')
        else:
            coords=torch.tensor([[0,0,0,0],[0,1,1,1],[0,2,1,3],[0,3,3,3]],device='cuda',dtype=torch.int32)
            x=SparseTensor(feats=torch.randn(4,2,device='cuda'),coords=coords)
        with torch.inference_mode():
            first=reference(x,t,cond);second=bounded(x,t,cond)
        if cls is SLatFlowModel:first=first.feats;second=second.feats
        assert torch.isfinite(first).all() and torch.isfinite(second).all()
        error=(first-second).abs().max().item()
        assert torch.equal(first,second),(cls.__name__,error)
        retire_finished_flow(bounded)
        assert all(p.is_meta for p in bounded.parameters()),'Finished weights must be released, not copied to CPU'
        records.append({'native_class':cls.__name__,'state_bytes_and_dtypes_identical':True,
                        'forward_bit_exact':True,'max_abs_error':error,
                        'finished_flow_weights_retired_to_meta':True,
                        'nonzero_output':bool(first.abs().max().item()>0),'loading':load})
        del source,reference,bounded,x,first,second;torch.cuda.empty_cache()
    record={'state':'passed','scope':'Native small dense and sparse FP8 loading/forward equivalence; not full-checkpoint inference or resource acceptance',
            'complex_rope_buffer_supported':True,'cases':records}
    (EVIDENCE/'trellis-fp8-loader-audit.json').write_text(json.dumps(record,indent=2))
    print(json.dumps(record),flush=True)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--worker',action='store_true');parser.add_argument('--label',required=True);args=parser.parse_args()
    if args.worker:worker(args.label);return
    from resources import GpuCounters,supervise
    gpu=GpuCounters()
    try:result=supervise([str(ROOT/'envs/trellis2-fp8/Scripts/python.exe'),'-u','-B',str(Path(__file__).resolve()),
                          '--worker','--label',args.label],ROOT/'sources/trellis2-fp8',
                         environment(Path('D:/Temp/rimqud-3d-recovery-20261025')),
                         ROOT/f'recovery-20261025/setup/fp8-loader-{args.label}',gpu=gpu)
    finally:gpu.close()
    (EVIDENCE/f'trellis-fp8-loader-audit-resources-{args.label}.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2));raise SystemExit(result['exit_code'])


if __name__=='__main__':main()
