"""Stage official tiny architecture metadata and refresh gated-weight access."""
from pathlib import Path
import hashlib
import json
import os
from huggingface_hub import HfApi, hf_hub_download, get_hf_file_metadata, hf_hub_url
from trials import ROOT, EVIDENCE, initialize


def main():
    initialize()
    os.environ['HF_HOME'] = str(ROOT/'cache/huggingface')
    os.environ['HF_TOKEN_PATH'] = str(Path.home()/'.cache/huggingface/token')
    api = HfApi()
    info = api.model_info('facebook/dino-vitb16')
    path = Path(hf_hub_download(info.id,'config.json',revision=info.sha,
                              local_dir=ROOT/'weights/shared/dino-vitb16'))
    record = {'architecture':{'repo':info.id,'revision':info.sha,'path':str(path),
                              'sha256':hashlib.file_digest(path.open('rb'),'sha256').hexdigest()},
              'access':{}}
    for repo in ['facebook/dinov3-vitl16-pretrain-lvd1689m',
                 'stabilityai/stable-point-aware-3d','briaai/RMBG-2.0']:
        try:
            info = api.model_info(repo)
            file = next(s.rfilename for s in info.siblings if s.rfilename.endswith(('.safetensors','.bin','.ckpt')))
            get_hf_file_metadata(hf_hub_url(repo,file,revision=info.sha))
            record['access'][repo] = {'accessible':True,'revision':info.sha,'file':file}
        except Exception as error:
            record['access'][repo] = {'accessible':False,'error_class':type(error).__name__,
                                      'status':getattr(getattr(error,'response',None),'status_code',None)}
    (EVIDENCE/'access.json').write_text(json.dumps(record,indent=2))
    print(json.dumps(record,indent=2))


if __name__=='__main__':
    main()
