"""Repair NiRNE staging filter: this pinned repo ships .bin, not fp16 safetensors."""
import hashlib
import json
import os
from pathlib import Path
from trials import ROOT,EVIDENCE,SCRATCH


def main():
    os.environ.update(HF_HOME=str(ROOT/'cache/huggingface'),HF_XET_NUM_CONCURRENT_RANGE_GETS='4',
                      TEMP=str(SCRATCH),TMP=str(SCRATCH))
    from huggingface_hub import snapshot_download
    source = EVIDENCE.parent/'3d-benchmark-setup-v1/asset-downloads.json'
    asset = json.loads(source.read_text())['nirne']
    path = Path(snapshot_download(asset['repo'],revision=asset['revision'],
                local_dir=ROOT/'weights/shared/nirne',allow_patterns=['*.bin','*.py','*.json'],max_workers=1))
    files = [{'path':str(f.relative_to(path)),'bytes':f.stat().st_size,
              'sha256':hashlib.file_digest(f.open('rb'),'sha256').hexdigest()}
             for f in path.rglob('*') if f.is_file() and '.cache' not in f.parts]
    (EVIDENCE/'nirne-staging-repair.json').write_text(json.dumps({
        'repo':asset['repo'],'revision':asset['revision'],'reason':'Original filter omitted .bin and custom controlnet code',
        'files':files},indent=2))
    print(json.dumps(files,indent=2))


if __name__=='__main__':main()
