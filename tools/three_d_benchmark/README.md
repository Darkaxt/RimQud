# Body reconstruction benchmark

The authoritative scope is [the benchmark specification](../../docs/3d-model-benchmark.md).
The target is the coherent, rotatable Meshy body, including anatomical volumes
at intermediate angles. A textured silhouette match is insufficient.

The [current screenshot gallery](../../README.md#current-3d-reconstruction-study--2026-10-25)
shows the same45-degree neutral renders for the human, Sheeptaur and Dromad
outputs from TripoSG (default) and ReconViaGen (execution-failure fallback).
The uncapped ReconViaGen Sheeptaur underside remains linked as evidence of its
six-leg defect. `publish_readme_screenshots.py` copies the exact original PNGs,
verifies model/image hashes and records their provenance; it does not regenerate
or modify the images. Current mean scores are76.7 and73.0, respectively.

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
drawings. The current recovery comparison passes south/east/north jointly to
models with multi-image conditioning; front-only models are labeled baselines.

## Historical preparation boundary

The preparation pause was lifted. Preparation/import checks never established
successful generation or anatomical fidelity. The NiRNE filter omitted `.bin`
weights and custom loader code; `complete_trial_nirne.py` repairs this at the
original pinned official revision and records the complete downloaded files.

## Trial contract after explicit resume

Use sequential recorded attempts, seed 42 where supported. Loading,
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

The user's corrective instruction superseded the first-pass one-attempt restriction:
diagnose failures and record each corrective recipe separately through
`recover_trials.py`; configuration/dependency errors must be repaired. No unrecorded
retry, random seed search, fallback model or different input. Retain raw output,
exact settings, logs, memory samples and the OS commitment high-water mark.
Inspect untextured front/side/back/45-degree and rotatable geometry before
selecting a winner. No generation, resource-compliance or quality pass is implied
by successful preparation.

Some third-party components have additional terms: SPAR3D's community licence,
gated Meta/BRIA weights, and diso's noncommercial package licence. Core-repository
MIT labels do not establish unrestricted licensing for their complete dependency
stacks. The user subsequently authorized required access requests; SPAR3D and
DINOv3 official pinned checkpoints are now downloaded and size/SHA256 verified.
Downloads use the CLI by default; browser interaction is reserved for access
steps that require it. A task-owned blank tab can use the existing authenticated
context request API without opening model pages. Record whether Helium was open
before each access step. If the benchmark starts a previously closed instance,
close that exact instance after releasing its workflow and verify exit before
inference. Preserve a pre-existing browser and other active workflow owners.

SPAR3D's public CLI batches independent images, while its core accepts joint
image/camera view tensors. `spar3d_adapter.py` tests that core with the three
drawings and explicitly estimated camera poses. It streams exact checkpoint
components in native low-VRAM order and exports full-resolution neutral geometry.
Material/illumination estimation and UV baking are outside this geometry trial.
`inspect_spar3d.py` checks checkpoint shapes/aliases, camera orientation and the
actual joint input batch on CPU/meta without claiming an inference success.

Recovery results are in `evidence/limbless-pilot-v1/3d-benchmark-recovery-v1/REPORT.md`.
The SPAR3D native single-image and experimental joint-core human results are both
rejected by the user and independent review for near-flat geometry. Its native
Sheeptaur baseline shows the same failure; no additional SPAR3D comparison is
planned. These are measured quality failures, not missing-output/setup failures.
The accepted TripoSG Sheeptaur design retains upper-back wool. Four distinct feet
were verified in additional low/underside views; the original six-mass reviewer
finding is superseded for that exact mesh, not for the six-legged Hi3DGen result.

`audit_candidate_api.py` imports the actual Pixal3D, ReconViaGen and TRELLIS.2
pipeline paths under the same resource supervisor. It does not run inference.
TRELLIS.2 requires the prepared ComfyUI source on its import path (no server),
plus meshlib/meshlib-core3.1.4.297. ReconViaGen requires xatlas0.0.11 and lpips0.1.4.
Preserve failed diagnostic labels and use a new label only after a concrete fix.

`recon_coarse.py` runs the native ReconViaGen VGGT/DINOv2 coarse stage with all
three bound drawings. Features, learned view fusion,25-step SS,25-step SLat and
the full256 FlexiCubes decoder execute as sequential child processes in one
audited job. It records INTERMEDIATE_EXPORTED, never a completed v0.5 result;
the DINOv3/TRELLIS.2 hybrid continuation remains required.

The VGGT aggregator stays FP32, with its native BF16 autocast, but parameters are
frozen for inference to avoid cached duplicate weights. `test_vggt_autocast.py`
verifies bit-exact native-block output with unchanged FP32 values. Recon's used
dense cube table is retained. `bounded_flexicubes.py` gathers surface rows before
pointwise weight normalization, avoiding full-grid temporaries. The full-mesher
audit checks exact face indices and FP32-scale coordinate differences alongside
native self-variation. Unused dense color interpolation is omitted for neutral
geometry; its geometry invariance is checked too. Failed attempts remain intact;
`--resume-latent` binds a recorded same-input latent and only reruns decoding.

`recon_hybrid.py` completes the native v0.5 mesh-conditioned `1024_cascade`
continuation: coarse-mesh surface coordinates, original DINOv3 conditions,
512/1024 shape flows, native upsampling, decoding and small-hole filling. It
binds the exact measured coarse mesh and preserves the native sampling RNG
boundary. A coarse export alone is never a completed ReconViaGen candidate.

`pixal_mv.py` runs the dedicated native three-view checkpoints through sparse
structure, 512 shape, native upsampling, 1024 shape and decoding. `pixal_views.py`
preserves common framing and records estimated cameras; the drawings are not
calibrated photographs. `bounded_pixal_projection.py` selects the same sparse
points before pointwise projection rather than materializing an unused dense
grid. Its actual native projection/three-view averaging is audited for identical
results. Retire finished DINO/flow/decoder weights after their last learned
forward; release unused subdivision caches before native small-hole filling.
These lifetime changes do not justify altered sampling, quantization or geometry.
Recorded decode-only continuations bind the exact previous latent and input.

`report_recovery.py` verifies source/copy hashes, exported geometry, recorded
continuation chains, measured limits, descendant exit and all eight reviewed
views before generating the comparison. Additional Sheeptaur underside views
must support an explicit four-leg decision; a successful export is not a quality
pass. No report or score establishes garment fitting or game acceptance.

The user's2026-10-25 Sheeptaur extension explicitly permits `--uncapped` on
`recon_coarse.py` and `recon_hybrid.py`. It propagates to every phase, omits the
PyTorch allocator-fraction cap and passes None RAM/VRAM limits to the same
measured process-tree supervisor. Default invocations retain the10GB profile.
Use an explicit task-owned `--scratch` path. `audit_uncapped.py` verifies the
native job flags and measurement-only behavior with bounded synthetic work;
the existing capped audit verifies regression behavior. Uncapped exports are
reported separately and cannot alter the original10GB ranking.

For new shapes, use the model-wide policy in `selection.json`: TripoSG is the
default (three-fixture mean76.7), ReconViaGen the only execution-failure fallback
(mean73.0, including its uncapped Sheeptaur score60). Do not run a new benchmark
matrix or pick a generator per species. Correct and independently review a
successfully exported mesh; repairable defects do not invoke the fallback.
The report derives aggregate means from the existing exact-hash reviewed full
exports and leaves each raw artifact's acceptance/rejection unchanged.
