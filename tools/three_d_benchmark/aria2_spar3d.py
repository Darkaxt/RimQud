"""Download an approved pinned SPAR3D or shared DINOv3 checkpoint with aria2.

The original sequential worker must have exited first. Retain a recoverable
contiguous prefix until the new transfer is verified, because segmented HTTP
downloads need their own .aria2 map and cannot be resumed by file length alone.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
from urllib.parse import urlsplit
from resources import GpuCounters,supervise
from trials import ROOT,REPO,environment

SCRATCH=Path('D:/Temp/rimqud-3d-recovery-20261025')
EVIDENCE=REPO/'evidence/limbless-pilot-v1/3d-benchmark-recovery-v1'
ARIA=Path('C:/Users/darka/AppData/Local/Tools/aria2c.exe')


def worker(checkpoint):
    import psutil
    for process in psutil.process_iter(['pid','cmdline']):
        command=process.info['cmdline'] or []
        if any(str(p).endswith('stream_spar3d.py') for p in command) and '--worker' in command:
            raise RuntimeError('Original sequential worker is still live; do not overlap writers')
    request=json.loads((SCRATCH/f'approved-{checkpoint}-url.json').read_text())
    expected={'spar3d':('stabilityai/stable-point-aware-3d','5699918cb34f55cd7d828493d2725f3038313761'),
              'dinov3':('facebook/dinov3-vitl16-pretrain-lvd1689m','ea8dc2863c51be0a264bab82070e3e8836b02d51')}
    assert (request['repo'],request['revision'])==expected[checkpoint]
    assert urlsplit(request['url']).hostname.endswith('.hf.co')
    folder=ROOT/('weights/spar3d' if checkpoint=='spar3d' else 'weights/shared/dinov3')
    folder.mkdir(parents=True,exist_ok=True)
    partial=folder/'model.safetensors.partial';target=folder/'model.safetensors'
    if target.exists():raise RuntimeError('Checkpoint already exists; inspect it')
    prefix=SCRATCH/f'{checkpoint}-sequential-prefix.safetensors'
    prefix_sha=None;size=0
    if checkpoint=='spar3d':
        if prefix.exists():raise RuntimeError('Existing recovery prefix must be reconciled')
        size=partial.stat().st_size
        if not 0<size<request['size']:raise ValueError('Expected an incomplete contiguous prefix')
    elif partial.exists():
        raise RuntimeError('Existing DINOv3 partial must be inspected before another transfer')
    if shutil.disk_usage(SCRATCH).free<size+(request['size']-size)+1_000_000_000:
        raise RuntimeError('Insufficient space for recovery prefix and remaining checkpoint')
    if size:
        shutil.copyfile(partial,prefix)
        with prefix.open('rb') as stream:prefix_sha=hashlib.file_digest(stream,'sha256').hexdigest()
    state={key:request[key] for key in ['repo','revision','size','expected_sha256']}
    state.update(state='segmented_transfer',contiguous_prefix_bytes=size,
                 recovery_prefix=str(prefix) if size else None,recovery_prefix_sha256=prefix_sha,
                 downloader=str(ARIA),connections=8,
                 reason='Use installed segmented CLI for the official approved file; no account credentials exported',
                 transport_timeouts='Native aria2 HTTP/connect defaults60s, unavoidable CLI range1-600; no overall deadline, no automatic retries')
    progress=EVIDENCE/f'{checkpoint}-aria2-progress.json';progress.write_text(json.dumps(state,indent=2))
    private_input=SCRATCH/f'{checkpoint}-aria2-input.txt'
    # aria2's global --out applies to positional URIs, not --input-file entries.
    # Bind the output name in the per-URI options so a CDN Content-Disposition
    # cannot choose a different filename.
    private_input.write_text(request['url']+'\n  dir='+str(folder)+'\n  out='+partial.name+'\n',encoding='utf-8')
    command=[str(ARIA),'--input-file='+str(private_input),'--dir='+str(folder),
             '--continue=true','--auto-file-renaming=false','--allow-overwrite=false',
             '--file-allocation=none','--max-concurrent-downloads=1','--split=8',
             '--max-connection-per-server=8','--min-split-size=16M','--max-tries=1',
             '--retry-wait=0','--summary-interval=10','--enable-color=false','--human-readable=false',
             '--check-integrity=true','--checksum=sha-256='+request['expected_sha256']]
    started=time.perf_counter()
    # Native errors can include the signed file URL. Keep raw output only in
    # this task's private expendable scratch, never in durable tool output.
    with (SCRATCH/f'{checkpoint}-aria2-private.log').open('w',encoding='utf-8') as raw:
        process=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                                 text=True,encoding='utf-8',errors='replace')
        for line in process.stdout:
            raw.write(line);raw.flush()
            match=re.search(r'(\d+)B/(\d+)B\((\d+)%\)',line)
            if match:
                state.update(completed_bytes=int(match[1]),percent=int(match[3]),
                             duration_seconds=time.perf_counter()-started)
                progress.write_text(json.dumps(state,indent=2))
        code=process.wait()
    state.update(exit_code=code,duration_seconds=time.perf_counter()-started)
    if code:
        state['state']='transfer_failed';progress.write_text(json.dumps(state,indent=2))
        print(json.dumps({'state':'transfer_failed','aria2_exit_code':code,'recovery_prefix_preserved':bool(size)}),flush=True)
        raise SystemExit(code)
    with partial.open('rb') as stream:actual=hashlib.file_digest(stream,'sha256').hexdigest()
    if partial.stat().st_size!=request['size'] or actual!=request['expected_sha256']:
        raise RuntimeError('Independent checkpoint size/SHA256 differs from official LFS digest')
    partial.rename(target)
    state.update(state='verified',sha256=actual,completed_bytes=request['size'],percent=100)
    progress.write_text(json.dumps(state,indent=2))
    (EVIDENCE/f'{checkpoint}-download-receipt.json').write_text(json.dumps(state,indent=2))
    if checkpoint=='dinov3':
        access_path=EVIDENCE/'access-status.json';access=json.loads(access_path.read_text())
        access['dinov3'].update(weights_downloaded=True,download_status='Official pinned size and SHA256 verified; see dinov3-download-receipt.json')
        access_path.write_text(json.dumps(access,indent=2))
    print(json.dumps(state),flush=True)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--worker',action='store_true')
    parser.add_argument('--checkpoint',choices=['spar3d','dinov3'],default='spar3d');args=parser.parse_args()
    if args.worker:worker(args.checkpoint);return
    gpu=GpuCounters()
    try:result=supervise([sys.executable,'-u','-B',str(Path(__file__).resolve()),'--worker','--checkpoint',args.checkpoint],
                         REPO,environment(SCRATCH),ROOT/f'recovery-20261025/downloads/{args.checkpoint}-aria2',gpu=gpu)
    finally:gpu.close()
    (EVIDENCE/f'{args.checkpoint}-aria2-resources.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2));raise SystemExit(result['exit_code'])


if __name__=='__main__':main()
