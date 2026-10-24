"""Build required native dependencies using a project-local CUDA SDK only."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import urllib.request
import zipfile
import hashlib
import prepare as p


def execute(argv, name, env=None, cwd=None):
    print(json.dumps({"operation": name, "argv": list(map(str, argv))}), flush=True)
    with (p.EVIDENCE / f"{name}.log").open("w", encoding="utf-8") as log:
        process = subprocess.Popen(list(map(str, argv)), env=env or p.environment(), cwd=cwd,
                                   stdout=log, stderr=subprocess.STDOUT)
        code = process.wait()
    if code:
        raise RuntimeError(f"{name} exited {code}; inspect its log")
    print(json.dumps({"completed": name}), flush=True)


def add_nvcc_tools(sdk):
    # NVIDIA's pip NVCC wheel contains ptxas/headers but not the nvcc driver.
    # The matching official conda binary package supplies the missing tools.
    provenance = []
    for package_name, subdir in (("cuda-nvvm-tools", "win-64"), ("cuda-nvcc-dev_win-64", "noarch")):
        url = "https://api.anaconda.org/package/nvidia/" + package_name
        with urllib.request.urlopen(url) as response:
            metadata = json.load(response)
        filename = package_name + "-12.8.93-0.conda"
        package = next(f for f in metadata["files"] if f["basename"] == subdir + "/" + filename)
        archive = p.ROOT / "cuda-packages" / filename
        if not archive.exists():
            print(json.dumps({"downloading_compiler_package": filename, "bytes": package['size']}), flush=True)
            urllib.request.urlretrieve("https:" + package["download_url"], archive)
        checksum = hashlib.md5(archive.read_bytes()).hexdigest()
        if checksum != package["md5"]:
            raise RuntimeError("NVIDIA compiler package checksum mismatch")
        staging = p.ROOT / "cuda-packages" / (package_name + "-extracted")
        if not (staging / "info").exists():
            staging.mkdir(exist_ok=True)
            with zipfile.ZipFile(archive) as z:
                member = next(n for n in z.namelist() if n.startswith("pkg-") and n.endswith(".tar.zst"))
                from compression import zstd  # host Python 3.14
                import io
                raw = zstd.decompress(z.read(member))
                with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
                    tar.extractall(staging, filter="data")
        prefix = staging / "Library" if (staging / "Library").exists() else staging
        for name in ("bin", "include", "lib", "nvvm"):
            if (prefix / name).exists():
                shutil.copytree(prefix / name, sdk / name, dirs_exist_ok=True)
        provenance.append({"source": url, "package": package["basename"], "sha256": p.digest(archive),
                           "md5_verified": checksum, "target": str(sdk)})
    (p.EVIDENCE / "nvcc-binary-provenance.json").write_text(json.dumps(provenance, indent=2), encoding="utf-8")


def add_sdk_development_files(sdk):
    """Official CUDA 12.8 import libraries and headers required by Torch headers."""
    records = []
    for package_name in ('cuda-cudart-dev_win-64', 'cuda-cudart-static_win-64',
                         'cuda-crt-dev_win-64', 'cuda-crt-tools', 'cuda-nvvm-dev_win-64',
                         'libcusparse-dev', 'libcublas-dev', 'libcusolver-dev'):
        with urllib.request.urlopen('https://api.anaconda.org/package/nvidia/'+package_name) as response:
            metadata = json.load(response)
        candidates = [f for f in metadata['files'] if f['basename'].endswith('.conda') and
                      f['basename'].startswith(('win-64/', 'noarch/')) and
                      (f['version'] == ('12.8.90' if package_name.startswith('cuda-cudart') else '12.8.93')
                       if package_name.startswith('cuda-') else
                       any('cuda-version' in d and '12.8' in d for d in f.get('attrs', {}).get('depends', [])))]
        if not candidates:
            raise RuntimeError('No official CUDA 12.8 development package found: '+package_name)
        package = max(candidates, key=lambda f: f.get('attrs', {}).get('timestamp', 0))
        filename = package['basename'].split('/')[-1]
        archive = p.ROOT / 'cuda-packages' / filename
        if not archive.exists():
            print(json.dumps({'downloading_sdk_development': filename, 'bytes': package['size']}), flush=True)
            urllib.request.urlretrieve('https:'+package['download_url'], archive)
        if hashlib.md5(archive.read_bytes()).hexdigest() != package['md5']:
            raise RuntimeError('CUDA development package checksum mismatch')
        staging = p.ROOT / 'cuda-packages' / (filename+'.extracted')
        if not staging.exists():
            from compression import zstd
            import io
            staging.mkdir()
            with zipfile.ZipFile(archive) as z:
                member = next(n for n in z.namelist() if n.startswith('pkg-') and n.endswith('.tar.zst'))
                with tarfile.open(fileobj=io.BytesIO(zstd.decompress(z.read(member)))) as tar:
                    tar.extractall(staging, filter='data')
        prefix = staging/'Library' if (staging/'Library').exists() else staging
        for name in ('include', 'lib', 'bin'):
            if (prefix/name).exists():
                shutil.copytree(prefix/name, sdk/name, dirs_exist_ok=True)
        # PyTorch's Windows CUDAExtension explicitly expects lib/x64, whereas
        # conda import libraries can be stored in Library/lib directly.
        (sdk/'lib/x64').mkdir(parents=True, exist_ok=True)
        for lib in staging.rglob('*.lib'):
            shutil.copyfile(lib, sdk/'lib/x64'/lib.name)
        records.append({'package': package['basename'], 'sha256': p.digest(archive)})
    (p.EVIDENCE/'cuda-development-provenance.json').write_text(json.dumps(records, indent=2), encoding='utf-8')


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build-only', action='store_true')
    parser.add_argument('--only', choices=('triposg', 'triposr', 'spar3d'))
    args = parser.parse_args()
    failures = {}
    for key in (() if args.build_only or args.only else
                ("pixal3d", "trellis2-fp8", "reconviagen-v05", "hi3dgen")):
        python = p.ROOT / "envs" / key / "Scripts/python.exe"
        try:
            execute(["uv", "pip", "install", "--python", python, "spconv-cu126==2.3.8",
                     "igraph==1.0.0", "networkx==3.6.1"], f"support-fixed-{key}")
            execute(["uv", "pip", "install", "--python", python,
                     "https://github.com/LDYang694/Storages/releases/download/20260430/utils3d-0.0.2-py3-none-any.whl"],
                    f"utils3d-official-{key}")
        except Exception as error:
            failures[key] = str(error)
    # The host's CUDA 13.x compiler does not match Torch's CUDA 12.8 build.
    # Install NVIDIA's exact matching redistributable wheels without changing
    # system CUDA, PATH or another application's environment.
    packages = p.ROOT / "cuda-packages"
    if not (packages / "nvidia/cuda_nvcc/bin/ptxas.exe").exists():
        execute(["uv", "pip", "install", "--target", packages,
                 "nvidia-cuda-nvcc-cu12==12.8.93", "nvidia-cuda-runtime-cu12==12.8.90",
                 "nvidia-cuda-cccl-cu12==12.8.90"], "cuda-sdk-packages")
    sdk = p.ROOT / "cuda-12.8"
    for component in ("cuda_nvcc", "cuda_runtime", "cuda_cccl"):
        source = packages / "nvidia" / component
        if not source.is_dir():
            raise RuntimeError(f"Missing NVIDIA package tree {source}")
        for name in ("bin", "include", "lib", "nvvm"):
            if (source / name).exists():
                shutil.copytree(source / name, sdk / name, dirs_exist_ok=True)
    nvcc = sdk / "bin/nvcc.exe"
    if not nvcc.exists():
        add_nvcc_tools(sdk)
    if not nvcc.exists():
        raise RuntimeError("The NVIDIA compiler tools do not contain nvcc.exe")
    execute([nvcc, "--version"], "cuda-sdk-version")
    if not all((sdk / part).exists() for part in
               ('lib/x64/cudart.lib', 'lib/x64/cudart_static.lib', 'include/cusparse.h', 'bin/crt/link.stub')):
        add_sdk_development_files(sdk)
    # nvcc.profile advertises this architecture include directory. Its absence
    # is tolerated by nvcc but rejected by CMake's imported Torch target.
    (sdk / 'include/targets/x64').mkdir(parents=True, exist_ok=True)
    command = Path(__file__).with_name("build-environment.cmd")
    captured = subprocess.check_output(["cmd", "/d", "/c", str(command)], env=p.environment(), text=True)
    env = p.environment()
    for line in captured.splitlines():
        if "=" in line and not line.startswith("="):
            name, value = line.split("=", 1)
            env[name.upper()] = value
    env.update(CUDA_HOME=str(sdk), CUDA_PATH=str(sdk), CUDAToolkit_ROOT=str(sdk),
               PATH=str(sdk / "bin") + os.pathsep + env["PATH"],
               TORCH_CUDA_ARCH_LIST="8.9", MAX_JOBS="2", CMAKE_BUILD_PARALLEL_LEVEL="2",
               USE_CUDA="1", USE_NATIVE_ARCH="0", DISTUTILS_USE_SDK="1",
               PYTHONDONTWRITEBYTECODE="1")
    for key in ((args.only,) if args.only else ("triposg", "triposr", "spar3d")):
        python = p.ROOT / "envs" / key / "Scripts/python.exe"
        try:
            execute(["uv", "pip", "install", "--python", python,
                     "ninja", "setuptools==78.1.0", "wheel==0.45.1" if key == 'spar3d' else 'wheel',
                     "cmake==3.31.6", "pybind11",
                     "scikit-build-core>=1.0"],
                    f"build-tools-{key}", env)
            if key == "triposg":
                execute(["uv", "pip", "install", "--python", python,
                         "--no-build-isolation", "diso==0.1.4"], "build-diso", env)
            elif key == "triposr":
                source = p.ROOT / "sources/torchmcubes"
                if not source.exists():
                    execute(["git", "clone", "--depth", "1", "https://github.com/tatsy/torchmcubes.git", source],
                            "clone-torchmcubes", env)
                mesh_env = env.copy()
                mesh_env.update(CMAKE_GENERATOR='Ninja',
                                SKBUILD_BUILD_DIR=str(p.SCRATCH/'torchmcubes-ninja'),
                                CMAKE_ARGS=f'-DCMAKE_CUDA_COMPILER={nvcc.as_posix()} -DCUDAToolkit_ROOT={sdk.as_posix()} -DCMAKE_CUDA_ARCHITECTURES=89 -DCMAKE_CXX_FLAGS=/Zc:preprocessor -DCMAKE_CUDA_FLAGS=-Xcompiler=/Zc:preprocessor')
                execute(["uv", "pip", "install", "--python", python,
                         "--no-build-isolation", source], "build-torchmcubes", mesh_env)
            else:
                for part in ("texture_baker", "uv_unwrapper"):
                    execute(["uv", "pip", "install", "--python", python,
                             "--no-build-isolation", p.ROOT / "sources/spar3d" / part],
                            "build-" + part, env, p.ROOT / "sources/spar3d")
        except Exception as error:
            failures[key] = str(error)
    result_path = p.EVIDENCE / "native-setup-result.json"
    if args.only and result_path.exists():
        previous = json.loads(result_path.read_text()).get('failures', {})
        previous.pop(args.only, None)
        previous.update(failures)
        failures = previous
    result_path.write_text(json.dumps({
        "failures": failures, "cuda_sdk": str(sdk), "models_initialized": 0}, indent=2), encoding="utf-8")
    print(json.dumps({"native_setup_failures": failures}), flush=True)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
