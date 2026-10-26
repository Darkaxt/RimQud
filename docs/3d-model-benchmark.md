# Body reconstruction benchmark

Authoritative scope: user instructions of 2026-10-24 and resume of 2026-10-25. This is a Stage 1
authoring experiment under `limbless-pilot-spec.md`, not a game release.

## Objective and stopping boundary

Use all three source views in the main comparison, starting with the base human
template. The user clarified this on2026-10-25; the earlier front-only protocol
was an assistant-imposed restriction and is superseded. Preserve those results
as single-image baselines, not equivalent three-view reconstructions.
Rank the human results, then test Sheeptaur and Dromad to
resolve quality and transfer uncertainty. Select by actual
anatomical geometry and resource use, not texture or polygon count. The quality
target is the coherent, rotatable body seen in the Meshy website: intermediate
angles should still communicate the same anatomy rather than a silhouette shell.
The user resumed local model trials on 2026-10-25. Model loading, inference,
export, review rendering and necessary setup fixes are authorized. No inference
server or hosted generation is needed. This experiment does not authorize
production sprite replacement or game rollout.

The candidates are TripoSG, Pixal3D, SPAR3D, Hi3DGen, TripoSR,
ReconViaGen v0.5 and optimized TRELLIS.2 FP8. Hunyuan is excluded under its
published EU licence restriction. Do not silently substitute hosted inference
or a different checkpoint. A gated dependency needs authorized access. The user
completed the DINOv3 request and explicitly authorized completing subsequent
access forms with non-personal placeholder data. Record each actual outcome;
submission is not approval. Do not use an unofficial mirror to bypass access.

## Acceptance criteria

- B01: Preserve and hash the exact RGBA front, side and back drawings per selected
  body for inference and evaluation. Human male
  standard is the first fixture; use the existing approved body assets unchanged.
  Every native multi-image candidate gets the same south/east/north images for
  that body, in a documented order. Record actual camera/conditioning support;
  never pretend that a contact sheet or three independent meshes is joint input.
  Single-image-only models remain labeled baselines, not the main comparison.
  The historical Meshy input remains `inputs/meshy-front.png` (640x640), SHA256
  `07759ce53e80908009ac43ab7832925466f6034e855c22f38b4746cb498fad5d`.
  It already has a short neck. The selected local Dromad drawings have a longer
  neck and are the reconstruction target for Dromad trials; the historical Meshy
  result is a qualitative volume reference, not a same-input fidelity control.
  See the input-binding record.
- B02: Pin source revisions, runtime/package versions, model identifiers and
  downloaded weight revisions. Use project-owned persistent storage on D: and
  scoped installation scratch; preserve unrelated work and global runtimes.
- B03: One workload at a time. Limit each workload and descendants to
  **10,000,000,000 bytes** of RAM and the same amount of dedicated GPU memory
  (decimal 10 GB, stricter than 10 GiB). Record private committed memory,
  resident working sets, dedicated/shared GPU use, duration, exit and outputs.
  Account for model loading and export, not just the forward pass.
  Record whether Helium was already open before each required website/access
  operation. If the benchmark starts a previously closed instance, close that
  exact instance after releasing its access workflow and verify exit before
  heavy inference. Preserve a pre-existing instance and other active owners.
- B04: Use a Windows Job Object for native descendant ownership and hard
  job-wide committed-memory enforcement. Report working-set sums separately;
  shared resident pages can be counted more than once. Supervise dedicated GPU
  memory through Windows GPU Process Memory counters. This is sampled
  observation/termination, NOT an instantaneous hard VRAM quota. Never call a
  sampled maximum an exhaustive GPU high-water mark. Missing measurement is
  unknown, not zero. No unsupported claim of guaranteed sub-sample VRAM control.
  Configure the native job commitment threshold below the user ceiling, with
  recorded accounting headroom; retain the raw OS job peak measurement. The real
  allocation-denial audit found that this raw peak can include denied requests;
  do not equate it with successfully committed RAM. Report this limitation and
  the sampled private/resident figures alongside allocation failures.
- B05: Audit PID scoping, child lifetime, pre-start job assignment, synthetic
  memory-denial behavior, recording and fail-closed missing-counter behavior.
  Synthetic audit uses small allocations and no GPU/model workload.
- B06: Preserve every attempt, seed 42 where supported, selected quality/offload
  settings and the exact preprocessing recipe. The user's corrective instruction
  of 2026-10-25 explicitly requires diagnosis and corrective runs after the failed
  first pass. A failure is evidence, not an exhaustion/stopping rule. Keep failed
  runs unchanged and identify each corrective recipe and its reason separately.
  Do not silently retry unchanged failures or search random seeds for nicer results.
- B07: Compare untextured front, side, back, 45-degree and rotatable geometry
  with the selected source and the Meshy quality target. Judge neck length/lean, neck bulge, hump, chest/sternum, abdomen,
  flanks, whole-body proportions, invented anatomy, detached parts and continuity.
  Sheeptaur requires exactly four animal legs. The user's six-leg finding on the
  Hi3DGen side view is a primary anatomical failure, not merely wool detail or a
  cosmetic defect. An incorrect limb count rejects the fitting base regardless
  of its aggregate visual score.
  The user subsequently accepted the upper-human-back wool on TripoSG's
  `native-scheduler-sheep-v7` as a possible improvement and said the rest looks
  fine. Keep that exact result as a visually accepted design candidate; do not
  require removal of its upper-back wool. Record source-drawing differences
  separately from the user's desired design. This does not establish topology,
  actual garment fitting or runtime acceptance. Any remaining limb-count claim
  must distinguish a haunch and its lower foot from separate legs.
  No candidate is eligible solely from a pleasing textured front view.
- B08: The preparation pause was lifted by the user's 2026-10-25 resume.
  Setup/import checks do not establish successful generation, topology,
  source fidelity or memory compliance. Required native build/gated-access gaps
  remain explicit blockers to a ready-to-run claim.

- B09: An independent agent reviews every produced conversion, with explicit
  scores for silhouette/proportions (30), anatomical volumes (30), continuity
  and novel-angle coherence (25), and unwanted/invented geometry (15). Report
  the total out of 100, defects, confidence, and likely skilled refinement hours
  as a range. These are estimates, not a cash quote. Unseen source surfaces are
  uncertain rather than measured truth. No mesh means unscorable, not a fidelity
  score of zero. A failed resource run cannot win on quality.
- B10: Rank usable human results first. Then run resource-compliant candidates
  on male-standard Sheeptaur and Dromad; include close challengers when this can
  resolve the ranking. If no human result is usable, still test a successful
  generator on the two species to distinguish a human-fixture failure from a
  general failure. Equal-quality choices favor less refinement, then resource
  headroom and elapsed generation time. Record setup failures separately from
  actual model OOM/quality failures; repair deterministic adapter defects without
  misrepresenting them as extra sampled generations.
- B11: Select one default generator for new body shapes by the equal-weight
  average of the existing human, Sheeptaur and Dromad benchmark scores. Select
  at most one fallback generator, invoked only if the primary fails execution
  (crash, allocation failure or no exported mesh). Do not benchmark each new
  shape or choose generators per species. A successful output with repairable
  defects goes through sculpt correction and independent review; quality alone
  does not invoke fallback. Preserve raw scores and artifact rejection findings;
  choosing a generator does not approve each raw mesh for clothing. Candidates
  without all three completed fixture scores have no comparable average; do not
  invent zero scores or launch additional tests merely to fill that table. Use
  repair effort, resource requirements and measured time to resolve close choices.

Execution remains inside the existing ACTIVE Stage 1. The benchmark experiment
is COMPLETE as reconciled in the recovery report and selection record; this does
not close the parent authoring stage. The original setup evidence is immutable
historical preparation proof. Current
trial authorization, input hashes, settings, results, access blockers, independent
review and rankings belong to the new trial manifest/report. No later game stage
is opened by this experiment. The final choice uses front-only TripoSG as the
default for every new shape and three-view ReconViaGen as the sole execution-
failure fallback, following B11 and the subsequent explicit selection instruction.
This supersedes the earlier per-body recommendation. Required sculpt cleanup and
actual garment fitting remain authoring
work, not completed benchmark acceptance claims.

## Remaining candidates resumed — 2026-10-26

PoC CLOSED by the user's 2026-10-26 instruction after the remaining tests and
quantization search. Retain TripoSG as the primary and ReconViaGen v0.5 as the
sole execution-failure fallback under B11. No further benchmark or Hi3D tuning
is pending in this PoC. A release-only check for lighter Hi3D versions in about
one week is a separate follow-up; it does not reopen testing or authorize model
replacement. Preserve inputs, artifacts, measurements and independent reviews.
This closure does not claim production mesh approval or close the parent
authoring stage.

The user authorized testing the two remaining models: TRELLIS.2 FP8 and the
distinct Hi3D v1.0 refinement model. This remains an authoring experiment;
no game rollout, new generator matrix or production conversion is authorized.
E: is unavailable for maintenance: use C: project sources and D: runtime,
scratch and outputs only. Do not read, write or launch tools from E:.

Compact execution plan within authoring Stage1:

1. TRELLIS.2 follow-up — COMPLETE. Run the missing male-standard Sheeptaur and
   Dromad fixtures with the successful human recipe, native named three-view
   conditioning, seed42, FP8 bounded loading and finished-flow retirement.
   Preserve B01–B10 measurements, eight neutral views, independent review and
   refinement-hour estimates. Reconcile the resulting three-fixture average
   against the existing default/fallback policy without hiding raw defects.
   Verified outcome: both missing meshes exported and independently reviewed;
   human69, Sheeptaur66, Dromad58, average64.3. User rejects raw Sheeptaur;
   Dromad is not fit-ready. TripoSG/default and ReconViaGen/fallback remain.
   Exact meshes, measurements, continuation lineage and reviews are reconciled
   in `evidence/limbless-pilot-v1/3d-benchmark-recovery-v1/FOLLOWUP-20261026.md`.
2. Hi3D v1.0 refinement — COMPLETE. Pin official source/weights and determine
   local compatibility. Refine the retained TripoSG human mesh using its bound
   front drawing first, then the corresponding Sheeptaur and Dromad meshes to
   assess transfer. Use the same measured 10GB RAM/VRAM profile, seed42 where
   supported, and the lowest documented native extraction tier initially.
   Compare neutral before/after geometry, topology/anatomy, resource use and
   estimated remaining refinement effort. Explicitly label its actual image
   support; a single-reference refinement is not joint three-view generation.
   Repair deterministic setup failures and preserve their evidence. An actual
   external platform/resource blocker must identify the unsatisfied criterion.
   Verified outcome: native512 human, Sheeptaur and Dromad refinements exported
   and were independently reviewed against the bound coarse meshes and all
   three drawings. No net reduction in clothing-fitting cleanup was established;
   all raw refinements remain rejected. Human1024 completed sampling after the
   RAM cap was removed, but native VAE decoding exceeded the retained VRAM cap,
   including fresh VAE-only decoding. No1024 final mesh or quality score exists.
   Public INT8/INT4/W8A8 releases target Apple silicon and retain the FP32 VAE;
   the CUDA-named ConvRot repository contains no weights. No usable Windows
   NVIDIA quantized release was verified. This closes the measured experiment,
   not higher-resolution execution or fitting acceptance. Full bindings, source
   pins, telemetry, failure coverage and review evidence are reconciled in
   `evidence/limbless-pilot-v1/hi3d-v1-followup/REPORT.md`.

Acceptance is measured output and reviewed shape quality for both routes, or
an evidenced unresolved execution blocker after available corrective work.
Imports/downloads alone do not establish successful tests. The Hi3D refinement
scores remain separate from coarse-generator averages. No new blanket uncapped
authorization is inferred from the older ReconViaGen Sheeptaur exception.

### Latest resource instruction — 2026-10-26

The user explicitly replaced the RAM cap for the remaining tests: "Since we have
so much RAM free, enforce only the VRAm." Subsequent attempts have no native job
commitment or resident-RAM limit. Continue measuring RAM, preserve process-tree
ownership and sequential execution, and retain the 10,000,000,000-byte sampled
dedicated-VRAM limit and existing allocator guard. Record this as a distinct
VRAM-only profile; do not relabel historical 10GB/10GB attempts or mix their
resource-compliance claims. Hi3D1024 continues from its exact saved first pass
using native unmodified LayerNorm; the bounded-norm diagnostic remains preserved.

## Authorized uncapped Sheeptaur extension — 2026-10-25

The user explicitly requested another ReconViaGen Sheeptaur attempt with the RAM
and VRAM limits removed. For this extension only, omit native job commitment and
resident limits, sampled GPU breach termination and PyTorch allocator-fraction
caps. Keep process-tree ownership, live measurement, sequential execution and
preserved logs. Physical host/GPU capacity still applies. The original capped
benchmark and rankings remain historical evidence; label the new attempts
`resource_profile: uncapped` and report them separately.

Within the existing ACTIVE authoring Stage1, the extension is COMPLETE. Required
outcome: resume the exact failed coarse latent under the uncapped profile; if it
exports, continue the full native1024 hybrid with the same three views, settings,
weights and RNG lineage; render/review every new conversion, then record quality,
measured resources, outcome and the resulting Sheeptaur recommendation. Preserve
actual failures and diagnose setup defects. No garment/game rollout is authorized.

Outcome: the same retained latent decoded at13.88GB private RAM/11.15GB sampled
dedicated GPU, and the full native hybrid exported. Final independent review60/100
rejects six legs instead of four. The uncapped experiment is complete, but that
mesh is not accepted for fitting. The model-wide default/fallback policy is B11;
the uncapped result contributes its actual60/100 to ReconViaGen's three-fixture
average without changing its raw anatomical rejection or the original10GB table.
