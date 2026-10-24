"""Read official model metadata and checkpoint access; no model code or weights load."""
import json
import os
import prepare as p


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', action='append')
    args = parser.parse_args()
    os.environ.update(p.environment())
    from huggingface_hub import HfApi, get_hf_file_metadata, hf_hub_url
    api = HfApi()
    output = p.EVIDENCE/'weight-access.json'
    records = json.loads(output.read_text()) if output.exists() else {}
    repos = args.repo or [v[2] for v in p.CANDIDATES.values() if v[2]] + [
        'facebook/dinov3-vitl16-pretrain-lvd1689m', 'briaai/RMBG-1.4',
        'Ruicheng/moge-2-vitl', 'Stable-X/trellis-vggt-v0-2',
        'Stable-X/vggt-object-v0-1', 'microsoft/TRELLIS.2-4B',
        'zhengpeng7/BiRefNet', 'Stable-X/yoso-normal-v1-8-1',
        'briaai/RMBG-2.0', 'adsfda/NiRNE',
    ]
    for repo in repos:
        try:
            info = api.model_info(repo, files_metadata=True)
            weights = [f for f in info.siblings if f.rfilename.endswith(('.safetensors', '.bin', '.pt', '.pth', '.ckpt'))]
            files = [{'name': f.rfilename, 'bytes': f.size} for f in info.siblings]
            if weights:
                get_hf_file_metadata(hf_hub_url(repo, weights[0].rfilename, revision=info.sha))
            records[repo] = {'revision': info.sha, 'gated': info.gated,
                             'checkpoint_head_access': True, 'files': files}
        except Exception as error:
            # Never retain signed download URLs or auth material from exception text.
            response = getattr(error, 'response', None)
            records[repo] = {'checkpoint_head_access': False, 'error_class': type(error).__name__,
                             'http_status': getattr(response, 'status_code', None)}
        print(json.dumps({'repo': repo, 'accessible': records[repo]['checkpoint_head_access']}), flush=True)
    output.write_text(json.dumps(records, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
