# Single-image reconstruction benchmark

The authoritative scope is [the benchmark specification](../../docs/3d-model-benchmark.md).
The target is the coherent, rotatable Meshy body, including anatomical volumes
at intermediate angles. A textured silhouette match is insufficient.

Persistent environment: `D:/Tools/RimQud/3d-benchmark-v1`.
Historical preparation evidence: `evidence/limbless-pilot-v1/3d-benchmark-setup-v1`.
The user resumed trials on 2026-10-25. Current authorization, source hashes and
results are in `evidence/limbless-pilot-v1/3d-benchmark-trials-v1/manifest.json`;
the old preparation manifest remains unchanged. There is no scheduled task or
inference server. The trial adapters use local pinned checkpoints offline.

## Preparation tools

- `prepare.py`: sources, base environments and checkpoint byte downloads.
- `native_setup.py`: matching portable NVIDIA SDK and native extension builds.
- `supplement_dependencies.py`, `headless_dependencies.py`: required libraries.
- `download_weights.py`, `complete_assets.py`: sequential pinned checkpoint
  and auxiliary downloads; no model initialization. Run the completion script
  only after the original main transfer has exited.
- `inspect_weight_access.py`: authenticated metadata/HEAD access checks without
  accepting licences or loading checkpoints.
- `inspect_environment.py`, `finalize_preparation.py`: CPU-only import/package
  reconciliation. CUDA initialization is explicitly intercepted. A deferred GPU
  import is not a verified working GPU binding.
- `verify_preparation.py`: final installed-delivery/evidence check without
  importing models, creating scratch or granting launch authorization.
- `resources.py`: process-tree supervision, native Windows Job Object RAM
  commitment cap, sampled resident memory and dedicated/shared GPU counters.
- `audit.py`, `audit_probe.py`: small synthetic CPU audit and read-only PDH
  inspection. The final proof is `measurement-audit-v2/audit.json`, bound to the
  measured scripts' SHA256 hashes. Earlier diagnostic evidence is historical.

The historical source-body copies differ from the actual Meshy upload, preserved
as `inputs/meshy-front.png`, SHA256
`07759ce53e80908009ac43ab7832925466f6034e855c22f38b4746cb498fad5d`.
Do not compare its neck against the different local variant. The resumed trial
uses the approved human male standard fixture first, then Sheeptaur and Dromad
male standard to resolve transfer doubts. `trials.py` copies and hashes the exact
drawings; only south enters inference, east/north remain evaluation references.

## Historical preparation boundary

The preparation pause was lifted. Preparation/import checks never established
successful generation or anatomical fidelity. The NiRNE filter omitted `.bin`
weights and custom loader code; `complete_trial_nirne.py` repairs this at the
original pinned official revision and records the complete downloaded files.

## Trial contract after explicit resume

Use one sequential attempt per candidate/body pair, seed 42 where supported. Loading,
preprocessing, generation and mesh export must all be inside `resources.supervise`
with a real `GpuCounters` provider. Never omit GPU accounting for a candidate;
the optional provider exists only for the synthetic CPU tests. Future headless
adapters must bind every supporting checkpoint to its recorded local path/revision
and avoid implicit downloads or a UI server. Do not call upstream CLI `--help`
as a preparation check: some modules initialize models before parsing arguments.
The original input has a nontrivial alpha channel. Preserve it through each
candidate's standard preprocessing. The FP8 fork disables its background model;
ReconViaGen binds the public BiRefNet. Pixal3D's stock constructor still requests
RMBG 2.0 even when its alpha branch will not use it; record this separately from
the mandatory DINOv3 dependency rather than assuming all pipelines need RMBG 2.0.

Both user limits are **10,000,000,000 bytes**. Native job-wide private commitment
uses a 9.9 GB threshold, leaving 100 MB of accounting headroom. Resident sums
are sampled separately and can double-count shared pages. Dedicated VRAM is
sampled every 100 ms and excess terminates only the owned job. This is not a
driver-level hard GPU quota or an exhaustive GPU high-water measurement. Record
PyTorch allocator peaks when trials are allowed as supplemental evidence; those
also do not cover all native-extension/driver allocations.

The real trials exposed an important Windows accounting limitation:
`PeakJobMemoryUsed` may include a rejected allocation. `audit_large_denial.py`
reproduced a NULL/error1455 VirtualAlloc(200MB) under an81MB cap with unchanged
10.8MB process-private bytes, while the raw job peak reported213MB. Retain the
raw counter, sampled private/resident memory and errors separately; do not call
that raw value an exhaustive successfully committed-memory high-water mark.
The native limit readback is9,899,999,232 bytes after page rounding. The cap is
not raised to obtain a successful generation.

`trial_worker.py` implements the headless adapters; `trials.py --candidate <id>
--body <human|sheeptaur|dromad>` is the explicit supervised launcher. The manifest
refuses duplicate attempts. `render_trial.py` must run through blender-gate and
produces untextured cardinal/intermediate views plus an inspectable `.blend`.

An OOM or failed generation consumes that candidate's attempt. No unrecorded
retry, reduced seed search, fallback model or different input. Retain raw output,
exact settings, logs, memory samples and the OS commitment high-water mark.
Inspect untextured front/side/back/45-degree and rotatable geometry before
selecting a winner. No generation, resource-compliance or quality pass is implied
by successful preparation.

Some third-party components have additional terms: SPAR3D's community licence,
gated Meta/BRIA weights, and diso's noncommercial package licence. Core-repository
MIT labels do not establish unrestricted licensing for their complete dependency
stacks. This local preparation does not accept any gated terms on the user's behalf.
