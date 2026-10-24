"""Finish checkpoint files and auxiliary assets after the main transfer exits.

Only downloads bytes and pins revisions. Never imports model implementations.
"""
import json
import os
from pathlib import Path
import shutil
import urllib.request
import prepare as p


ASSETS = {
    'rmbg-1.4': ('briaai/RMBG-1.4', ['*.json', '*.bin', '*.safetensors', 'LICENSE*', 'README*']),
    'birefnet': ('zhengpeng7/BiRefNet', ['*.json', '*.py', '*.safetensors', 'LICENSE*', 'README*']),
    'nirne': ('adsfda/NiRNE', ['*.json', '*fp16.safetensors', '*.txt', 'LICENSE*', 'README*']),
    'moge': ('Ruicheng/moge-2-vitl', ['*.json', '*.safetensors', '*.pt', 'LICENSE*', 'README*']),
    'recon-vggt': ('Stable-X/trellis-vggt-v0-2', ['pipeline.json', 'ckpts/*.json', 'ckpts/*.safetensors', 'LICENSE*', 'README*']),
    'vggt-object': ('Stable-X/vggt-object-v0-1', ['*.json', '*.safetensors', 'LICENSE*', 'README*']),
    'trellis2-base': ('microsoft/TRELLIS.2-4B', ['pipeline.json', 'ckpts/*.json', 'ckpts/*.safetensors', 'LICENSE*', 'README*']),
}


def main():
    os.environ.update(p.environment())
    os.environ['HF_HUB_DISABLE_PROGRESS_BARS'] = '1'
    from huggingface_hub import HfApi, snapshot_download, hf_hub_download
    # The first transfer's status is reconciled by file identity, not stale text.
    data = p.manifest()
    failures = {}
    for key in ('triposr', 'hi3dgen'):
        try:
            # Includes .ckpt/.pt files absent from the first transfer's filter.
            p.download(key)
        except Exception as error:
            failures[key] = type(error).__name__
    api = HfApi()
    # These two published pipelines reference decoder checkpoints from the
    # original TRELLIS repository. Download only the named supporting models.
    support_patterns = set()
    for path in (p.ROOT/'weights/hi3dgen/pipeline.json', p.ROOT/'weights/trellis2-fp8/pipeline_fp8.json'):
        for reference in json.loads(path.read_text())['args']['models'].values():
            prefix = 'microsoft/TRELLIS-image-large/'
            if reference.startswith(prefix):
                stem = reference[len(prefix):]
                support_patterns.update((stem+'.json', stem+'.safetensors'))
    ASSETS['trellis-support'] = ('microsoft/TRELLIS-image-large', sorted(support_patterns))
    record_path = p.EVIDENCE/'asset-downloads.json'
    records = json.loads(record_path.read_text()) if record_path.exists() else {}
    for name, (repo, patterns) in ASSETS.items():
        target = p.ROOT/'weights/shared'/name
        records.setdefault(name, {'repo': repo, 'target': str(target)})
        try:
            revision = records.get(name, {}).get('revision') or api.model_info(repo).sha
            records[name] = {'repo': repo, 'revision': revision, 'target': str(target), 'state': 'DOWNLOADING'}
            record_path.write_text(json.dumps(records, indent=2), encoding='utf-8')
            print(json.dumps({'downloading_asset': name, 'revision': revision}), flush=True)
            snapshot_download(repo, revision=revision, local_dir=target,
                              cache_dir=p.ROOT/'cache/huggingface/hub', allow_patterns=patterns,
                              max_workers=2)
            files = [{'path': str(f.relative_to(target)), 'bytes': f.stat().st_size, 'sha256': p.digest(f)}
                     for f in target.rglob('*') if f.is_file() and '.cache' not in f.parts]
            records[name].update(state='DOWNLOADED', files=files)
        except Exception as error:
            response = getattr(error, 'response', None)
            records[name].update(state='DOWNLOAD_BLOCKED', error_class=type(error).__name__,
                                 http_status=getattr(response, 'status_code', None))
            failures[name] = type(error).__name__
        record_path.write_text(json.dumps(records, indent=2), encoding='utf-8')
    # Populate Torch Hub's documented cache without invoking hub.load or torch.
    for name, owner in (('dinov2', 'facebookresearch'), ('naf', 'valeoai')):
        source = p.ROOT/'sources'/name
        revision = p.run(['git', 'rev-parse', 'HEAD'], 'revision-'+name, source, True).strip()
        cached = p.ROOT/'cache/torch/hub'/f'{owner}_{"NAF" if name == "naf" else name}_main'
        if not cached.exists():
            shutil.copytree(source, cached, ignore=shutil.ignore_patterns('.git', '__pycache__'))
        records[name+'-source'] = {'source': str(source), 'revision': revision, 'cached': str(cached)}
    hi_revision = p.manifest()['candidates']['hi3dgen']['weights']['revision']
    config_file = hf_hub_download('Stable-X/trellis-normal-v0-1', 'pipeline.json', revision=hi_revision,
                                 cache_dir=p.ROOT/'cache/huggingface/hub')
    dino_name = json.loads(Path(config_file).read_text())['args']['image_cond_model']
    dino_base = dino_name.replace('_reg', '')
    dino_full = dino_name.replace('_reg', '_reg4')
    urls = {
        'dino2-pretrain': f'https://dl.fbaipublicfiles.com/dinov2/{dino_base}/{dino_full}_pretrain.pth',
        'naf-pretrain': 'https://github.com/valeoai/NAF/releases/download/model/naf_release.pth',
        'u2net': 'https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2net.onnx',
    }
    for name, url in urls.items():
        folder = p.ROOT/('cache/u2net' if name == 'u2net' else 'cache/torch/hub/checkpoints')
        target = folder/url.rsplit('/', 1)[-1]
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            print(json.dumps({'downloading_auxiliary_checkpoint': name}), flush=True)
            partial = target.with_suffix(target.suffix+'.partial')
            urllib.request.urlretrieve(url, partial)
            partial.replace(target)
        records[name] = {'url': url, 'path': str(target), 'bytes': target.stat().st_size,
                         'sha256': p.digest(target), 'state': 'DOWNLOADED'}
    record_path.write_text(json.dumps(records, indent=2), encoding='utf-8')
    # Record remaining accesses rather than substituting gated mirrors.
    (p.EVIDENCE/'asset-completion-result.json').write_text(json.dumps({
        'failures': failures, 'models_initialized': 0,
        'pending': ['official DINOv3 access', 'SPAR3D checkpoint access']}, indent=2), encoding='utf-8')
    return 1 if failures else 0


if __name__ == '__main__':
    raise SystemExit(main())
