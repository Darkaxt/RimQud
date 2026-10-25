# Corrective benchmark work

ACTIVE inside the existing Stage1. The user requires continued diagnosis and
corrective runs after the failed first pass. Original attempts are retained.
Current source of truth: REPORT.md and verified-results.json. Ten selected
exports now have independent reviews and geometry proofs; no final winner.
The detailed paragraphs below retain the corrective investigation history.
The10GB RAM/dedicated-VRAM limits and seed42 remain unchanged. The user clarified
that all three source views belong in inference. Front-only and failure-exhaustion
restrictions are removed. Earlier front-only results are labeled baselines.

First isolated correction: TripoSR failed allocating a2.25GiB worst-case triangle
buffer in CUDA marching cubes. Evaluate the identical density field/grid/threshold
with the installed CPU Lewiner extractor; an asymmetric analytic ellipsoid checks
axis and scale registration before the recorded corrective run. Save latent scene
codes so an export defect does not force regeneration.

TripoSR now exports under the limits, but independent review scored it38/100:
an embossed thin torso slab, rejected as a fitting sculpt, estimated8–16 hours
to reconstruct. This is a single-image baseline, not a three-view result.

The tensor-streaming loader passes exact FP16/integer-buffer assignment checks.
Hi3DGen now exports a real three-view human mesh: native multidiffusion on three
separately generated normals, seed42, official app defaults50 sparse/6 latent steps.
The v6 run completed sampling, then failed a702MiB decoder allocation. Its exact
saved latent was decoded in fresh process v7 without regenerating the shape.
Combined measured duration187.24 seconds, including the failed in-process decode.
Decoder sampled private9.8173GB, resident1.9134GB, dedicatedGPU7.8253GB;
raw native job peak9.9495GB (raw peak may include denied allocation requests).
All descendants exited. Inputs and latent are hashed in manifest.json.

Eight neutral geometry renders and a rotatable inspection.blend exist in the
persistent v7 artifact directory. Independent review scored68/100, rejected as a
ready fitting sculpt: coherent depth, but invented upper-back knobs, excessive
abdominal/lumbar segmentation and shoulder undercuts. Estimated skilled anatomy
refinement4–8 hours. This leads TripoSR's38/100 baseline; no final winner yet.

The worker now runs normal prediction, geometry sampling and mesh decoding as
sequential child processes inside one audited job, waiting for each actual exit.
This makes phase memory release deterministic rather than copying unused weights
back into RAM. Dromad verifies that integrated recipe end to end:160.85 seconds,
sampled private7.8009GB/resident6.7375GB/dedicatedGPU5.1997GB and native job peak
7.8114GB. Independent review52/100,6–10 hours, rejected: hollow hump, incorrect
neck lean and segmented anatomy.

Sheeptaur's saved v8 latent exports in v11 after complete-group FP32 normalization
and release of an unused1,073,741,824-byte cube table. No smaller source images,
latent or mesh resolution were used. Numerical normalization and loader audits
are saved beside this report. Independent review61/100,6–12 hours, rejected.
The user correctly identified its PRIMARY failure: SIX LEGS instead of four.
That hard anatomy rejection is recorded separately and prominently in REPORT.md;
it is not reduced to a vague wool-detail complaint or overridden by the score.

TripoSG's nonpersistent Fourier-buffer dtype was corrected, then investigation
identified a more fundamental adapter defect: the generic scheduler had the
opposite flow-update sign from the checkpoint-declared custom scheduler.
Those old fragment outputs remain invalid-configuration evidence, excluded from
quality ranking. Fresh native-scheduler results: human79/100, Sheeptaur79/100,
Dromad72/100. The user accepts the Sheeptaur shape including upper-back wool.
Additional underside views establish four distinct feet; earlier haunch/foot
double-counting is withdrawn for that exact mesh. Fitting/production unverified.

The signed-in DINOv3 page was refreshed and still says the user's access request
awaits repository-author review. Pixal3D, ReconViaGen and TRELLIS.2 depend on that
external approval. Anonymous401 checks from the first pass are not evidence that
the signed-in account lacks access. The latest access-only recheck failed in the
required installed Helium/Playwright wrapper before accepting its script: no
Page/Frame available. Original session26553 exited1, native processes exited and
ownership released. No checkpoint HEAD was issued and no new access conclusion.

SPAR3D's official checkpoint is fully downloaded and independently SHA-verified.
Experimental joint-core human31/100 and documented native-front human35/100 are
both near-flat sheets, explicitly rejected by the user. Already-running native
Sheeptaur31/100 has the same defect. No further SPAR3D trials planned.

Pixal3D, ReconViaGen and TRELLIS.2 actual pipeline imports now pass under audited
supervision. Fixed missing ReconViaGen xatlas/lpips and TRELLIS.2 meshlib; package
locks and failed/passing diagnostics retained. Import success is not inference.
All three still need approved official DINOv3 retrieval and complete native
geometry adapters/runs, independent reviews and ranking/species comparisons.
These gaps block final B02/B07/B09/B10 reconciliation and winner selection.
Stage1 stays ACTIVE while useful local adapter work is possible; no later game
stage or production release is opened by this authoring experiment.

Next measured operation: tools/three_d_benchmark/recon_coarse.py, human source
south/east/north bound from manifest.json, label native-three-view-coarse-v1.
Run published VGGT/DINOv2 features, learned SS/SLat view fusion,25/25 native
sampling steps and full coarse decoder as sequential descendants of one capped
job. Archive features/coordinates/latent for the later required native hybrid
continuation. The coarse mesh is an intermediate, not a completed v0.5 candidate.

ReconViaGen's human coarse geometry now exports as surface-weights-decode-v4,
SHA d68e075e1334f5ff31878b89b1a7b883b245d40009c9c045e708d0c69de0c47a.
All three drawings contribute jointly. Native518 conditioning,25/25 sampling
steps and full256 mesh extraction remain. Combined parent+decode193.06seconds,
sampled private9.8724GB/resident2.6010GB/dedicatedGPU7.7037GB; all descendants exited.
The raw OS job peak9.9669GB can include denied requests and is not successfully
committed RAM; native enforcement/readback and sampled private figures remain
separate. All limits unchanged.

The aggregator remains FP32 with native BF16 autocast. Freezing inference-only
parameters avoids the cast-cache duplicate; the native VGGT block audit was
bit exact with original FP32 values preserved. FlexiCubes now selects surface
weights before the same pointwise normalization. The full-mesher audit preserved
face indices, with coordinate differences<=6e-8 and native self-variation3e-8.
Unused color interpolation is omitted from neutral geometry, with geometry
invariance checked. The original sampled latent is SHA-bound; no regeneration.
Eight neutral azimuths/inspection.blend exist. Independent review76/100: useful
coarse experimental intermediate,3–6hours standalone refinement; inflated flanks,
raised contour rails and lower-front spikes remain. Actual mesh hash verified.
This is an intermediate and is excluded from completed-candidate ranking.

User assessment of this exact mesh at azimuth315: the overall shape is good
enough for equipment from this view. Duplicated nipples and inverted genital
geometry are concrete cleanup defects. This conditional visual acceptance is
hash-bound in user-human-reconviagen-coarse-assessment.json; it does not claim
all-view fitting verification, completion of the hybrid pipeline or production
approval. Keep the independent eight-view assessment unchanged and separate.

User clarification: inverted genital geometry is a pants-fitting/shading blocker,
not merely cosmetic cleanup. Correct the lower-front body surface before pants
fitting or texture export; verify garment conformance and exported shading on
the corrected derivative. Preserve the raw benchmark mesh unchanged. Conditional
approval of overall volume does not waive this defect or establish pants readiness.

Next independent measured work: run the same audited native coarse pipeline on
the bound male-standard Sheeptaur south/east/north images, seed42, full518
conditioning,25/25 steps and full256 extraction. Label
native-three-view-coarse-sheep-v5. This prepares a required hybrid intermediate
while the retained browser access-check session86976 is still connecting.
No checkpoint HEAD has yet been issued. Review all eight neutral views and
verify exactly four feet after export; no final candidate ranking from coarse
geometry alone. One supervised GPU workload, original10GB limits.

User deprioritized this coarse result: it is not the strongest tested modeling,
so do not spend time refining it. Preserve its conditional shape assessment and
pants defect, but do not open a cleanup/sculpting task. Observe and review the
already-running Sheeptaur native-coarse attempt; no additional coarse-only
species expansion planned. Prioritize the remaining full-model comparison.

Both retained operations are now terminal. Browser access-check session86976
exited1 with the same missing Page/Frame error before receiving a script;
wrapper30656/native73632 are absent. No checkpoint HEAD or access conclusion.
Source checkout was found clean at D:/Downloads/Public/llm-coordinator; no helper
source, installation or settings were modified. Further helper diagnosis remains
required to verify the official checkpoint access.

Sheeptaur native coarse attemptv5 completed joint feature extraction, conditioning,
SS and SLat sampling, then failed in the native spconv mesh decoder with CUDA
allocation failure. No mesh exported, so unscorable and no conversion-review
claim. Elapsed163.03s; sampled private9.8746GB, resident2.6141GB,
dedicatedGPU7.5129GB. Native commit cap remained9.9GB; raw job peak9.9658GB
may include denied requests. All descendants exited. Exact stages, original
log, input hashes and sampled latent are preserved. This is an actual decode
resource failure, not a missing dependency or successful conversion. Per the
user's priority clarification, do not spend further runs/refinement on this
coarse fallback; continue the stronger complete-model comparison.

Next access diagnosis: the two failed retained workflows selected the restored
HF tab and never received a script. Test the same required installed wrapper
against a fresh task-owned about:blank tab, keeping the existing profile/session.
Use its context-bound request API for the one official pinned DINOv3 HEAD; this
needs no model-page navigation. The earlier script's HF page-host prerequisite
was unnecessary: request authentication is bound to the context cookie jar.
No alternate browser runtime, credentials export or access-check bypass. Close
only the disposable owned tab and observe native release after the operation.

Official DINOv3 access is CONFIRMED. Native wrapper session42198 acquired a fresh
owned blank page immediately; the authenticated pinned checkpoint HEAD returned
302. The disposable tab closed and native workflow released/exited0. A second
blank workflow96677 retrieved only the official745-byte config and likewise
closed/released/exited0. No model pages opened or account credentials exported.
No Coordinator source/install changes were necessary.

CLI aria2 transfer90314 exited0, all descendants exited, official checkpoint
size1,212,559,808 bytes and SHA256
dcb2e45127cccbf1601e5f42fef165eea275c8e5213197e8dcf3f48822718179
independently verified. ConfigSHA135ecd23e34a70b6fbed8b083fdecb319b7e3a54e3d849258bbe4ddcf1783bb5.
Shared files live at weights/shared/dinov3. These current receipts supersede the
earlier pending-approval/access-helper blocker; no full model inference yet.

Next measured run: trellis_fp8.py human/native-three-view-v1, pinned native fork
run_multiview, south/front+north/back+east/left, original seed42,1024 cascade,
12/12 native steps,49,152-token cap, nativeFP8 storage/BF16 primitive forwards,
full-resolution tiled decoding and neutral geometry only. Hash-bound original
drawings and local weights/config; native alpha crop and black composition.
Save conditions/sparse coordinates/structured latent before downstream failure.
All settings/limits remain recorded; no ComfyUI server. This is a full geometry
candidate rather than ReconViaGen's coarse intermediate. Inspect actual8-view
geometry and independent reviewer after export.

User resource correction: capture whether Helium is open before any benchmark
website/access step. If the benchmark starts a previously closed browser, close
that exact instance after releasing the access workflow; preserve an instance
already open before the operation and any active owner. Verify process exit
before the heavy model workload. Current observation after the user's correction:
installed wrapper reports idle/live=[]/service={}, supervisor waiting_for_browser;
CIM finds no root at the exact installed Helium executable. It is already closed,
so no kill or browser-setting change was performed.

TRELLIS.2 native attemptv1 exited with native access-violation3221225477 while
loading the SS model, before sparse sampling. Conditions from all3views at512
and1024 are saved. Sampledprivate9.3865GB/GPU1.8841GB; nativejoblimit9.9GB,
rawjobpeak10.3799GB can include denied requests; all descendants exited. Native
loader allocates a full random FP32 model before converting/loading FP8 weights.
Next correction uses the already-audited empty-model parameter-streaming loader,
with native mixed FP8/FP32 dtypes and forward casts preserved; no smaller images,
weights, latent resolution or changed seed. Audit native small-model parity first.

Pixal3D setup diagnosis: the old generic preparation ignore filter excluded
*_mv* even after the protocol changed to joint views. Removed that filter.
Official revisionb0cb2e1b794cab9aa0ac38a95d794a4d9337437f has a native
pipeline_mv.json and distinct SS/512/1024 MV checkpoints. Inventory recorded;
retrieve these exact geometry assets with the existing supervised download path.
Unused texture-only MV weights are outside this neutral geometry run. Existing
single-view assets and immutable first-pass preparation evidence remain intact.

Pixal3D's three native MV geometry checkpoints plus pipeline config are now
downloaded and official size/SHA256 verified, same pinned revision. Download
session24830 exited0 with all descendants exited;174.26seconds, sampledprivate
5.3820GB and no dedicatedGPU usage. The first download setup attempt inherited
inference's HF_HUB_OFFLINE flag and failed before transferring; original log/
resources remain. Corrected only that download boundary's scoped environment.

Native FP8 loader auditv1 passed for the actual denseSS and sparseSLat classes:
checkpoint bytes and mixedFP8/FP32/complexRoPE dtypes identical, fixed-input
nonzero GPU forwards bit exact, maxerror0. Audit86225 exited0, all descendants
exited, private2.2550GB/GPU0.3007GB. This is loading/forward equivalence on small
native configurations, not a full-inference quality claim. Meta construction
skips discarded random-initialization draws; native seed_all(42) remains, but no
identical end-to-end noise comparison to the failed full-allocation attempt is
claimed. Nextrun bounded-three-view-v2 preserves native full1024 cascade/settings.

Boundedv2 caught the native checkpoint's intentionally omitted rope_phases
buffer before sampling. The strict loader did not silently accept missing keys.
Recreated only that deterministic buffer using the native RotaryPositionEmbedder
and native grid onCPU; all learned keys/shapes remain strict. A new native audit
omitted-rope-v2 matches actual checkpoint omission, reproduces every buffer/weight
byte and both nonzero GPU forwards exactly. Audit70425 exited0, all descendants
exited, private2.3159GB/GPU0.3007GB. Full corrective attempt bounded-three-view-v3
will use these verified bindings and unchanged seed42/1024 native settings.

TRELLIS.2 boundedv3 completed SS, LR and HR sampling (12/12 each), then native
flow_model.cpu() failed allocating12,582,912 bytes while making a redundant copy
of the finished HR flow. All descendants exited;171.47seconds,
sampledprivate9.8999GB/GPU3.2955GB. No mesh/quality score. The failure is located
at the post-sampling lifecycle boundary, not missing weights/dependencies.
For keep_models_loaded=False, retire finished SS/LR/HR flow weights to meta at
their final native .cpu() call; they have no subsequent forward and the native
pipeline immediately unloads them. Keep the reused decoder's normal offload.
Actual native dense/sparse audit retire-flow-v3 passed unchanged values/forwards
and verified finished parameters become meta. Audit89622 exited0 with all
descendants exited. Corrective attempt retire-flows-three-view-v4 keeps all
sampling/quality/resource settings and preserves previous failures.

Pixal3D remaining implementation: use its pinned native MV SS/shape weights,
native 1024 low-VRAM default, phase-stream geometry models and official DINOv3.
Native NAF source/checkpoint were already staged by complete_assets.py. The
pixal_views.py helper prepares identical crop/padding for all3 canvases and
explicit estimated cameras (front at-Y, east at-X, back at+Y); its native
projection-direction audit is diagnostic, not measured camera calibration or
an inference success. It is not yet integrated into a full Pixal3D run.

TRELLIS.2 retire-flows-three-view-v4 exported the complete native1024 geometry
branch in125.5053seconds, sampledprivate8.1955GB/dedicatedGPU3.2955GB; all
descendants exited. MeshSHA2568bec3e69d3ebc8fb04f564e138e16d3c60ff3f2adc2252f9b1789fa821d40ade.
Independent all-eight-view/source review scored69/100, estimated3–7hours cleanup.
This is a refinable experimental torso, not a ready garment-fitting mesh. Main
review of render_trial.py confirms its scene contains only imported GLB meshes,
material and camera: the visible rectangular shoulder sheets belong to imported
geometry, not added proof cards. The independent score remains unchanged.

Next: run Pixal3D native MV human geometry via tools/three_d_benchmark/pixal_mv.py,
with three exact bound drawings, native learned MV checkpoints, seed42 and the
published1024 low-VRAM geometry branch. All phases share one supervised resource
job. Helium is already closed; no browser launch or shutdown is needed for this
local inference. Preserve any failed configuration attempt and repair its cause.

Pixal3D native-three-view-v1 completed nativeSS12steps, then LR conditioning
hit the private-commit cap before loading its shape flow. Native exit3221225477,
sampledprivate9.8931GB/GPU7.0829GB,218.60seconds, all descendants exited. Keep
the unchanged DINO feature forward but retire its weights to meta immediately
after its final feature call; subsequent NAF/projection uses returned features
and configuration only. Assert exact output equality across that retirement.
No image, feature precision, NAF resolution, sampler setting or seed reduction.

Pixal3D retire-dino-v2 preserved the native feature output exactly across weight
retirement, then exposed an adapter device error: the local NAF loader inferred
its device from the now-retired backbone and constructed NAF on meta. Bind NAF
to the pipeline's actual cuda device instead, and release unused CUDA allocator
cache after backbone retirement. This is an internal adapter defect, not model
quality or a reason to drop Pixal3D. All v2 descendants exited,74.26seconds.

ReconViaGen complete hybrid runner is now prepared in recon_hybrid.py. Continue
the exact reviewed human coarse GLB (no manual refinement), invert only its
recorded export rotation, then call the native mesh-to-surface routine with
published decimation/hole-fill defaults and the32grid required by the app's
default1024_cascade. Use original BF16 TRELLIS.2 checkpoints and three-image
DINOv3 adaptive_guidance_weight fusion, phase-streaming to preserve the cap.
The saved coarse SS RNG plus its one native SLat noise draw continues seed42.
This is not yet a successful hybrid run. Launch only after Pixal3D exits.

Pixal3D cuda-naf-v3 completed SS, LR sampling and upsampling, then hit genuine
CUDA allocation failure in HR native NAF attention (1GiB output request).
173.56seconds, private9.7077GB/GPU7.5275GB, all descendants exited. Inspection
also found my upsample coordinate expression rounded against63 rather than the
pinned source's truncation against64. Correct that adapter defect; v3 cannot
establish native configuration fidelity. Its NAF failure is independent of token
selection because native NAF builds a full2D512 map before projecting tokens.
For v4, select the exact sparse grid points before native pointwise projection,
instead of producing all64^3 projections and indexing afterwards. Run an actual
native CUDA ProjGridMV and three-view averaging equivalence check; no reduced
NAF/image resolution, learned model, dtype or sample setting.

Pixal3D sparse-projection-v4 passed actual CUDA point-selection/three-view
averaging equality, completed native SS/LR/HR sampling with corrected native
coordinate quantization, and preserved structured-latent.pt before decoding.
Full native1024 decoder then hit the job private-commit cap: nativeAV3221225477,
239.06seconds, sampledprivate9.8425GB/GPU6.2231GB; rawjob9.9195GB may include
denied requests. All descendants exited. No mesh means no visual score. This
is a measured decoder resource failure, not missing assets or a configuration
failure. The existing supervisor's9.9GB accounting headroom and GPU sampling
limitations remain explicit; this does not prove impossibility under every
alternative implementation. Preserve the exact latent for any justified native
residency correction. Next run the required full ReconViaGen human hybrid.

ReconViaGen native-full-hybrid-v5 completed native mesh preprocessing, all six
DINO conditions, LR/HR adaptive-guidance sampling, upsampling and geometry
decoding. Failure is precisely in final Mesh.fill_holes -> CuMesh.get_edges,
CUDA out of memory while the finished decoder and unused subdivision outputs
remain retained.364.72seconds, private9.8993GB/GPU6.4118GB, all descendants exited.
Preserved exact structured latent. Correct this geometry-only lifecycle: drop
the finished decoder, unused subdivision/SparseTensor caches, collect/release
unused CUDA cache, persist raw decoded mesh, then call unchanged native small-hole
fill. Resume only decoding from the hash-bound v5 latent; no new generation.
Apply the same release boundary to Pixal3D, whose undecorated native failure was
also in its final decode phase, but do not claim its exact failing call until
the new boundary diagnostics establish it. Both original failures remain intact.

ReconViaGen release-decoder-hybrid-v6 successfully exported its full native
three-view1024_cascade mesh. Resume26.3742seconds, sampledprivate9.5022GB,
dedicatedGPU5.6443GB; all descendants exited. Same v5 normalized latent SHA
8188d5be11e43cd0db31c4ba7d0625ac358404ae94c537b1f28e1b4913f6b055,
unchanged native geometry and hole filling. Main failure cause was retained
finished decoder/subdivision caches at the final CuMesh boundary. Render all
eight neutral azimuths and request independent source fidelity review before
ranking it. Pixal3D now resumes only its exact v4 latent through the same release
boundary, sequentially after ReconViaGen exits.

Pixal3D release-decoder-v5 gave a precise Python trace: native geometry decoding
finished but native decode_shape_slat's decoder.cpu() tried allocating a redundant
14,155,776-byte CPU parameter copy at the9.9GB cap, before returning the mesh.
All descendants exited,30.68seconds. Replace only this finished decoder's final
cpu() with to_empty(meta), matching the already audited finished-flow lifecycle
technique. No subsequent learned decoder forward occurs. Then discard unused
subdivision caches and perform the unchanged native small-hole fill. Resume
the same v4 latent again, preserving failed v5 and its exact trace.

Pixal3D retire-cpu-offload-v6 successfully exported its complete native MV mesh
from exactly that v4 latent (SHAac1caf1660e70d85aabfe084108ab16fa6dd342acd7f7a4592ccb94b9fd7001a).
Resume31.9050seconds, sampledprivate9.5176GB/GPU6.3091GB, all descendants exited.
MeshSHA2d07137972a1b57a9edbbc6e127ba0d754995c1279396e4d4711298ec7a2953c.
Eight neutral views plus rotatable inspection.blend rendered under Blender
ticket104; actual native exit0. Independent Pixal3D source review now running.

Full ReconViaGen proof rendered under Blender ticket103, native exit0; actual
meshSHA1975ba7283eed6d700cd11c4a6cff9834d58f7a5ab7442f65e127f643e086150.
Independent review82/100,2–5hours cleanup, experimental authoring acceptance only.
Main inspected actual front/oblique proofs and full review. This is close to
TripoSG human79/100, so B10 requires species comparison before selection. The
existing native ReconViaGen Sheeptaur coarse run failed in spconv convolution
with CUDA allocation failure (not missing dependencies). Preserve that finding.
Next test its native three-view Dromad coarse phase, then full hybrid if exported;
do not manually refine the older coarse human mesh.

Pixal3D independent review79/100,3–6hours cleanup, front090/back270. Main read
the full review and inspected000/090/270/315 original proofs. Genuine volume,
but deep abdominal blocks, groin strands and pelvic seams need cleanup. All13
current full exports plus the one human coarse intermediate now have exact-hash
independent reviews. All seven candidates have reached scored human geometry;
native/single-image/experimental protocols remain separately labeled.
The scores79/79/82 for TripoSG/Pixal3D/ReconViaGen are close enough to require
species challenges; no final winner yet. Pixal3D Sheeptaur and Dromad trials will
follow the current ReconViaGen Dromad job, sequentially. No model process is
duplicated. Helium status rechecked idle/live[]/waiting_for_browser; no browser
opened by these local inference/proof operations.

ReconViaGen Dromad coarse-v6 exported under the same limits in206.3451seconds,
sampledprivate9.8702GB/GPU7.3954GB; all descendants exited. MeshSHA
29ca51051d7da2db591cacc882304a609789e44eb85f0bae738eff7c17486834,
eight-view proof/inspection.blend rendered under Blender ticket105, nativeexit0.
Independent review75/100 intermediate-only; main inspected actual315 proof and
full review. It is excluded from completed-model ranking. Full1024 hybrid-v7
continues that exact coarse mesh with native derived surface coordinates,
original DINOv3/BF16 stages and the successful human decoder-release lifecycle.
Fresh coarse runs own sampling-rng.pt; resumed human coarse decoding references
its recorded sampling parent. Launcher now resolves those explicit two cases.

Full ReconViaGen Dromad hybrid-v7 exported in251.7812seconds, sampled private
9.5737GB/dedicated GPU5.3842GB; all descendants exited. Combined coarse+hybrid
458.1264seconds, peak private9.8702GB/GPU7.3954GB. MeshSHA
511304f2b03daa70b715b16f2d6a76dc880360f9e5d50bb64e39dc60181dea11.
Eight-view proof and inspection.blend rendered under Blender ticket106,
native exit0. Independent review77/100,3–6hours cleanup; main inspected the
complete review and actual000/315 proofs. Experimental authoring acceptance,
not ready for equipment fitting: neck relief, deep flank bands and groin
fragments remain. Pixal3D Sheeptaur native joint-three-view-v7 is now the only
active model workload; Dromad follows after confirmed exit. No browser opened.

Pixal3D Sheeptaur-v7 exported in243.8094seconds, sampled private9.5373GB/GPU
5.9526GB; all descendants exited. MeshSHA
6e48951c5b6e50e7abea47f6ae9873fd57b7bb434fd76a33b9e4ccda46118c43.
Blender tickets107/108 rendered eight azimuths plus four unchanged low/underside
views, native exit0. Independent review24/100 rejects duplicate detached-looking
torso/ball, fin-like forms and absent coherent four-leg animal body. Main read
the complete review and actual000/090/270/underside views. This is an observed
failure for the recorded estimated-camera recipe, not proof of model-wide
inability. No seed/pose search or manual reconstruction was added. Pixal3D
Dromad-v8 is the only running workload; browser remains unopened.

Rechecked resource-supervisor implementation SHA against the retained B05 audit:
resources.py9fafe66980da781016e65b2523d677c39cbf4533a78682ff6e29cfb4d1383756,
audit.pyf92d82952591458c4c4b34b4ff0595d59d2379c7eaf269cfae513b058cb1f013,
audit_probe.pycc8b849c1833b55e45caf5d2ede148a9b2b13750732c2c1350f4bf98f3471fc3.
Unchanged implementation preserves the inspected descendant, allocation-denial,
missing-counter fail-closed and simulated owned-GPU-breach audit applicability.

Pixal3D Dromad-v8 exported in200.8347seconds, sampled private9.5115GB/GPU
5.9505GB; all descendants exited. MeshSHA
b53ef41dd3a70d76ff7f926f5c7527dc83bfc752dc0f607f868e0ff200961b83.
Blender ticket109 nativeexit0, eight neutral views and inspection.blend.
Independent review71/100,4–7h refinement; main read complete review and actual
000/090/315 views. Full ReconViaGen Dromad77 remains preferred.

Final report verified16 current full exports plus2 coarse intermediates, all
with exact-hash independent reviews. selection.json binds the preferred human
and Dromad full ReconViaGen plus accepted front-only TripoSG Sheeptaur; no single
model won every body. All attempts terminal and all recorded descendants exited.
B01–B10 are reconciled in final-reconciliation.md. Benchmark COMPLETE; parent
Stage1 stays ACTIVE, with no production fitting/runtime acceptance implied.
Scratch and obsolete partial cleanup transactions both reached applied/complete
without residuals. Requested persistent results and failure evidence preserved.
