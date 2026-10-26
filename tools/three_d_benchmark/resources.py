"""Windows process-tree memory accounting. No model code is imported here.

Default job memory is hard-capped private commitment. Explicit None limits retain
ownership and measurement without caps. GPU counters are sampled, NOT a hard
driver quota. A missing counter provider is an error, never a zero sample.
"""
from __future__ import annotations

import ctypes as C
from ctypes import wintypes as W
import json
import os
from pathlib import Path
import re
import subprocess
import time

K = C.WinDLL("kernel32", use_last_error=True)
P = C.WinDLL("pdh", use_last_error=True)
PS = C.WinDLL("psapi", use_last_error=True)
SIZE = C.c_size_t
ULONG_PTR = SIZE


class Basic(C.Structure):
    _fields_ = [("user", C.c_longlong), ("job_user", C.c_longlong),
                ("flags", W.DWORD), ("min_ws", SIZE), ("max_ws", SIZE),
                ("active_limit", W.DWORD), ("affinity", ULONG_PTR),
                ("priority", W.DWORD), ("scheduling", W.DWORD)]


class IO(C.Structure):
    _fields_ = [(n, C.c_ulonglong) for n in
                ("read_ops", "write_ops", "other_ops", "read_bytes", "write_bytes", "other_bytes")]


class Extended(C.Structure):
    _fields_ = [("basic", Basic), ("io", IO), ("process_limit", SIZE),
                ("job_limit", SIZE), ("peak_process", SIZE), ("peak_job", SIZE)]


class Memory(C.Structure):
    _fields_ = [("cb", W.DWORD), ("faults", W.DWORD)] + [
        (n, SIZE) for n in ("peak_ws", "working_set", "peak_paged", "paged",
                            "peak_nonpaged", "nonpaged", "pagefile", "peak_pagefile", "private")]


class ValueUnion(C.Union):
    _fields_ = [("large", C.c_longlong), ("double", C.c_double), ("long", W.LONG)]


class Value(C.Structure):
    _anonymous_ = ("value",)
    _fields_ = [("status", W.DWORD), ("value", ValueUnion)]


class Item(C.Structure):
    _fields_ = [("name", W.LPWSTR), ("value", Value)]


K.CreateJobObjectW.argtypes = [C.c_void_p, W.LPCWSTR]
K.CreateJobObjectW.restype = W.HANDLE
K.SetInformationJobObject.argtypes = [W.HANDLE, C.c_int, C.c_void_p, W.DWORD]
K.QueryInformationJobObject.argtypes = [W.HANDLE, C.c_int, C.c_void_p, W.DWORD, C.c_void_p]
K.AssignProcessToJobObject.argtypes = [W.HANDLE, W.HANDLE]
K.TerminateJobObject.argtypes = [W.HANDLE, W.UINT]
K.OpenProcess.argtypes = [W.DWORD, W.BOOL, W.DWORD]
K.OpenProcess.restype = W.HANDLE
K.CloseHandle.argtypes = [W.HANDLE]
K.ResumeThread.argtypes = [W.HANDLE]
K.WaitForSingleObject.argtypes = [W.HANDLE, W.DWORD]
K.GetExitCodeProcess.argtypes = [W.HANDLE, C.POINTER(W.DWORD)]
PS.GetProcessMemoryInfo.argtypes = [W.HANDLE, C.c_void_p, W.DWORD]
P.PdhOpenQueryW.argtypes = [W.LPCWSTR, ULONG_PTR, C.POINTER(W.HANDLE)]
P.PdhAddEnglishCounterW.argtypes = [W.HANDLE, W.LPCWSTR, ULONG_PTR, C.POINTER(W.HANDLE)]
P.PdhCollectQueryData.argtypes = [W.HANDLE]
P.PdhGetFormattedCounterArrayW.argtypes = [W.HANDLE, W.DWORD, C.POINTER(W.DWORD),
                                          C.POINTER(W.DWORD), C.c_void_p]
P.PdhCloseQuery.argtypes = [W.HANDLE]


def checked(ok):
    if not ok:
        raise C.WinError(C.get_last_error())


class GpuCounters:
    def __init__(self):
        self.query = W.HANDLE()
        if P.PdhOpenQueryW(None, 0, C.byref(self.query)):
            raise RuntimeError("PDH query unavailable")
        self.counters = {}
        try:
            for name in ("Dedicated Usage", "Shared Usage"):
                counter = W.HANDLE()
                status = P.PdhAddEnglishCounterW(
                    self.query, rf"\GPU Process Memory(*)\{name}", 0, C.byref(counter))
                if status:
                    raise RuntimeError(f"GPU counter {name} unavailable: {status & 0xffffffff:#x}")
                self.counters[name] = counter
        except BaseException:
            self.close()
            raise

    def sample(self):
        status = P.PdhCollectQueryData(self.query)
        if status:
            raise RuntimeError(f"GPU collection failed: {status & 0xffffffff:#x}")
        result = {}
        for name, counter in self.counters.items():
            size, count = W.DWORD(), W.DWORD()
            status = P.PdhGetFormattedCounterArrayW(counter, 0x400, C.byref(size), C.byref(count), None)
            if status & 0xffffffff != 0x800007d2:  # PDH_MORE_DATA
                raise RuntimeError(f"GPU array sizing failed: {status & 0xffffffff:#x}")
            data = C.create_string_buffer(size.value)
            status = P.PdhGetFormattedCounterArrayW(counter, 0x400, C.byref(size), C.byref(count), data)
            if status:
                raise RuntimeError(f"GPU array read failed: {status & 0xffffffff:#x}")
            values = C.cast(data, C.POINTER(Item))
            rows = []
            for i in range(count.value):
                v = values[i]
                match = re.search(r"pid_(\d+)_", v.name)
                if match:
                    if v.value.status not in (0, 1):
                        raise RuntimeError(f"Invalid GPU counter status for {v.name}: {v.value.status}")
                    rows.append({"pid": int(match[1]), "instance": v.name, "bytes": v.value.large})
            result[name] = rows
        return result

    def close(self):
        if self.query:
            P.PdhCloseQuery(self.query)
            self.query = None


class Job:
    def __init__(self, limit):
        self.handle = K.CreateJobObjectW(None, None)
        checked(self.handle)
        info = Extended()
        info.basic.flags = 0x2000  # retain descendant ownership and kill on close
        # Leave explicit accounting headroom: the synthetic audit observed a
        # small native peak above the exact requested commit threshold before
        # Python received MemoryError. The user's ceiling remains unchanged.
        self.commit_limit = None if limit is None else limit - min(100_000_000, limit // 10)
        if self.commit_limit is not None:
            info.basic.flags |= 0x200  # job-wide private commitment
            info.job_limit = self.commit_limit
        checked(K.SetInformationJobObject(self.handle, 9, C.byref(info), C.sizeof(info)))
        self.process = None

    def start(self, argv, cwd, env, log):
        import _winapi
        import msvcrt
        # Assign while suspended, BEFORE any user code or descendant can execute.
        self.log = open(log, "wb", buffering=0)
        self.stdin = open(os.devnull, "rb")
        for f in (self.log, self.stdin):
            os.set_handle_inheritable(msvcrt.get_osfhandle(f.fileno()), True)
        si = subprocess.STARTUPINFO()
        si.dwFlags = subprocess.STARTF_USESTDHANDLES
        si.hStdInput = msvcrt.get_osfhandle(self.stdin.fileno())
        si.hStdOutput = si.hStdError = msvcrt.get_osfhandle(self.log.fileno())
        hp, ht, pid, _ = _winapi.CreateProcess(
            None, subprocess.list2cmdline(argv), None, None, True,
            0x4 | 0x08000000, env, str(cwd), si)
        self.process, self.pid = hp, pid
        try:
            checked(K.AssignProcessToJobObject(self.handle, hp))
            if K.ResumeThread(ht) == 0xffffffff:
                raise C.WinError(C.get_last_error())
        except BaseException:
            _winapi.TerminateProcess(hp, 125)
            _winapi.WaitForSingleObject(hp, _winapi.INFINITE)
            raise
        finally:
            K.CloseHandle(ht)
            for f in (self.log, self.stdin):
                os.set_handle_inheritable(msvcrt.get_osfhandle(f.fileno()), False)
        return pid

    def pids(self):
        # Native job membership, including descendants after their parent exits.
        buffer = C.create_string_buffer(8 + C.sizeof(ULONG_PTR) * 4096)
        checked(K.QueryInformationJobObject(self.handle, 3, buffer, len(buffer), None))
        count = C.cast(C.addressof(buffer) + 4, C.POINTER(W.DWORD))[0]
        return list(C.cast(C.addressof(buffer) + 8, C.POINTER(ULONG_PTR))[:count])

    def peak(self):
        info = Extended()
        checked(K.QueryInformationJobObject(self.handle, 9, C.byref(info), C.sizeof(info), None))
        return info.peak_job

    def stop(self, code=125):
        checked(K.TerminateJobObject(self.handle, code))

    def close(self):
        if self.process:
            K.CloseHandle(self.process)
        K.CloseHandle(self.handle)
        for name in ("log", "stdin"):
            if hasattr(self, name):
                getattr(self, name).close()


def process_memory(pid):
    handle = K.OpenProcess(0x410, False, pid)
    if not handle:
        # A member may exit between the job snapshot and this read.
        if C.get_last_error() in (87, 1168):
            return None
        raise C.WinError(C.get_last_error())
    try:
        info = Memory()
        info.cb = C.sizeof(info)
        checked(PS.GetProcessMemoryInfo(handle, C.byref(info), C.sizeof(info)))
        return {"pid": pid, "private_bytes": info.private, "working_set_bytes": info.working_set}
    finally:
        K.CloseHandle(handle)


def gpu_for_pids(snapshot, pids):
    members = set(pids)
    return {name: sum(r["bytes"] for r in rows if r["pid"] in members)
            for name, rows in snapshot.items()}


def coordinator_argv(argv, cwd, env):
    """Retain these resource caps while coordinating inference host-wide."""
    root = Path(os.environ['LOCALAPPDATA']) / 'Tools/llm-coordinator'
    pointer = json.loads((root / 'active.json').read_text())
    runtime = json.loads((root / 'releases' / pointer['release'] / 'runtime.json').read_text())
    launcher = Path.home() / '.agents/skills/local-ai-gate/scripts/invoke_native_gate.py'
    if not launcher.is_file():
        raise RuntimeError('Installed Coordinator local-ai-gate is required before inference')
    return [runtime['python'], '-B', str(launcher), 'exec', '--tool', 'local-ai',
            '--model', Path(argv[0]).parent.parent.name, '--owner-task',
            'Local AI generation: ' + Path(argv[0]).parent.parent.name,
            '--scratch-root', env.get('TEMP', 'D:/Temp/rimqud-local-ai'),
            '--work-directory', str(cwd), '--', *argv]


def supervise(argv, cwd, env, out, ram_limit=10_000_000_000,
              vram_limit=10_000_000_000, gpu=None, interval=.1, observer=None,
              audit_cpu_only=False):
    """Only used by an explicitly resumed benchmark, or small synthetic audit."""
    if gpu is None and not audit_cpu_only:
        raise ValueError('GPU accounting is mandatory; CPU-only mode is reserved for synthetic audits')
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    job = Job(ram_limit)
    started = time.perf_counter()
    result = {"argv": argv, "ram_limit_bytes": ram_limit, "vram_limit_bytes": vram_limit,
              "native_job_commit_limit_bytes": job.commit_limit,
              "measurement_mode": 'synthetic_cpu_only' if audit_cpu_only else 'gpu_supervised',
              "ram_enforcement": ("measurement only; no job commitment or resident cap" if ram_limit is None else
                                  "hard job-wide private commitment; sampled working-set sum"),
              "gpu_enforcement": ("measurement only; no dedicated usage cap" if vram_limit is None else
                                  "sampled process-tree dedicated usage; not hard driver quota"),
              "sample_interval_seconds": interval, "samples": 0, "seen_pids": [],
              "peak_working_set_sum": 0, "peak_private_sum": 0,
              "peak_sampled_dedicated_gpu": 0, "peak_sampled_shared_gpu": 0,
              "termination_reason": None}
    seen = set()
    try:
        if gpu is not None:
            gpu.sample()  # Fail closed BEFORE launch if provider cannot be read.
        launched_argv = argv if audit_cpu_only else coordinator_argv(argv, cwd, env)
        result['coordinator_gate'] = not audit_cpu_only
        result["root_pid"] = job.start(launched_argv, cwd, env, out / "workload.log")
        with (out / "samples.jsonl").open("w", encoding="utf-8") as stream:
            while True:
                pids = job.pids()
                seen.update(pids)
                if not pids:
                    break
                rows = [m for p in pids if (m := process_memory(p)) is not None]
                row = {"elapsed": time.perf_counter()-started, "pids": pids,
                       "private_sum": sum(m["private_bytes"] for m in rows),
                       "working_set_sum": sum(m["working_set_bytes"] for m in rows)}
                if observer:
                    observer(pids)
                for key in ("private_sum", "working_set_sum"):
                    target = "peak_private_sum" if key == "private_sum" else "peak_working_set_sum"
                    result[target] = max(result[target], row[key])
                if gpu is not None:
                    values = gpu_for_pids(gpu.sample(), pids)
                    row["gpu"] = values
                    result["peak_sampled_dedicated_gpu"] = max(result["peak_sampled_dedicated_gpu"], values["Dedicated Usage"])
                    result["peak_sampled_shared_gpu"] = max(result["peak_sampled_shared_gpu"], values["Shared Usage"])
                    if vram_limit is not None and values["Dedicated Usage"] > vram_limit and not result["termination_reason"]:
                        result["termination_reason"] = "dedicated_vram_limit_exceeded"
                        job.stop()
                if ram_limit is not None and row["working_set_sum"] > ram_limit and not result["termination_reason"]:
                    result["termination_reason"] = "resident_ram_limit_exceeded"
                    job.stop()
                stream.write(json.dumps(row)+"\n")
                stream.flush()
                result["samples"] += 1
                # Diagnostic sampling only; expiration never declares completion.
                # Fixed diagnostic sampling cadence even if the root exits
                # before its descendants; never use elapsed time as completion.
                time.sleep(interval)
        exit_code = W.DWORD()
        checked(K.GetExitCodeProcess(job.process, C.byref(exit_code)))
        result.update(exit_code=exit_code.value, peak_job_committed_bytes=job.peak(),
                      all_descendants_exited=True, seen_pids=sorted(seen))
    except BaseException as error:
        result["error"] = repr(error)
        if job.process:
            job.stop()
            while job.pids():
                K.WaitForSingleObject(job.process, 100)
        raise
    finally:
        result["duration_seconds"] = time.perf_counter()-started
        (out / "result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        job.close()
    return result
