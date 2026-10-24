# Paused benchmark setup v1

Scope: `docs/3d-model-benchmark.md`. The target is Meshy's coherent, rotatable
anatomical body, evaluated untextured and at intermediate angles. Authoring
Stage 1 remains the only ACTIVE overall implementation stage. Generation and
selection are NOT STARTED under the user's explicit stopping boundary.

Environment: `D:/Tools/RimQud/3d-benchmark-v1`.
Current machine-readable result: `verification.json` and `preparation.json` here.

| Requirement | Verified preparation | Remaining boundary |
| --- | --- | --- |
| B01 | Exact original Meshy RGBA upload preserved and hashed; original alpha retained | Different local body variants are excluded from exact source-fidelity scoring |
| B02 | Seven pinned source checkouts, isolated Python 3.12 / Torch 2.8 CUDA 12.8 environments, compatible package checks and locks; accessible weights hashed | Official checkpoint access blockers below; GPU-dependent imports are explicitly deferred |
| B03–B04 | Native process-tree RAM supervision; dedicated/shared GPU accounting; both configured ceilings are 10,000,000,000 bytes | Real workload compliance is untested; GPU monitoring is sampled, not a hard driver quota |
| B05 | Six synthetic checks pass; proof bound to script SHA256 hashes in `measurement-audit-v2/audit.json` | No actual GPU allocation or model inference was used in the audit |
| B06–B07 | One-attempt, seed, recording and Meshy comparison contract documented | Actual generation and visual selection are NOT STARTED |
| B08 | `launch_authorized=false`; zero model runs and zero new candidate servers | Remain paused until the user resumes |

External B02 blockers, observed HTTP 401:
- `stabilityai/stable-point-aware-3d`: SPAR3D checkpoint.
- `facebook/dinov3-vitl16-pretrain-lvd1689m`: Pixal3D, FP8 TRELLIS.2 and
  ReconViaGen v0.5 conditioning dependency.
- `briaai/RMBG-2.0`: Pixal3D's stock constructor requests this even for an input
  with alpha. The FP8 fork disables its remover; ReconViaGen binds public BiRefNet.

Resolution: authenticated access after the user accepts the respective terms.
Do not accept terms or use unofficial gated-weight mirrors. The affected
candidate's initialization and comparison cannot be accepted before resolution.

Verification includes native builds/imports of diso, torchmcubes, texture_baker
and uv_unwrapper; seven package consistency checks; source revision checks;
checkpoint hashing; exact input identity; and the six supervisor checks. Native
imports that request CUDA initialization stop at the explicit guard and remain
unverified on GPU. The final verification contains no internal setup blockers.

Compatibility fixes are pinned in the scripts and locks: MoGe 2 at
925b8ed835a7a9cdb7578ba15c658a0afc969030, Gradio 5.49.1 and Hub 0.36.0 for
Pixal3D; Flet 0.23.2 and wheel 0.45.1 for SPAR3D. Stale MoGe 3 build staging was
removed before rebuilding. Hi3DGen's upstream LFS rules report ten example PNGs
as modified; their raw Git blob hashes exactly match pinned HEAD. No source
bytes were changed to hide that filter discrepancy.

All preparation processes exited. Four reviewed cleanup transactions are
applied, including setup scratch and compiler staging; see `cleanup.json`.
Persistent source/runtime/checkpoint storage and durable evidence are retained.
The earlier legacy HTTP transfer was explicitly cancelled and verified exited
before the successful native Xet transfer; see `transfer-cancellation.json`.

Closure assessment: the missing-GPU-provider admission gap was fixed and audited;
obsolete setup entrypoints were removed. No further architecture work is needed
for this preparation boundary. Actual headless inference adapters and quality
assessment belong to the explicitly paused trial work, not a claimed completed run.
