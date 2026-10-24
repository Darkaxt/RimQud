"""Small synthetic CPU audit and read-only GPU counter audit; never loads a model."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import ctypes as C
from ctypes import wintypes as W
import uuid
import hashlib

from resources import GpuCounters, gpu_for_pids, supervise


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    checks = {}
    mocked = {"Dedicated Usage": [{"pid": 1, "bytes": 7}, {"pid": 2, "bytes": 11},
                                  {"pid": 999, "bytes": 999999}],
              "Shared Usage": [{"pid": 2, "bytes": 5}]}
    assert gpu_for_pids(mocked, [1, 2]) == {"Dedicated Usage": 18, "Shared Usage": 5}
    checks["pid_scoping_and_descendant_sum"] = True
    probe = Path(__file__).with_name("audit_probe.py")
    env = os.environ.copy()
    k = C.WinDLL('kernel32', use_last_error=True)
    k.CreateEventW.argtypes = [C.c_void_p, W.BOOL, W.BOOL, W.LPCWSTR]
    k.CreateEventW.restype = W.HANDLE
    k.SetEvent.argtypes = [W.HANDLE]
    k.CloseHandle.argtypes = [W.HANDLE]
    env['RIMQUD_AUDIT_EVENT'] = 'Local\\RimQudAudit-' + uuid.uuid4().hex
    event = k.CreateEventW(None, True, False, env['RIMQUD_AUDIT_EVENT'])
    assert event
    try:
        okay = supervise([sys.executable, str(probe), "tree"], probe.parent, env,
                         out / "descendants", ram_limit=160_000_000,
                         audit_cpu_only=True,
                         observer=lambda pids: k.SetEvent(event) if len(pids) >= 2 else None)
    finally:
        k.CloseHandle(event)
    assert okay["exit_code"] == 0 and len(okay["seen_pids"]) >= 2
    assert okay["all_descendants_exited"] and okay["peak_job_committed_bytes"] < 160_000_000
    env.pop('RIMQUD_AUDIT_EVENT')
    checks["native_descendant_membership_and_completion"] = True
    denied = supervise([sys.executable, str(probe), "memory"], probe.parent, env,
                       out / "memory-denial", ram_limit=90_000_000, audit_cpu_only=True)
    assert denied["exit_code"] == 42 and denied["peak_job_committed_bytes"] <= 90_000_000
    checks["hard_commit_limit_denies_allocation"] = True
    try:
        supervise([sys.executable, str(probe), 'must-not-run'], probe.parent, env,
                  out/'omitted-gpu', gpu=None)
        raise AssertionError('An unmeasured workload was admitted')
    except ValueError:
        assert not (out/'omitted-gpu').exists()
    checks['omitted_gpu_provider_refuses_launch'] = True
    class MissingGpu:
        def sample(self):
            raise RuntimeError("synthetic provider unavailable")
    try:
        supervise([sys.executable, str(probe), "must-not-run"], probe.parent, env,
                  out / "missing-gpu", gpu=MissingGpu())
    except RuntimeError:
        pass
    missing = json.loads((out / "missing-gpu/result.json").read_text())
    assert "root_pid" not in missing
    checks["missing_gpu_provider_refuses_launch"] = True
    class ExcessGpu:
        def sample(self):
            return {"Dedicated Usage": [{"pid": p.pid, "bytes": 1000}
                                          for p in __import__('psutil').process_iter()
                                          if p.name().lower().startswith('python')],
                    "Shared Usage": []}
    excess = supervise([sys.executable, str(probe), "tree"], probe.parent, env,
                       out / "gpu-breach-simulation", gpu=ExcessGpu(), vram_limit=500)
    assert excess["termination_reason"] == "dedicated_vram_limit_exceeded"
    assert excess["all_descendants_exited"]
    checks["simulated_gpu_breach_stops_owned_tree_only"] = True
    gpu = GpuCounters()
    try:
        sample = gpu.sample()
        checks["actual_gpu_counters"] = sample
    finally:
        gpu.close()
    checks["nvidia_smi_snapshot"] = subprocess.check_output(
        ["nvidia-smi", "--query-gpu=name,memory.total,memory.used,memory.free", "--format=csv"],
        text=True)
    checks["limits_of_audit"] = [
        "No GPU allocation or model inference was performed.",
        "GPU breach test uses an injected provider; actual GPU counters read live unrelated processes.",
        "No claim of an instantaneous hard GPU quota or exhaustive GPU high-water mark.",
        "Job commit excludes shared/mapped pages; sampled resident sums cover these with possible double counting."]
    checks['implementation_sha256'] = {name: hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()
                                       for name in ('resources.py', 'audit.py', 'audit_probe.py')}
    (out / "audit.json").write_text(json.dumps(checks, indent=2), encoding="utf-8")
    print(json.dumps({"audit": str(out / "audit.json"), "synthetic_checks": 6}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    main(parser.parse_args().output)
