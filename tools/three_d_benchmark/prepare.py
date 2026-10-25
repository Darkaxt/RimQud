"""Prepare pinned sources, isolated dependencies and identical inputs; no inference.

Every operation is explicit. No module from a candidate is imported, no model is
initialized, and no server is started. Runtime files live outside the source repo.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from datetime import datetime, timezone

REPO = Path(__file__).resolve().parents[2]
ROOT = Path("D:/Tools/RimQud/3d-benchmark-v1")
SCRATCH = Path("D:/Temp/rimqud-3d-benchmark-setup-20261024")
SOURCE = REPO / "local/limbless-pilot-v1/bodies/dromad/female/hulk"
PYTHON = Path("C:/Users/darka/AppData/Local/Programs/Python/Python311/python.exe")
EVIDENCE = REPO / "evidence/limbless-pilot-v1/3d-benchmark-setup-v1"
CANDIDATES = {
    "triposg": ("VAST-AI-Research/TripoSG", "main", "VAST-AI/TripoSG"),
    "pixal3d": ("TencentARC/Pixal3D", "master", "TencentARC/Pixal3D"),
    "trellis2-fp8": ("visualbruno/ComfyUI-Trellis2", "main", "visualbruno/TRELLIS.2-4B-FP8"),
    "spar3d": ("Stability-AI/stable-point-aware-3d", "main", "stabilityai/stable-point-aware-3d"),
    "hi3dgen": ("bytedance/Hi3DGen", "main", "Stable-X/trellis-normal-v0-1"),
    "triposr": ("VAST-AI-Research/TripoSR", "main", "stabilityai/TripoSR"),
    "reconviagen-v05": ("GAP-LAB-CUHK-SZ/ReconViaGen", "v0.5", None),
}


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def environment():
    env = os.environ.copy()
    SCRATCH.mkdir(parents=True, exist_ok=True)
    for key in ("TEMP", "TMP", "TMPDIR"):
        env[key] = str(SCRATCH)
    env.update(HF_HOME=str(ROOT / "cache/huggingface"),
               HF_TOKEN_PATH=str(Path.home() / ".cache/huggingface/token"),
               HF_XET_NUM_CONCURRENT_RANGE_GETS="4",
               UV_PYTHON_INSTALL_DIR=str(ROOT / "python"),
               UV_CACHE_DIR=str(ROOT / "cache/uv"),
               PIP_CACHE_DIR=str(ROOT / "cache/pip"),
               TORCH_HOME=str(ROOT / "cache/torch"),
               U2NET_HOME=str(ROOT / 'cache/u2net'),
               TRANSPARENT_BACKGROUND_FILE_PATH=str(ROOT/'cache'),
               PYTHONDONTWRITEBYTECODE="1", UV_LINK_MODE="copy")
    return env


def run(argv, log_name, cwd=None, capture=False, env=None):
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    print(json.dumps({"operation": log_name, "argv": list(map(str, argv))}), flush=True)
    with (EVIDENCE / f"{log_name}.log").open("w", encoding="utf-8") as log:
        p = subprocess.Popen(list(map(str, argv)), cwd=cwd, env=env or environment(),
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             text=True, encoding="utf-8", errors="replace")
        lines = []
        for line in p.stdout:
            log.write(line)
            log.flush()
            if capture:
                lines.append(line)
        code = p.wait()
    if code:
        raise RuntimeError(f"{log_name} exited {code}; see {EVIDENCE / (log_name+'.log')}")
    print(json.dumps({"completed": log_name}), flush=True)
    return "".join(lines)


def save_manifest(data):
    data["updated_utc"] = datetime.now(timezone.utc).isoformat()
    for path in (ROOT / "manifest.json", EVIDENCE / "preparation.json"):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def manifest():
    p = ROOT / "manifest.json"
    return json.loads(p.read_text()) if p.exists() else {
        "schema": "rimqud.3d-benchmark-preparation.v1", "root": str(ROOT),
        "authority": "docs/3d-model-benchmark.md", "model_runs_started": 0,
        "servers_started": 0, "launch_authorized": False,
        "limits": {"ram_bytes": 10_000_000_000, "dedicated_vram_bytes": 10_000_000_000,
                   "ram_scope": "job-wide private commitment plus sampled tree working sets",
                   "vram_scope": "sampled process-tree dedicated bytes; not instantaneous hard quota"},
        "candidates": {}, "blockers": [],
    }


def stage():
    data = manifest()
    ROOT.mkdir(parents=True, exist_ok=True)
    inputs = ROOT / "inputs"
    inputs.mkdir(exist_ok=True)
    data["inputs"] = {}
    for direction in ("south", "east", "north"):
        src, dst = SOURCE / f"body-{direction}.png", inputs / f"body-{direction}.png"
        if dst.exists() and digest(dst) != digest(src):
            raise RuntimeError(f"Input drift: {dst}; refusing overwrite")
        if not dst.exists():
            shutil.copyfile(src, dst)
        data["inputs"][direction] = {"source": str(src), "path": str(dst), "sha256": digest(dst),
                                      "role": "different_local_variant_not_exact_ground_truth"}
    binding_path = EVIDENCE/'input-binding.json'
    if binding_path.exists():
        data['benchmark_input'] = json.loads(binding_path.read_text())
        data['input_identity'] = 'Exact Meshy front upload; local body copies are a different variant'
    else:
        data['input_identity'] = 'Unconfirmed: no candidate may use the different local body variant as the exact Meshy input'
    for key, (slug, branch, model) in CANDIDATES.items():
        src = ROOT / "sources" / key
        if not src.exists():
            run(["git", "clone", "--depth", "1", "--branch", branch,
                 "https://github.com/" + slug + ".git", src], f"clone-{key}")
        # Preserve checkouts, never reset/update them implicitly.
        revision = run(["git", "rev-parse", "HEAD"], f"revision-{key}", src, True).strip()
        state = data["candidates"].setdefault(key, {})
        state.update(source=str(src), upstream="https://github.com/"+slug, branch=branch,
                     revision=revision, model=model, inference_runs=0)
        state.setdefault("state", "SOURCES_STAGED")
        save_manifest(data)
    if not (ROOT/'control/Scripts/python.exe').exists():
        run(["uv", "venv", "--python", PYTHON, ROOT / "control"], "control-venv")
    run(["uv", "pip", "install", "--python", ROOT / "control/Scripts/python.exe",
         "huggingface-hub==0.36.0", "psutil==7.2.2", "pillow==12.0.0"], "control-dependencies")
    data["state"] = "PREPARATION_ACTIVE"
    save_manifest(data)


def dependencies(key):
    if key not in CANDIDATES:
        raise ValueError(key)
    data = manifest()
    venv = ROOT / "envs" / key
    python = venv / "Scripts/python.exe"
    if not python.exists():
        run(["uv", "venv", "--python", "3.12", venv], f"venv-{key}")
    try:
        run(["uv", "pip", "install", "--python", python,
             "torch==2.8.0", "torchvision==0.23.0", "--index-url",
             "https://download.pytorch.org/whl/cu128"], f"torch-{key}")
        # Compatible base stack; model-specific native extensions are separately
        # audited and never treated as installed just because these resolve.
        common = ["numpy==1.26.4", "pillow==12.0.0", "einops==0.8.1",
                  "omegaconf==2.3.0", "trimesh==4.10.1", "scipy==1.15.3",
                  "scikit-image==0.25.2", "imageio==2.37.2", "imageio-ffmpeg==0.6.0",
                  "opencv-python-headless==4.11.0.86", "huggingface-hub==0.36.0",
                  "safetensors==0.7.0", "tqdm==4.67.1", "psutil==7.2.2"]
        if key == "triposg":
            common += ["diffusers==0.32.2", "transformers==4.49.0", "accelerate==1.13.0",
                       "peft==0.14.0", "jaxtyping==0.2.38", "typeguard==2.13.3", "pymeshlab"]
        elif key in ("pixal3d", "trellis2-fp8", "reconviagen-v05", "hi3dgen"):
            common += ["diffusers==0.37.1", "transformers==4.57.3", "accelerate==1.13.0",
                       "easydict==1.13", "timm==1.0.22", "kornia==0.8.2", "plyfile==1.1.3",
                       "zstandard==0.25.0", "ninja", "setuptools", "wheel"]
        elif key == "spar3d":
            common += ["transformers==4.42.3", "jaxtyping==0.2.31", "loralib==0.1.2", "accelerate==1.13.0"]
        elif key == "triposr":
            common += ["transformers==4.49.0", "xatlas==0.0.11", "einops==0.8.1"]
        run(["uv", "pip", "install", "--python", python] + common, f"base-{key}")
        run(["uv", "pip", "check", "--python", python], f"pip-check-{key}")
        frozen = run(["uv", "pip", "freeze", "--python", python], f"freeze-{key}", capture=True)
        (EVIDENCE / f"{key}-packages.lock.txt").write_text(frozen, encoding="utf-8")
        state = data["candidates"][key]
        state.update(python=str(python), state="BASE_DEPENDENCIES_INSTALLED_NATIVE_AUDIT_PENDING")
    except Exception as error:
        data["candidates"][key].update(state="DEPENDENCY_SETUP_FAILED", error=str(error))
        save_manifest(data)
        raise
    save_manifest(data)


def download(key):
    # Network download only. No AutoModel/from_pretrained or remote code.
    from huggingface_hub import HfApi, snapshot_download
    data = manifest()
    model = data["candidates"][key]["model"]
    if not model:
        raise RuntimeError("This candidate has composite dependencies; inspect its pinned pipeline first")
    api = HfApi()
    info = api.model_info(model, files_metadata=True)
    target = ROOT / "weights" / key
    revision = data['candidates'][key].get('weight_download', {}).get('revision') or info.sha
    data["candidates"][key]["weight_download"] = {"model": model, "revision": revision,
                                                     "status": "DOWNLOADING"}
    save_manifest(data)
    snapshot_download(repo_id=model, revision=revision, local_dir=target,
                      cache_dir=ROOT / "cache/huggingface/hub", max_workers=2,
                      allow_patterns=["*.json", "*.safetensors", "*.txt", "*.yaml", "*.yml",
                                      "*.bin", "*.ckpt", "*.pt", "*.pth", "LICENSE*", "README*"],
                      ignore_patterns=["*scribble*", "*.mp4", "*.png"])
    files = [{"path": str(p.relative_to(target)), "bytes": p.stat().st_size, "sha256": digest(p)}
             for p in target.rglob("*") if p.is_file() and ".cache" not in p.parts]
    data["candidates"][key]["weights"] = {"model": model, "revision": revision,
                                             "path": str(target), "files": files}
    data['candidates'][key]['weight_download']['status'] = 'DOWNLOADED'
    save_manifest(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["stage", "dependencies", "download"])
    parser.add_argument("--candidate", choices=list(CANDIDATES))
    args = parser.parse_args()
    if args.action == "stage":
        stage()
    elif args.action == "dependencies":
        dependencies(args.candidate)
    else:
        download(args.candidate)
