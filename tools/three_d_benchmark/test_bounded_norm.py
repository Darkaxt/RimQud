"""Compare complete-group evaluation with the upstream FP32 group_norm math."""
import torch
import json
from pathlib import Path
from bounded_norm import group_norm32


def main():
    torch.manual_seed(42)
    checks=[]
    for dtype in [torch.float32,torch.float16,torch.bfloat16]:
      for groups in [1,8]:
        for affine in [False,True]:
            x=torch.randn(3111,64,dtype=dtype)*3+2
            original=x.clone()
            spans=[slice(0,37),slice(37,3111)]
            weight=torch.randn(64) if affine else None
            bias=torch.randn(64) if affine else None
            expected=torch.empty_like(x)
            for span in spans:
                dense=x[span].float().T.unsqueeze(0)
                normalized=torch.nn.functional.group_norm(dense,groups,weight,bias,1e-5)
                expected[span]=normalized.squeeze(0).T.to(dtype)
            actual=group_norm32(x,spans,groups,1e-5,weight,bias)
            assert torch.equal(x,original),'Normalization must not modify the input'
            tolerance={torch.float32:2e-6,torch.float16:4e-3,torch.bfloat16:3.2e-2}[dtype]
            error=(actual.float()-expected.float()).abs().max().item()
            torch.testing.assert_close(actual,expected,atol=tolerance,rtol=tolerance)
            checks.append({'dtype':str(dtype),'groups':groups,'affine':affine,'max_absolute_error':error})
    record={'same_normalization_population_verified':True,'input_preserved':True,'checks':checks}
    target=Path(__file__).resolve().parents[2]/'evidence/limbless-pilot-v1/3d-benchmark-recovery-v1/normalization-audit.json'
    target.write_text(json.dumps(record,indent=2))
    print(record)


if __name__=='__main__':main()
