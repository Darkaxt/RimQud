"""Reproduce the generic scheduler's wrong sign and verify checkpoint-bound loader."""
import json
from pathlib import Path
import sys
import torch
from diffusers import FlowMatchEulerDiscreteScheduler
from trial_worker import ROOT,load_triposg_scheduler


def main():
    sys.path.insert(0,str(ROOT/'sources/triposg'))
    weights=ROOT/'weights/triposg'
    native=load_triposg_scheduler(weights)
    generic=FlowMatchEulerDiscreteScheduler.from_pretrained(str(weights/'scheduler'),local_files_only=True)
    native.set_timesteps(50,device='cpu');generic.set_timesteps(50,device='cpu')
    sample=torch.zeros(1,2,3,dtype=torch.float16);velocity=torch.ones_like(sample)
    correct=native.step(velocity,native.timesteps[0],sample,return_dict=False)[0]
    wrong=generic.step(velocity,generic.timesteps[0],sample,return_dict=False)[0]
    assert torch.all(correct>0) and torch.all(wrong<0),'Opposite update sign must be reproduced'
    assert torch.allclose(correct.float(),torch.full_like(correct.float(),.02),atol=1e-5)
    assert torch.equal(native.timesteps,torch.arange(1000,0,-20,dtype=torch.float32))
    declared=json.loads((weights/'model_index.json').read_text())['scheduler']
    assert [type(native).__module__,type(native).__name__]==declared
    result={'state':'passed','checkpoint_declared_scheduler':declared,
            'generic_first_update':wrong.float().mean().item(),'native_first_update':correct.float().mean().item(),
            'native_timesteps':native.timesteps.tolist(),'inference_run':False}
    evidence=Path(__file__).resolve().parents[2]/'evidence/limbless-pilot-v1/3d-benchmark-recovery-v1/triposg-scheduler-audit.json'
    evidence.write_text(json.dumps(result,indent=2));print(json.dumps(result))


if __name__=='__main__':main()
