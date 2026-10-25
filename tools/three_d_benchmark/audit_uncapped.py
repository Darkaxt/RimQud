"""Bounded native audit: uncapped ownership/accounting without model/GPU work."""
import argparse
import ctypes as C
from ctypes import wintypes as W
import hashlib
import json
import os
from pathlib import Path
import sys
import uuid
from resources import Extended, Job, K, checked, supervise


def main(out):
    out.mkdir(parents=True,exist_ok=False)
    flags={}
    for profile,limit in [('capped',10_000_000_000),('uncapped',None)]:
        job=Job(limit)
        try:
            info=Extended()
            checked(K.QueryInformationJobObject(job.handle,9,C.byref(info),C.sizeof(info),None))
            assert info.basic.flags & 0x2000
            assert bool(info.basic.flags & 0x200)==(limit is not None)
            assert (info.job_limit==0) if limit is None else (info.job_limit==9_899_999_232)
            flags[profile]={'flags':info.basic.flags,'native_limit_readback':info.job_limit}
        finally:job.close()
    K.CreateEventW.argtypes=[C.c_void_p,W.BOOL,W.BOOL,W.LPCWSTR]
    K.CreateEventW.restype=W.HANDLE
    K.SetEvent.argtypes=[W.HANDLE]
    name='Local\\RimQudUncappedAudit-'+uuid.uuid4().hex
    event=K.CreateEventW(None,True,False,name);assert event
    env=os.environ.copy();env['RIMQUD_AUDIT_EVENT']=name

    class SyntheticGpu:
        def sample(self):
            import psutil
            return {'Dedicated Usage':[{'pid':p.pid,'bytes':100_000_000_000}
                     for p in psutil.process_iter() if p.name().lower().startswith('python')],
                    'Shared Usage':[]}

    try:
        probe=Path(__file__).with_name('audit_probe.py')
        result=supervise([sys.executable,'-B',str(probe),'tree'],probe.parent,env,out/'tree',
            ram_limit=None,vram_limit=None,gpu=SyntheticGpu(),
            observer=lambda pids: K.SetEvent(event) if len(pids)>=2 else None)
    finally:K.CloseHandle(event)
    assert result['exit_code']==0 and result['all_descendants_exited']
    assert len(result['seen_pids'])>=2 and result['peak_working_set_sum']>0
    assert result['peak_sampled_dedicated_gpu']>=100_000_000_000
    assert result['termination_reason'] is None and result['native_job_commit_limit_bytes'] is None
    evidence={'native_profiles':flags,'descendant_ownership_and_completion':True,
        'measurement_only_above_former_gpu_cap':True,'result':result,
        'limits':'Synthetic GPU values; no model or real GPU allocation. Child uses32MiB.',
        'resources_sha256':hashlib.sha256(Path(__file__).with_name('resources.py').read_bytes()).hexdigest()}
    (out/'audit.json').write_text(json.dumps(evidence,indent=2))
    print(json.dumps({'audit':str(out/'audit.json'),'passed':True}))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True)
    main(parser.parse_args().output)
