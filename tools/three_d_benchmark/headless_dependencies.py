"""Install the image preparation/export dependencies used by headless paths."""
import json
import prepare as p


PACKAGES = {
    'triposr': ['rembg[cpu]', 'moderngl==5.10.0'],
    'spar3d': ['transparent-background==1.3.3', 'flet==0.23.2', 'wheel==0.45.1'],
    'pixal3d': ['rembg[cpu]', 'open3d'],
    'trellis2-fp8': ['rembg[cpu]', 'open3d', 'comfy-aimdo==0.6.0', 'comfy-kitchen==0.2.40',
                     'meshlib==3.1.4.297', 'meshlib-core==3.1.4.297'],
    'hi3dgen': ['rembg[cpu]', 'open3d', 'jaxtyping==0.2.38'],
    'reconviagen-v05': ['rembg[cpu]', 'open3d', 'pyvista', 'pymeshfix', 'rtree', 'fast-simplification',
                       'xatlas==0.0.11', 'igraph==1.0.0', 'lpips==0.1.4'],
}


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--only', choices=list(PACKAGES))
    args = parser.parse_args()
    failures = {}
    for key, packages in PACKAGES.items():
        if args.only and key != args.only:
            continue
        try:
            p.run(['uv', 'pip', 'install', '--python', p.ROOT/'envs'/key/'Scripts/python.exe',
                   'torch==2.8.0', 'numpy==1.26.4', 'opencv-python-headless==4.11.0.86'] + packages,
                  'headless-' + key)
        except Exception as error:
            failures[key] = str(error)
    result_path = p.EVIDENCE/'headless-result.json'
    if args.only and result_path.exists():
        previous = json.loads(result_path.read_text()).get('failures', {})
        previous.pop(args.only, None)
        previous.update(failures)
        failures = previous
    result_path.write_text(json.dumps({'failures': failures,
        'model_initializations': 0}, indent=2), encoding='utf-8')
    print(json.dumps({'headless_dependency_failures': failures}), flush=True)
    return 1 if failures else 0


if __name__ == '__main__':
    raise SystemExit(main())
