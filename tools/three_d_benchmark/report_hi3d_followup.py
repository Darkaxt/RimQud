"""Verify the complete Hi3D refinement experiment and preserve failed higher-tier coverage."""
import json
from pathlib import Path
from hi3d_trial import EVIDENCE, sha, save


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def paths(items):
    return {Path(item).resolve() for item in items}


def main():
    manifest = read(EVIDENCE / 'manifest.json')
    fixtures = []
    for body in ('human', 'sheeptaur', 'dromad'):
        attempt = manifest['attempts'][f'{body}/windows512-v2']
        assert attempt['state'] == 'EXPORTED'
        artifact = Path(attempt['path']) / 'artifact'
        binding = read(artifact / 'input-binding.json')
        worker = read(artifact / 'worker.json')
        proof = read(artifact / 'proof/proof.json')
        review_path = EVIDENCE / f'review-{body}-windows512-v2.json'
        review = read(review_path)
        before = read(binding['coarse_review'])
        digest = sha(artifact / 'mesh.glb')
        assert digest == proof['mesh_sha256'] == review['mesh_sha256']
        assert worker['complete_candidate'] and worker['resolution'] == 512 and worker['seed'] == 42
        assert worker['geometry_only'] and proof['geometry_only']
        assert (artifact / 'inspection.blend').is_file()
        assert len(proof['renders']) == 8 and all(Path(p).is_file() for p in proof['renders'])
        assert paths(proof['renders']) == paths(review['inspected']['geometry_only_renders'])
        assert sha(binding['coarse_mesh']) == binding['coarse_mesh_sha256'] == review['inspected']['before_mesh_sha256']
        before_proof = read(binding['coarse_proof'])
        assert before_proof['mesh_sha256'] == binding['coarse_mesh_sha256']
        assert len(review['inspected']['before_geometry_only_renders']) == 8
        assert paths(before_proof['renders']) == paths(review['inspected']['before_geometry_only_renders'])
        assert all(Path(p).is_file() for p in before_proof['renders'])
        for item in binding['source_drawings'].values():
            assert sha(item['path']) == sha(item['source']) == item['sha256']
            assert Path(item['path']).resolve() in paths(review['inspected']['source_drawings'])
        # Hi3D conditions on one front image. Broad legacy per-drawing role labels
        # do not turn side/back evaluation references into inference inputs.
        assert binding['image']['sha256'] == binding['source_drawings']['south']['sha256']
        kernel = read(artifact / 'kernel-audit.json')
        assert max(kernel['self_attention_max_abs_errors'] + [kernel['cross_attention_max_abs_error']]) < .01
        results = []
        for phase, result in attempt['phases'].items():
            assert result == read(Path(attempt['path']) / f'measurement-{phase}/result.json')
            assert result['exit_code'] == 0 and result['all_descendants_exited']
            assert result['ram_limit_bytes'] == result['vram_limit_bytes'] == 10_000_000_000
            assert result['peak_private_sum'] < 10_000_000_000 and result['peak_sampled_dedicated_gpu'] < 10_000_000_000
            results.append(result)
        assert not review['accepted'] and not review['production_approved']
        assert not review['net_refinement_benefit']['established']
        if body == 'sheeptaur':
            legs = read(artifact / 'leg-audit/proof.json')
            assert legs['mesh_sha256'] == digest and legs['geometry_unchanged']
            assert len(legs['renders']) == 4 and all(Path(p).is_file() for p in legs['renders'])
        fixtures.append({'body': body, 'artifact': str(artifact), 'mesh_sha256': digest,
                         'review': str(review_path), 'before_score': before['scores']['total'],
                         'after_score': review['scores']['total'], 'cleanup': review['refinement_hours'],
                         'net_benefit': review['net_refinement_benefit'],
                         'private_ram_peak': max(r['peak_private_sum'] for r in results),
                         'sampled_dedicated_gpu_peak': max(r['peak_sampled_dedicated_gpu'] for r in results),
                         'duration_seconds': sum(r['duration_seconds'] for r in results)})
    # Audit every failed attempt as well; a failed allocation is not a mesh or a zero-quality score.
    failures = []
    reasons = {
        'human/windows512-v1': 'Initial FlashAttention wheel imported missing Torch DLL symbols; repaired before successful v2 tests.',
        'human/windows1024-v3': 'Second-pass FP32 LayerNorm allocation failed near native RAM commitment cap; first-pass mesh/latent preserved.',
        'human/windows1024-pass2-v4': 'Fresh second-pass process reproduced LayerNorm allocation failure under RAM cap.',
        'human/windows1024-boundednorm-v5': 'Bit-exact row-batched normalization passed the prior failure, then sparse convolution allocation failed near RAM cap.',
        'human/windows1024-vramonly-v6': 'RAM uncapped; second-pass sampling finished, VAE decoding exceeded sampled dedicated-VRAM limit.',
        'human/windows1024-decode-v7': 'Fresh VAE-only decode of the unchanged 1024 latent also exceeded sampled dedicated-VRAM limit.',
    }
    for key, attempt in manifest['attempts'].items():
        assert sha(Path(attempt['path']) / 'code/hi3d_trial.py') == attempt['worker_sha256']
        for phase, result in attempt['phases'].items():
            assert result == read(Path(attempt['path']) / f'measurement-{phase}/result.json')
            assert result['all_descendants_exited']
        if attempt['state'] != 'FAILED':
            continue
        assert not (Path(attempt['path']) / 'artifact/mesh.glb').exists()
        failures.append({'attempt': key, 'reason': reasons[key], 'phases': attempt['phases']})
    for key in ('human/windows1024-vramonly-v6', 'human/windows1024-decode-v7'):
        attempt = manifest['attempts'][key]
        assert not attempt['bounded_norm']
        for result in attempt['phases'].values():
            assert result['ram_limit_bytes'] is None and result['native_job_commit_limit_bytes'] is None
            assert result['vram_limit_bytes'] == 10_000_000_000 and result['exit_code'] == 125
            assert result['termination_reason'] == 'dedicated_vram_limit_exceeded'
    decoder = manifest['attempts']['human/windows1024-decode-v7']
    continuation = read(Path(decoder['path']) / 'artifact/decode-continuation.json')
    assert sha(continuation['path']) == continuation['latent_sha256']
    parent = manifest['attempts']['human/windows1024-vramonly-v6']
    first_pass = read(Path(parent['path']) / 'artifact/pass-continuation.json')
    assert sha(Path(first_pass['artifact']) / 'native-pass-512.glb') == first_pass['mesh_sha256']
    assert sha(Path(first_pass['artifact']) / 'native-latent-512.pt') == first_pass['latent_sha256']
    search = read(EVIDENCE / 'quantization-search.json')
    repos = search['model_repositories']
    empty_id = 'ApacheOne/Hi3Dv1.0-ConvRot_Int4_In8_mixed'
    assert [f['rfilename'] for f in repos[empty_id]['info']['siblings']] == ['.gitattributes']
    for precision in ('int8', 'int4', 'w8a8'):
        repo = repos[f'devin-lai/Hi3Dv1.0-mlx-{precision}']
        assert any(f['rfilename'].endswith('.safetensors') for f in repo['info']['siblings'])
        assert 'apple-silicon' in repo['info']['tags']
    assert 'FP32 VAE' in repos['devin-lai/Hi3Dv1.0-mlx-shared']['readme']
    quantization = {
        'checked_utc': search['checked_utc'], 'evidence': str(EVIDENCE / 'quantization-search.json'),
        'actual_quantized_releases': ['devin-lai/Hi3Dv1.0-mlx-int8', 'devin-lai/Hi3Dv1.0-mlx-int4', 'devin-lai/Hi3Dv1.0-mlx-w8a8'],
        'compatibility': 'Published runtime targets Apple silicon/macOS; not a supported Windows NVIDIA drop-in.',
        'quality_caveat': 'Author reports substantial INT4 geometry drift; INT8 reference agreement is author evidence, not our fixture validation.',
        'empty_cuda_named_repository': empty_id,
        'decision': 'No usable Windows NVIDIA quantized release verified in the bounded search. Do not download empty repos or substitute an Apple runtime.',
        'decoder_implication': 'Quantized transformers retain shared FP32 VAE. Our VAE-only failure isolates decoded-feature memory; transformer weight quantization alone does not directly address it.',
    }
    report = {'schema': 'rimqud.hi3d-followup-results.v1', 'experiment_status': 'COMPLETE',
              'scope': 'Measured refinement evaluation on all three bound TripoSG fixtures; native512 exports and human1024 resource extension',
              'source': read(EVIDENCE / 'source.json'), 'fixtures': fixtures, 'failed_attempts': failures,
              'high_resolution': {'status': 'NOT EXPORTED', 'score': None, 'saved_latent_sha256': continuation['latent_sha256'],
                                  'reason': 'Native1024 VAE-only decoding exceeds retained 10GB dedicated-VRAM limit; no1024 result or quality conclusion.'},
              'quantization_search': quantization, 'production_approved': False,
              'decision': 'Do not adopt Hi3D512 refinement: no net reduction in fitting cleanup established. TripoSG default and ReconViaGen crash fallback unchanged.',
              'measurement_limits': 'Process-tree dedicated GPU usage sampled every100ms; not a hard driver quota and may overshoot before owned termination. RAM is private committed memory, not resident RAM. Times exclude setup, rendering and failed attempts.'}
    save(EVIDENCE / 'verified-results.json', report)
    lines = ['# Hi3D v1.0 refinement — 2026-10-26', '',
             'Experiment COMPLETE: all three native512 fixtures exported and independently reviewed. No1024 mesh exported within the retained VRAM limit. No raw fitting approval or net cleanup benefit established.', '',
             '| Fixture | Prior / refined score | Prior / refined cleanup estimate | Private RAM peak | Sampled dedicated VRAM | Condition + refine |',
             '|---|---:|---|---:|---:|---:|']
    for f in fixtures:
        h = f['cleanup']
        lines.append(f"| {f['body']} | {f['before_score']} / {f['after_score']} | {h['before_review_minimum']}-{h['before_review_maximum']} h / {h['minimum']}-{h['maximum']} h | {f['private_ram_peak']/1e9:.2f} GB | {f['sampled_dedicated_gpu_peak']/1e9:.2f} GB | {f['duration_seconds']:.1f} s |")
    lines += ['', 'Scores are subjective source-similarity estimates, not approval grades. Human and Sheeptaur gained some local surface smoothing but developed cuts and flatter anatomy. Dromad gained faceting and deeper grooves. All three remain rejected as raw fitting bases; the reviewer found no net reduction in remaining artist work.', '',
              'Native Hi3D used one front reference plus the exact retained TripoSG mesh. All three drawings and eight before/eight after neutral renders were reviewed; side/back drawings were evaluation references, not joint inference inputs. The Windows Torch2.8/CUDA12.8 stack is experimental; FlashAttention kernels were built with CUDA12.4 and actual packed GPU kernels were checked against SDPA.', '',
              '## Human1024 extension', '',
              'Initial capped attempts failed in second-pass allocations near the RAM commitment ceiling. A bit-exact row-batched normalization diagnostic moved the failure to sparse convolution. After the user removed the RAM cap, native unmodified normalization completed second-pass sampling. VAE decoding then reached10.67GB sampled dedicated VRAM and was stopped by the10GB monitor (15.52GB private RAM). A fresh VAE-only process decoded the same saved latent and was also stopped at10.17GB VRAM (12.72GB private RAM). No1024 final mesh exists and no quality score is assigned. First-pass diagnostic checkpoints are not ranked conversions.', '',
              report['measurement_limits'], '', '## Quantized releases checked', '',
              '[Devin Lai](https://github.com/devin-lai/Hi3Dv1.0-mlx) published INT8, INT4 and experimental W8A8 transformer variants for Apple silicon/macOS. Actual checkpoint files and primary cards were checked; the author warns of substantial INT4 quality drift. Their shared VAE remains FP32. These are not supported NVIDIA Windows replacements.', '',
              '[ApacheOne/Hi3Dv1.0-ConvRot_Int4_In8_mixed](https://huggingface.co/ApacheOne/Hi3Dv1.0-ConvRot_Int4_In8_mixed) exists but contains only.gitattributes: no checkpoint/runtime. [T8star](https://huggingface.co/t8star/Hi3d-Comfy) redistributes original Hi3D core weights; its optional quantized texture models are different components. No usable Windows NVIDIA quantized Hi3D release was verified in this bounded public search.', '',
              'The VAE-only failure means quantizing transformer weights alone does not directly fix this decode peak. No unsupported Apple runtime, new quantizer, higher VRAM cap or unreviewed model substitution was introduced.', '',
              '## Artifacts and reviews', '']
    for f in fixtures:
        lines.append(f"- {f['body']}: [review](<{f['review']}>) · [GLB](<{Path(f['artifact']) / 'mesh.glb'}>) · [eight neutral views](<{Path(f['artifact']) / 'proof/proof.json'}>); SHA256 `{f['mesh_sha256']}`")
    lines += ['', report['decision'], '', 'Parent authoring Stage1 remains ACTIVE; no garment/game stage was started. All measured native descendants exited. Full failure/telemetry records, source/weight pins and quantization-search metadata are preserved in this folder and bound D: artifacts.', '']
    (EVIDENCE / 'REPORT.md').write_text('\n'.join(lines), encoding='utf-8')
    manifest['status'] = 'COMPLETE'
    manifest['completion'] = {'report': str(EVIDENCE / 'REPORT.md'), 'verified_results': str(EVIDENCE / 'verified-results.json'),
                              'native512_reviewed_fixtures': 3, 'native1024_exported': False, 'production_approved': False}
    save(EVIDENCE / 'manifest.json', manifest)
    print(json.dumps({'status': 'COMPLETE', 'fixtures': [{'body': f['body'], 'before': f['before_score'], 'after': f['after_score']} for f in fixtures],
                      'native1024_exported': False, 'quantized_windows_candidate_verified': False, 'report': str(EVIDENCE / 'REPORT.md')}))


if __name__ == '__main__':
    main()
