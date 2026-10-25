"""Verify exact per-parameter loading, FP16 conversion and integer-buffer preservation."""
from pathlib import Path
import json
import torch
from accelerate import init_empty_weights
from safetensors.torch import save_file,save_model,load_file
from bounded_weights import load_into_empty


class Fixture(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.layer=torch.nn.Linear(11,7)
        self.register_buffer('counts',torch.tensor([1,3,7],dtype=torch.int64))
        self.register_buffer('frequencies',torch.tensor([.1,.2]),persistent=False)


class SharedFixture(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.primary=torch.nn.Linear(11,7)
        self.alias=self.primary


class MixedFP8Fixture(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.quantized=torch.nn.Parameter(torch.zeros(5,7,dtype=torch.float8_e4m3fn),requires_grad=False)
        self.normal=torch.nn.Parameter(torch.zeros(7,dtype=torch.float32),requires_grad=False)


def main():
    torch.manual_seed(42)
    original=Fixture()
    folder=Path('D:/Temp/rimqud-3d-recovery-20261025/bounded-weight-test')
    folder.mkdir(exist_ok=True)
    path=folder/'fixture.safetensors'; save_file(original.state_dict(),path)
    with init_empty_weights():loaded=Fixture()
    result=load_into_empty(loaded,path,'cpu',torch.float16)
    for key,value in loaded.state_dict().items():
        reference=original.state_dict()[key]
        if reference.is_floating_point():reference=reference.half()
        assert torch.equal(value,reference),key
    assert loaded.counts.dtype==torch.int64
    assert loaded.frequencies.dtype==torch.float16,'Nonpersistent floating buffers must follow the requested inference dtype'
    assert torch.equal(loaded.frequencies,original.frequencies.half())
    shared=SharedFixture();shared_path=folder/'shared.safetensors'
    save_model(shared,shared_path)
    prefixed=folder/'prefixed.safetensors'
    save_file({'component.'+k:v for k,v in load_file(shared_path).items()},prefixed)
    with init_empty_weights():restored=SharedFixture()
    prefix_result=load_into_empty(restored,prefixed,'cpu',torch.float16,prefix='component.')
    for k,v in restored.state_dict().items():assert torch.equal(v,shared.state_dict()[k].half()),k
    assert restored.primary.weight is restored.alias.weight
    quantized=MixedFP8Fixture()
    quantized.quantized.copy_((torch.arange(35).reshape(5,7).float()/8).to(torch.float8_e4m3fn))
    quantized.normal.copy_(torch.arange(7).float()/3)
    fp8_path=folder/'mixed-fp8.safetensors';save_file(quantized.state_dict(),fp8_path)
    with init_empty_weights():fp8_loaded=MixedFP8Fixture()
    fp8_result=load_into_empty(fp8_loaded,fp8_path,'cpu')
    assert fp8_loaded.quantized.dtype==torch.float8_e4m3fn
    assert fp8_loaded.normal.dtype==torch.float32
    assert torch.equal(fp8_loaded.quantized.view(torch.uint8),quantized.quantized.view(torch.uint8))
    assert torch.equal(fp8_loaded.normal,quantized.normal)
    record={'exact_checkpoint_assignment_verified':True,'nonpersistent_float_buffers_cast':True,
            'prefix_and_tied_alias_assignment':prefix_result,'mixed_fp8_assignment':fp8_result,**result}
    evidence=Path(__file__).resolve().parents[2]/'evidence/limbless-pilot-v1/3d-benchmark-recovery-v1/weights-audit.json'
    evidence.write_text(json.dumps(record,indent=2))
    print(record)


if __name__=='__main__':main()
