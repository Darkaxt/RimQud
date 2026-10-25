"""Verify the completed native transfer at its actual CDN-selected filename.

The first aria2 wrapper used global --out with --input-file, so aria2 correctly
downloaded/verified the whole file but selected the response's hashed filename.
Reconcile that existing result; do not redownload or discard the valid prefix.
"""
import hashlib
import json
from pathlib import Path
import time
from trials import ROOT,REPO


def main():
    evidence=REPO/'evidence/limbless-pilot-v1/3d-benchmark-recovery-v1'
    folder=(ROOT/'weights/spar3d').resolve()
    source=folder/'3972a8c64bdb55572f258bf42b277c289baa420dd43856e188e3f4cf2b2b2ae5'
    target=folder/'model.safetensors'
    state=json.loads((evidence/'spar3d-aria2-progress.json').read_text())
    result=json.loads((evidence/'spar3d-aria2-resources.json').read_text())
    assert result['all_descendants_exited'] and result['exit_code']==1
    assert source.resolve().parent==folder and target.resolve().parent==folder
    if target.exists():raise RuntimeError('Final checkpoint already exists; inspect instead of replacing')
    assert source.stat().st_size==state['size']
    started=time.perf_counter()
    with source.open('rb') as stream:actual=hashlib.file_digest(stream,'sha256').hexdigest()
    if actual!=state['expected_sha256']:raise RuntimeError('Actual completed file differs from official LFS digest')
    source.rename(target)
    with (folder/'config.yaml').open('rb') as stream:config_sha=hashlib.file_digest(stream,'sha256').hexdigest()
    state.update(state='verified',sha256=actual,config_sha256=config_sha,completed_bytes=state['size'],percent=100,
                 independent_verification_seconds=time.perf_counter()-started,
                 reconciliation='Native download and checksum succeeded under CDN-selected filename; wrapper inspected the untouched old prefix because global --out is ignored for --input-file. Corrected per-URI binding in source; independently hashed existing completed file and renamed it. No duplicate download.',
                 actual_download_filename=source.name,native_aria2_download_succeeded=True,
                 initial_wrapper_exit_code=1)
    (evidence/'spar3d-download-receipt.json').write_text(json.dumps(state,indent=2))
    access_path=evidence/'access-status.json';access=json.loads(access_path.read_text())
    access['spar3d'].update(weights_downloaded=True,download_status='Verified complete: official LFS size and SHA256 match; see spar3d-download-receipt.json')
    access_path.write_text(json.dumps(access,indent=2))
    print(json.dumps(state,indent=2))


if __name__=='__main__':main()
