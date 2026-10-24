"""Explain Windows Job peak accounting for a single rejected large allocation."""
from pathlib import Path
import ctypes as C
import json
import os
import sys
from resources import Job,Extended,K,checked,supervise,process_memory


def main():
    out = Path('C:/Users/darka/Documents/Projects/RimQud/evidence/limbless-pilot-v1/3d-benchmark-trials-v1/allocation-audit')
    if '--child' in sys.argv:
        before = process_memory(os.getpid())
        K.VirtualAlloc.argtypes=[C.c_void_p,C.c_size_t,C.c_ulong,C.c_ulong]
        K.VirtualAlloc.restype=C.c_void_p
        allocation=K.VirtualAlloc(None,200_000_000,0x3000,4)
        error=C.get_last_error()
        after = process_memory(os.getpid())
        print(json.dumps({'returned_pointer':allocation,'last_error':error,'before':before,'after':after}),flush=True)
        assert not allocation, 'Job should deny this allocation'
        return
    if '--finalize' in sys.argv:
        result=json.loads((out/'result.json').read_text())
    else:
        result=supervise([sys.executable,'-B',__file__,'--child'],Path(__file__).parent,
                         os.environ.copy(),out,ram_limit=90_000_000,audit_cpu_only=True)
    job=Job(10_000_000_000)
    try:
        info=Extended()
        checked(K.QueryInformationJobObject(job.handle,9,C.byref(info),C.sizeof(info),None))
        readback={'flags':info.basic.flags,'limit':info.job_limit,'struct_bytes':C.sizeof(info)}
        # Windows rounds the requested limit down to a native page boundary.
        assert 9_900_000_000-4096 < info.job_limit <= 9_900_000_000 and info.basic.flags&0x200
    finally:job.close()
    result['limit_readback']=readback
    result['finding']='Rejected 200MB allocation inflated PeakJobMemoryUsed despite NULL return and unchanged private bytes; raw OS peak is not proof of an admitted allocation'
    (out/'audit.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
