"""CPU-only native dependency inspection. Does not import candidate pipelines."""
import json
import os
from pathlib import Path
import subprocess
import prepare as p


def main():
    reports = {}
    for key in p.CANDIDATES:
        env = p.environment()
        env['PYTHONPATH'] = str(p.ROOT / 'sources/comfyui')
        python = p.ROOT / 'envs' / key / 'Scripts/python.exe'
        output = p.EVIDENCE / f'{key}-import-audit.json'
        with (p.EVIDENCE / f'import-audit-{key}.log').open('w', encoding='utf-8') as log:
            code = subprocess.call([str(python), '-B', str(Path(__file__).with_name('inspect_environment.py')),
                                    key, str(output)], env=env, stdout=log, stderr=subprocess.STDOUT)
        if code:
            reports[key] = {'audit_process_exit': code, 'log': str(log.name)}
        else:
            report = json.loads(output.read_text())
            reports[key] = {name: value for name, value in report['modules'].items() if not value['imported']}
        print(json.dumps({'candidate': key, 'unverified_imports': reports[key]}), flush=True)
    (p.EVIDENCE / 'environment-audit-summary.json').write_text(json.dumps(reports, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
