"""Sequential resumable checkpoint downloads, using native Xet; no model code."""
import json
import os
from pathlib import Path
import prepare as p


def main():
    os.environ.update(p.environment())
    failures = {}
    for key in ("triposg", "triposr", "pixal3d", "trellis2-fp8", "spar3d", "hi3dgen"):
        try:
            p.download(key)
        except Exception as error:
            failures[key] = str(error)
            print(json.dumps({"candidate": key, "download_error": str(error)}), flush=True)
    data = p.manifest()
    data["weight_download_failures"] = failures
    data["launch_authorized"] = False
    data["model_runs_started"] = 0
    p.save_manifest(data)
    print(json.dumps({"weight_download_failures": failures, "model_runs_started": 0}), flush=True)


if __name__ == "__main__":
    main()
