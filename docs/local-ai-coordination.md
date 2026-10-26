# Local inference coordination

The native launch inside `tools/three_d_benchmark/resources.py` routes GPU
workloads through the installed LLM Coordinator `local-ai-gate` resolver. Its
single FIFO covers the complete model process tree, with fresh 10 GB host RAM
and per-device dedicated VRAM availability required before launch. Existing
resource-supervisor limits and GPU measurements still enclose the whole gated
workload; this integration does not increase them or select a fallback model.

The gate isolates invocation scratch/CUDA/compiler caches and removes their
contents through transactional-cleanup after the native tree exits. Existing
HF_HOME, TORCH_HOME, U2NET_HOME and explicit checkpoints/weights stay persistent.
Install the completed Coordinator release before new inference. A missing gate
or insufficient resources is a no-launch failure, never permission for direct
inference. Synthetic CPU-only resource audits remain explicitly CPU-only.

This change does not reopen the closed benchmark, run a model, download weights,
change TripoSG/ReconViaGen selection policy or modify the Hi3D review schedule.
