"""Import/ABI inspection only, with GPU devices hidden; never imports a pipeline."""
import importlib
import importlib.metadata
import json
import os
from pathlib import Path
import sys


def inspect(candidate, output):
    os.environ["CUDA_VISIBLE_DEVICES"] = ""
    modules = {
        "triposg": ["torch", "diffusers", "transformers", "diso"],
        "triposr": ["torch", "transformers", "torchmcubes", "xatlas", "rembg", "moderngl"],
        "spar3d": ["torch", "transformers", "clip", "alpha_clip", "texture_baker", "uv_unwrapper", "transparent_background"],
        "pixal3d": ["torch", "spconv.pytorch", "natten", "o_voxel", "cumesh", "flex_gemm",
                    "nvdiffrast.torch", "nvdiffrec_render", "moge.model.v2", "cv2", "rembg"],
        "trellis2-fp8": ["torch", "spconv.pytorch", "o_voxel", "cumesh", "flex_gemm",
                         "nvdiffrast.torch", "nvdiffrec_render", "folder_paths", "comfy.utils"],
        "hi3dgen": ["torch", "spconv.pytorch", "diffusers", "xformers"],
        "reconviagen-v05": ["torch", "spconv.pytorch", "o_voxel", "cumesh", "flex_gemm",
                            "nvdiffrast.torch", "nvdiffrec_render"],
    }
    report = {"candidate": candidate, "python": sys.executable,
              "gpu_devices_hidden": True, "model_initialized": False, "modules": {}}
    import torch
    def defer_cuda_init():
        raise RuntimeError("CUDA initialization deferred until user resumes the benchmark")
    torch.cuda._lazy_init = defer_cuda_init
    for name in modules[candidate]:
        try:
            module = importlib.import_module(name)
            report["modules"][name] = {"imported": True, "file": getattr(module, "__file__", None),
                                       "version": str(getattr(module, '__version__', 'not_exposed'))}
        except Exception as error:
            deferred = 'CUDA initialization deferred' in str(error)
            report["modules"][name] = {"imported": False, "error": str(error),
                                       "verification_deferred_until_resume": deferred}
    import torch
    report["torch"] = {"version": torch.__version__, "cuda_build": torch.version.cuda,
                       "cuda_initialized": torch.cuda.is_initialized()}
    report["all_imports_passed"] = all(v["imported"] for v in report["modules"].values())
    report['installed_distributions'] = {dist.metadata['Name']: dist.version
                                         for dist in importlib.metadata.distributions()}
    Path(output).write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report))


if __name__ == "__main__":
    inspect(sys.argv[1], sys.argv[2])
