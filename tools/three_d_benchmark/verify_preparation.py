"""Verify the delivered paused setup and applicable inspected evidence, no models."""
import hashlib
import json
from pathlib import Path
import subprocess

REPO = Path(__file__).resolve().parents[2]
ROOT = Path('D:/Tools/RimQud/3d-benchmark-v1')
EVIDENCE = REPO/'evidence/limbless-pilot-v1/3d-benchmark-setup-v1'


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def main():
    data = json.loads((ROOT/'manifest.json').read_text())
    assert digest(ROOT/'manifest.json') == digest(EVIDENCE/'preparation.json')
    assert data['launch_authorized'] is False
    assert data['model_runs_started'] == data['servers_started'] == 0
    assert len(data['candidates']) == 7
    assert data['limits']['ram_bytes'] == data['limits']['dedicated_vram_bytes'] == 10_000_000_000
    assert data['remaining'] and all(item['type'] == 'external' for item in data['remaining'])
    binding = data['benchmark_input']
    assert len(binding['sha256']) == 64 and digest(binding['benchmark_front']) == binding['sha256']
    candidates = {}
    for key, candidate in data['candidates'].items():
        revision = subprocess.check_output(['git', '-C', candidate['source'], 'rev-parse', 'HEAD'], text=True).strip()
        assert revision == candidate['revision']
        dirty = subprocess.check_output(['git', '-C', candidate['source'], 'status', '--porcelain',
                                         '--untracked-files=no'], text=True)
        # Some upstream Hi3DGen example PNGs are raw blobs under an LFS rule;
        # git status compares the clean-filter pointer against the raw blob.
        # Require actual byte equality to HEAD rather than ignoring dirty paths.
        raw_verified = []
        if dirty:
            changed = subprocess.check_output(['git', '-C', candidate['source'], 'diff', '--name-only', '-z'], text=True)
            for name in filter(None, changed.split('\0')):
                actual = subprocess.check_output(['git', '-C', candidate['source'], 'hash-object',
                                                   '--no-filters', name], text=True).strip()
                expected = subprocess.check_output(['git', '-C', candidate['source'], 'rev-parse',
                                                     'HEAD:'+name], text=True).strip()
                assert actual == expected, f'Actual pinned source bytes modified: {key}/{name}'
                raw_verified.append(name)
            assert raw_verified, f'Unexplained index or source difference: {key}'
        report = json.loads(Path(candidate['import_audit']).read_text())
        assert not report['torch']['cuda_initialized'] and not report['model_initialized']
        assert all(value['imported'] or value.get('verification_deferred_until_resume')
                   for value in report['modules'].values())
        assert 'All installed packages are compatible' in (EVIDENCE/f'final-pip-check-{key}.log').read_text()
        assert (EVIDENCE/f'{key}-packages.lock.txt').stat().st_size > 0
        assert Path(candidate['python']).exists() and candidate['inference_runs'] == 0
        candidates[key] = {'source_revision': revision, 'package_check': 'passed',
                           'cpu_imports_verified_or_gpu_init_explicitly_deferred': True,
                           'filter_status_differences_verified_as_identical_raw_blobs': raw_verified}
    audit = json.loads((EVIDENCE/'measurement-audit-v2/audit.json').read_text())
    checks = ('pid_scoping_and_descendant_sum', 'native_descendant_membership_and_completion',
              'hard_commit_limit_denies_allocation', 'omitted_gpu_provider_refuses_launch',
              'missing_gpu_provider_refuses_launch', 'simulated_gpu_breach_stops_owned_tree_only')
    assert all(audit[name] is True for name in checks)
    for name, expected in audit['implementation_sha256'].items():
        assert digest(Path(__file__).with_name(name)) == expected
    cleanup = json.loads((EVIDENCE/'cleanup.json').read_text())
    assert all(item['state'] == 'applied' and not item.get('errors') for item in cleanup.values())
    assert not Path('D:/Temp/rimqud-3d-benchmark-setup-20261024').exists()
    assert not (ROOT/'sources/moge/build').exists()
    # Parse every maintained script without creating bytecode or running it.
    scripts = list(Path(__file__).parent.glob('*.py'))
    for script in scripts:
        compile(script.read_text(encoding='utf-8'), str(script), 'exec')
    result = {'delivery': '3d-benchmark-setup-v1', 'state': data['state'],
              'candidates': candidates, 'monitor_synthetic_audit_passed': True,
              'source_image_sha256': binding['sha256'], 'remaining': data['remaining'],
              'model_runs_started': 0, 'servers_started': 0, 'launch_authorized': False,
              'cleanup_verified': True, 'scripts_parse': True,
              'limits': data['limits'],
              'verification_boundary': 'Installed preparation and synthetic supervision only; no generation, GPU kernel or quality pass'}
    (EVIDENCE/'verification.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps({'verified': result['delivery'], 'model_runs_started': 0,
                      'remaining_internal_blockers': 0, 'access_blocker_entries': len(data['remaining'])}))


if __name__ == '__main__':
    main()
