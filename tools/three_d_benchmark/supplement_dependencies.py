"""Install explicitly required headless libraries and source submodules only."""
import json
from pathlib import Path
import prepare as p


MOGE_V2_REVISION = '925b8ed835a7a9cdb7578ba15c658a0afc969030'


def clone(name, url, expected_revision=None):
    target = p.ROOT / "sources" / name
    if not target.exists():
        p.run(["git", "clone", "--depth", "1", url, target], "clone-"+name)
        if expected_revision:
            p.run(['git', 'fetch', '--depth', '1', 'origin', expected_revision], 'fetch-pin-'+name, target)
            p.run(['git', 'checkout', '--detach', expected_revision], 'checkout-pin-'+name, target)
    revision = p.run(["git", "rev-parse", "HEAD"], "revision-"+name, target, True).strip()
    if expected_revision and revision != expected_revision:
        raise RuntimeError(f'{name} must use its recorded compatible source revision; existing checkout preserved')
    return target, {"path": str(target), "upstream": url, "revision": revision}


def main():
    sources, failures = {}, {}
    comfy, sources['comfyui'] = clone('comfyui', 'https://github.com/Comfy-Org/ComfyUI.git')
    clip, sources['clip'] = clone('clip', 'https://github.com/openai/CLIP.git')
    alpha, sources['alpha-clip'] = clone('alpha-clip', 'https://github.com/SunzeY/AlphaCLIP.git')
    moge, sources['moge'] = clone('moge', 'https://github.com/microsoft/MoGe.git', MOGE_V2_REVISION)
    moge_only = '--moge-v2-only' in __import__('sys').argv
    for key in (() if '--spar-only' in __import__('sys').argv or moge_only else
                ('pixal3d', 'trellis2-fp8', 'reconviagen-v05', 'hi3dgen')):
        python = p.ROOT / 'envs' / key / 'Scripts/python.exe'
        try:
            p.run(['uv', 'pip', 'install', '--python', python,
                   'triton-windows>=3.4,<3.5', 'xformers==0.0.32.post2',
                   'torchsde==0.2.6', 'ftfy', 'regex', 'requests', 'pyyaml'], 'supplement-'+key)
        except Exception as error:
            failures[key] = str(error)
    python = p.ROOT / 'envs/spar3d/Scripts/python.exe'
    if not moge_only:
        try:
            p.run(['uv', 'pip', 'install', '--python', python, 'setuptools==78.1.0', 'wheel'], 'clip-build-tools')
            p.run(['uv', 'pip', 'install', '--python', python, '--no-build-isolation',
                   clip, alpha, 'ftfy', 'regex', 'numpy==1.26.4'], 'clip-spar3d')
        except Exception as error:
            failures['spar3d'] = str(error)
    try:
        p.run(['uv', 'pip', 'install', '--python', p.ROOT / 'envs/pixal3d/Scripts/python.exe',
               '--reinstall-package', 'moge', '--no-cache', moge,
               'huggingface-hub==0.36.0', 'gradio==5.49.1',
               'numpy==1.26.4', 'torch==2.8.0', 'opencv-python-headless==4.11.0.86',
               'opencv-python==4.11.0.86'], 'moge-pixal3d')
        # hf-gradio belonged to the incompatible Gradio 6 installation. It is
        # not a dependency of the pinned Gradio 5 / MoGe 2 environment.
        p.run(['uv', 'pip', 'uninstall', '--python', p.ROOT/'envs/pixal3d/Scripts/python.exe',
               'hf-gradio'], 'retire-hf-gradio6')
        p.run(['git', 'submodule', 'update', '--init', '--recursive'], 'submodule-hi3dgen',
              p.ROOT / 'sources/hi3dgen')
    except Exception as error:
        failures['moge-or-nirne'] = str(error)
    (p.EVIDENCE / 'supplement-result.json').write_text(json.dumps({
        'sources': sources, 'failures': failures, 'models_initialized': 0}, indent=2), encoding='utf-8')
    print(json.dumps({'supplement_failures': failures}), flush=True)
    return 1 if failures else 0


if __name__ == '__main__':
    raise SystemExit(main())
