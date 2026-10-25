"""Resume an approved official checkpoint URL without exporting account tokens.

The short-lived signed file URL is provided by the owned browser workflow in
task-local scratch. Never print it, put it in argv or write it to durable logs.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys
import time
from urllib.parse import urlsplit
from resources import GpuCounters,supervise
from trials import ROOT,REPO,environment

SCRATCH=Path('D:/Temp/rimqud-3d-recovery-20261025')
EVIDENCE=REPO/'evidence/limbless-pilot-v1/3d-benchmark-recovery-v1'


def worker():
    import requests
    request=json.loads((SCRATCH/'approved-spar3d-url.json').read_text())
    host=urlsplit(request['url']).hostname
    if not (host.endswith('.hf.co') or host.endswith('.huggingface.co')):
        raise ValueError('Expected an official Hugging Face file endpoint')
    folder=ROOT/'weights/spar3d'
    partial=folder/'model.safetensors.partial';target=folder/'model.safetensors'
    if target.exists():raise RuntimeError('Final checkpoint already exists; inspect instead of replacing it')
    offset=partial.stat().st_size if partial.exists() else 0
    if offset>request['size']:raise ValueError('Partial file exceeds expected size')
    digest=hashlib.sha256()
    if offset:
        with partial.open('rb') as stream:
            for chunk in iter(lambda:stream.read(1024*1024),b''):digest.update(chunk)
    started=time.perf_counter();completed=offset
    state={k:request[k] for k in ['repo','revision','size','expected_sha256']}
    state.update(state='streaming',resumed_bytes=offset)
    # No deadline or retry loop: observe this original transfer through completion.
    with requests.get(request['url'],headers={'Range':f'bytes={offset}-','Accept-Encoding':'identity'},stream=True) as response:
        print(json.dumps({'http_status':response.status_code,'resumed_bytes':offset}),flush=True)
        if response.status_code!=206:raise RuntimeError(f'Checkpoint HTTP {response.status_code}')
        if response.headers.get('Content-Range')!=f"bytes {offset}-{request['size']-1}/{request['size']}":
            raise RuntimeError('Unexpected approved-file response range')
        with partial.open('ab') as output:
            for chunk in response.iter_content(1024*1024):
                if not chunk:continue
                output.write(chunk);digest.update(chunk);completed+=len(chunk)
                state.update(completed_bytes=completed,duration_seconds=time.perf_counter()-started)
                (EVIDENCE/'spar3d-stream-progress.json').write_text(json.dumps(state,indent=2))
    if completed!=request['size'] or digest.hexdigest()!=request['expected_sha256']:
        raise RuntimeError('Checkpoint size or official LFS digest differs')
    partial.rename(target)
    state.update(state='verified',sha256=digest.hexdigest())
    (EVIDENCE/'spar3d-download-receipt.json').write_text(json.dumps(state,indent=2))
    print(json.dumps(state),flush=True)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--worker',action='store_true')
    args=parser.parse_args()
    if args.worker:
        try:worker()
        except BaseException as error:
            # HTTP exceptions may contain a signed query. Preserve the failure
            # class and fixed diagnostics above, never print the exception URL.
            print(json.dumps({'state':'failed','exception_type':type(error).__name__}),flush=True)
            raise SystemExit(1)
        return
    gpu=GpuCounters()
    try:
        result=supervise([sys.executable,'-u','-B',__file__,'--worker'],REPO,
                         environment(SCRATCH),ROOT/'recovery-20261025/downloads/spar3d-stream',gpu=gpu)
    finally:gpu.close()
    (EVIDENCE/'spar3d-stream-resources.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
