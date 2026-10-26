# Hi3D v1.0 refinement — 2026-10-26

Experiment COMPLETE: all three native512 fixtures exported and independently reviewed. No1024 mesh exported within the retained VRAM limit. No raw fitting approval or net cleanup benefit established.

| Fixture | Prior / refined score | Prior / refined cleanup estimate | Private RAM peak | Sampled dedicated VRAM | Condition + refine |
|---|---:|---|---:|---:|---:|
| human | 79 / 72 | 2-5 h / 3-6 h | 9.13 GB | 5.49 GB | 166.1 s |
| sheeptaur | 79 / 74 | 2-5 h / 3-6 h | 9.52 GB | 5.85 GB | 123.7 s |
| dromad | 72 / 58 | 3-6 h / 5-9 h | 8.83 GB | 5.16 GB | 101.4 s |

Scores are subjective source-similarity estimates, not approval grades. Human and Sheeptaur gained some local surface smoothing but developed cuts and flatter anatomy. Dromad gained faceting and deeper grooves. All three remain rejected as raw fitting bases; the reviewer found no net reduction in remaining artist work.

Native Hi3D used one front reference plus the exact retained TripoSG mesh. All three drawings and eight before/eight after neutral renders were reviewed; side/back drawings were evaluation references, not joint inference inputs. The Windows Torch2.8/CUDA12.8 stack is experimental; FlashAttention kernels were built with CUDA12.4 and actual packed GPU kernels were checked against SDPA.

## Human1024 extension

Initial capped attempts failed in second-pass allocations near the RAM commitment ceiling. A bit-exact row-batched normalization diagnostic moved the failure to sparse convolution. After the user removed the RAM cap, native unmodified normalization completed second-pass sampling. VAE decoding then reached10.67GB sampled dedicated VRAM and was stopped by the10GB monitor (15.52GB private RAM). A fresh VAE-only process decoded the same saved latent and was also stopped at10.17GB VRAM (12.72GB private RAM). No1024 final mesh exists and no quality score is assigned. First-pass diagnostic checkpoints are not ranked conversions.

Process-tree dedicated GPU usage sampled every100ms; not a hard driver quota and may overshoot before owned termination. RAM is private committed memory, not resident RAM. Times exclude setup, rendering and failed attempts.

## Quantized releases checked

[Devin Lai](https://github.com/devin-lai/Hi3Dv1.0-mlx) published INT8, INT4 and experimental W8A8 transformer variants for Apple silicon/macOS. Actual checkpoint files and primary cards were checked; the author warns of substantial INT4 quality drift. Their shared VAE remains FP32. These are not supported NVIDIA Windows replacements.

[ApacheOne/Hi3Dv1.0-ConvRot_Int4_In8_mixed](https://huggingface.co/ApacheOne/Hi3Dv1.0-ConvRot_Int4_In8_mixed) exists but contains only.gitattributes: no checkpoint/runtime. [T8star](https://huggingface.co/t8star/Hi3d-Comfy) redistributes original Hi3D core weights; its optional quantized texture models are different components. No usable Windows NVIDIA quantized Hi3D release was verified in this bounded public search.

The VAE-only failure means quantizing transformer weights alone does not directly fix this decode peak. No unsupported Apple runtime, new quantizer, higher VRAM cap or unreviewed model substitution was introduced.

## Artifacts and reviews

- human: [review](<C:\Users\darka\Documents\Projects\RimQud\evidence\limbless-pilot-v1\hi3d-v1-followup\review-human-windows512-v2.json>) · [GLB](<D:\Tools\RimQud\3d-benchmark-v1\refinement-20261026\human\hi3d-v1\windows512-v2\artifact\mesh.glb>) · [eight neutral views](<D:\Tools\RimQud\3d-benchmark-v1\refinement-20261026\human\hi3d-v1\windows512-v2\artifact\proof\proof.json>); SHA256 `5bb6689ebdd4d529231d7e03ef3b1ba8360f22b67558806a6e13b9805ebde84c`
- sheeptaur: [review](<C:\Users\darka\Documents\Projects\RimQud\evidence\limbless-pilot-v1\hi3d-v1-followup\review-sheeptaur-windows512-v2.json>) · [GLB](<D:\Tools\RimQud\3d-benchmark-v1\refinement-20261026\sheeptaur\hi3d-v1\windows512-v2\artifact\mesh.glb>) · [eight neutral views](<D:\Tools\RimQud\3d-benchmark-v1\refinement-20261026\sheeptaur\hi3d-v1\windows512-v2\artifact\proof\proof.json>); SHA256 `b3fec56739ef60b827f13c3de81823754ce81871c736f88fcb300ae46564115b`
- dromad: [review](<C:\Users\darka\Documents\Projects\RimQud\evidence\limbless-pilot-v1\hi3d-v1-followup\review-dromad-windows512-v2.json>) · [GLB](<D:\Tools\RimQud\3d-benchmark-v1\refinement-20261026\dromad\hi3d-v1\windows512-v2\artifact\mesh.glb>) · [eight neutral views](<D:\Tools\RimQud\3d-benchmark-v1\refinement-20261026\dromad\hi3d-v1\windows512-v2\artifact\proof\proof.json>); SHA256 `3cf504243539282562b9aca3d6f303f6a248f1af0919a533b41071a9b6f035d6`

Do not adopt Hi3D512 refinement: no net reduction in fitting cleanup established. TripoSG default and ReconViaGen crash fallback unchanged.

Parent authoring Stage1 remains ACTIVE; no garment/game stage was started. All measured native descendants exited. Full failure/telemetry records, source/weight pins and quantization-search metadata are preserved in this folder and bound D: artifacts.
