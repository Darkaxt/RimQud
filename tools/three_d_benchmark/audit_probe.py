"""Synthetic monitor test only: small allocations; no CUDA/candidate imports."""
import os
import subprocess
import sys

if sys.argv[1] == "tree":
    child = subprocess.Popen([sys.executable, __file__, "child"], stdin=subprocess.PIPE)
    assert child.stdin is not None
    child.stdin.write(b"finish\n")
    child.stdin.close()
    raise SystemExit(child.wait())
elif sys.argv[1] == "child":
    blocks = [bytearray(1024*1024) for _ in range(32)]
    if name := os.environ.get('RIMQUD_AUDIT_EVENT'):
        import ctypes as C
        from ctypes import wintypes as W
        k = C.WinDLL('kernel32', use_last_error=True)
        k.OpenEventW.argtypes = [W.DWORD, W.BOOL, W.LPCWSTR]
        k.OpenEventW.restype = W.HANDLE
        k.WaitForSingleObject.argtypes = [W.HANDLE, W.DWORD]
        k.CloseHandle.argtypes = [W.HANDLE]
        event = k.OpenEventW(0x100000, False, name)
        assert event
        assert k.WaitForSingleObject(event, 0xffffffff) == 0
        k.CloseHandle(event)
    sys.stdin.readline()
    print(os.getpid(), len(blocks))
elif sys.argv[1] == "memory":
    blocks = []
    try:
        while True:
            blocks.append(bytearray(1024*1024))
    except MemoryError:
        print("Expected native job allocation denial", len(blocks))
        raise SystemExit(42)
else:
    raise RuntimeError("This probe was not permitted to execute")
