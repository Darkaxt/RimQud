"""Reconcile actual preparation; never launches inference or a UI."""
import json
from pathlib import Path
import prepare as p

GATES = {
    'spar3d': ['stabilityai/stable-point-aware-3d'],
    'pixal3d': ['facebook/dinov3-vitl16-pretrain-lvd1689m', 'briaai/RMBG-2.0'],
    'trellis2-fp8': ['facebook/dinov3-vitl16-pretrain-lvd1689m'],
    'reconviagen-v05': ['facebook/dinov3-vitl16-pretrain-lvd1689m'],
}


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--candidate', action='append', choices=list(p.CANDIDATES))
    args = parser.parse_args()
    selected = args.candidate or list(p.CANDIDATES)
    data = p.manifest()
    assert data['model_runs_started'] == 0 and data['servers_started'] == 0
    assert data['launch_authorized'] is False
    binding = json.loads((p.EVIDENCE / "input-binding.json").read_text())
    assert p.digest(binding["benchmark_front"]) == binding["sha256"]
    data["benchmark_input"] = binding
    data['input_identity'] = 'Exact Meshy front upload; local body copies are a different variant'
    for value in data.get('inputs', {}).values():
        value['role'] = 'different_local_variant_not_exact_ground_truth'
    data['remaining'] = [item for item in data.get('remaining', [])
                         if args.candidate and item.get('candidate') not in selected]
    assets = json.loads((p.EVIDENCE/'asset-downloads.json').read_text())
    access = json.loads((p.EVIDENCE/'weight-access.json').read_text())
    for key in selected:
        state = data['candidates'][key]
        revision = p.run(['git', 'rev-parse', 'HEAD'], 'final-revision-'+key,
                         Path(state['source']), True).strip()
        assert revision == state['revision'], f'Source revision changed: {key}'
        python = p.ROOT / "envs" / key / "Scripts/python.exe"
        output = p.EVIDENCE / f"{key}-import-audit.json"
        env = p.environment()
        env['PYTHONPATH'] = str(p.ROOT/'sources/comfyui')
        try:
            p.run([python, "-B", Path(__file__).with_name("inspect_environment.py"), key, output],
                  f"import-audit-{key}", env=env)
            report = json.loads(output.read_text())
            assert not report['torch']['cuda_initialized']
            missing = {name: v["error"] for name, v in report["modules"].items()
                       if not v["imported"] and not v.get('verification_deferred_until_resume')}
            deferred = {name: v['error'] for name, v in report['modules'].items()
                        if v.get('verification_deferred_until_resume')}
            state.update(import_audit=str(output), missing_native_dependencies=missing,
                         gpu_import_verification_deferred_until_resume=deferred,
                         state='DEPENDENCIES_PENDING' if missing else 'PREPARED_GPU_IMPORT_CHECKS_DEFERRED')
            if missing:
                data["remaining"].append({"candidate": key, "criterion": "B02", "type": "internal", "reason": missing})
            p.run(['uv', 'pip', 'check', '--python', python], 'final-pip-check-'+key)
            state['package_check'] = 'PASSED'
        except Exception as error:
            state['state'] = 'DEPENDENCY_AUDIT_FAILED'
            state['package_check'] = 'FAILED_OR_NOT_REACHED'
            data["remaining"].append({"candidate": key, "criterion": "B02", "type": "internal", "reason": str(error)})
        for repo in GATES.get(key, []):
            if not access.get(repo, {}).get('checkpoint_head_access'):
                data['remaining'].append({'candidate': key, 'criterion': 'B02', 'type': 'external',
                    'reason': 'Required official checkpoint is access-gated: '+repo,
                    'resolution': 'Authenticated access after the user accepts the terms themselves',
                    'dependent_work': 'Candidate initialization and comparison remain unverified'})
        if key == 'reconviagen-v05':
            required = ('recon-vggt', 'vggt-object', 'trellis2-base')
            state['composite_weights'] = {name: assets.get(name) for name in required}
            if not all(assets.get(name, {}).get('state') == 'DOWNLOADED' for name in required):
                data['remaining'].append({'candidate': key, 'criterion': 'B02', 'type': 'internal',
                                          'reason': 'Composite checkpoint transfer incomplete'})
        elif key != 'spar3d':
            weights = state.get('weights', {})
            assert weights.get('files'), 'Core checkpoint transfer incomplete: '+key
            for record in weights['files']:
                assert p.digest(Path(weights['path'])/record['path']) == record['sha256']
            state['weight_download']['status'] = 'DOWNLOADED_HASH_VERIFIED'
        frozen = p.run(["uv", "pip", "freeze", "--python", python], f"final-freeze-{key}", capture=True)
        (p.EVIDENCE / f"{key}-packages.lock.txt").write_text(frozen, encoding="utf-8")
    for name, record in assets.items():
        for file in record.get('files', []):
            assert p.digest(Path(record['target'])/file['path']) == file['sha256']
        if record.get('state') == 'DOWNLOAD_BLOCKED':
            data['remaining'].append({'asset': name, 'criterion': 'B02', 'type': 'external', 'reason': record})
    for name in ('native-setup-result', 'supplement-result', 'headless-result', 'asset-completion-result'):
        result = json.loads((p.EVIDENCE/(name+'.json')).read_text())
        if result.get('failures'):
            data['remaining'].append({'criterion': 'B02', 'type': 'internal', 'reason': result['failures']})
    if 'setup_failures' in data:
        data['historical_setup_failures'] = data.pop('setup_failures')
    audit = p.EVIDENCE/'measurement-audit-v2/audit.json'
    proof = json.loads(audit.read_text())
    for name, sha256 in proof['implementation_sha256'].items():
        assert sha256 == p.digest(Path(__file__).with_name(name))
    data["state"] = "PAUSED_PREPARATION_WITH_BLOCKERS" if data["remaining"] else "PREPARED_PAUSED_BEFORE_MODELS"
    data["measurement_audit"] = str(audit)
    data['auxiliary_assets'] = str(p.EVIDENCE/'asset-downloads.json')
    for item in data['remaining']:
        item.setdefault('resolution', 'Resolve the recorded dependency or transfer error and verify the affected candidate')
        item.setdefault('dependent_work', 'Candidate initialization and comparison cannot be accepted')
    p.save_manifest(data)
    print(json.dumps({"state": data["state"], "remaining": data["remaining"],
                      "setup_failures": data.get("setup_failures"), "model_runs_started": 0}))


if __name__ == "__main__":
    main()
