# Single-image body reconstruction benchmark

Authoritative scope: user instructions of 2026-10-24. This is a Stage 1
authoring experiment under `limbless-pilot-spec.md`, not a game release.

## Objective and stopping boundary

Prepare a reproducible environment for one sequential generation per candidate
from the same front image used in the Meshy comparison. Select by actual
anatomical geometry and resource use, not texture or polygon count. The quality
target is the coherent, rotatable body seen in the Meshy website: intermediate
angles should still communicate the same anatomy rather than a silhouette shell.
Current
authorization stops BEFORE model initialization, inference, UI/server startup,
or a benchmark run. Dependency installation, static inspection and small
synthetic tests of the measuring tool are preparation, not model trials.

The candidates are TripoSG, Pixal3D, SPAR3D, Hi3DGen, TripoSR,
ReconViaGen v0.5 and optimized TRELLIS.2 FP8. Hunyuan is excluded under its
published EU licence restriction. Do not silently substitute hosted inference
or a different checkpoint. A gated dependency needs the user's existing access;
do not accept terms on their behalf or use an unofficial mirror to bypass access.

## Acceptance criteria

- B01: Preserve and hash one exact original RGBA front image, with matching
  side/back drawings, when available, reserved for evaluation only. Confirm its identity against the actual
  Meshy attachment before inference. Do not feed side/back to this experiment.
  The retrieved original is `inputs/meshy-front.png` (640x640), SHA256
  `07759ce53e80908009ac43ab7832925466f6034e855c22f38b4746cb498fad5d`.
  It already has a short neck; the longer-neck local Dromad variant is not an
  exact reconstruction target for this benchmark. See the input-binding record.
- B02: Pin source revisions, runtime/package versions, model identifiers and
  downloaded weight revisions. Use project-owned persistent storage on D: and
  scoped installation scratch; preserve unrelated work and global runtimes.
- B03: One workload at a time. Limit each workload and descendants to
  **10,000,000,000 bytes** of RAM and the same amount of dedicated GPU memory
  (decimal 10 GB, stricter than 10 GiB). Record private committed memory,
  resident working sets, dedicated/shared GPU use, duration, exit and outputs.
  Account for model loading and export, not just the forward pass.
- B04: Use a Windows Job Object for native descendant ownership and hard
  job-wide committed-memory enforcement. Report working-set sums separately;
  shared resident pages can be counted more than once. Supervise dedicated GPU
  memory through Windows GPU Process Memory counters. This is sampled
  observation/termination, NOT an instantaneous hard VRAM quota. Never call a
  sampled maximum an exhaustive GPU high-water mark. Missing measurement is
  unknown, not zero. No unsupported claim of guaranteed sub-sample VRAM control.
  Configure the native job commitment threshold below the user ceiling, with
  recorded accounting headroom; retain the actual OS job high-water measurement.
- B05: Audit PID scoping, child lifetime, pre-start job assignment, synthetic
  memory-denial behavior, recording and fail-closed missing-counter behavior.
  Synthetic audit uses small allocations and no GPU/model workload.
- B06: Preserve one result per candidate, seed 42 where supported, selected
  quality/offload settings and the exact preprocessing recipe. A failed/OOM run
  counts as that candidate's attempt; no silent retries or seed searching.
- B07: Compare untextured front, side, back, 45-degree and rotatable geometry
  with Meshy. Judge neck length/lean, neck bulge, hump, chest/sternum, abdomen,
  flanks, whole-body proportions, invented anatomy, detached parts and continuity.
  No candidate is eligible solely from a pleasing textured front view.
- B08: Pause after preparation. Do not launch any candidate until the user
  resumes. Setup/import checks do not establish successful generation, topology,
  source fidelity or memory compliance. Required native build/gated-access gaps
  remain explicit blockers to a ready-to-run claim.

Preparation is the only current implementation work. Actual generation and
selection are NOT STARTED and require the user's requested resume. Full visual
acceptance and any production replacement remain outside preparation acceptance.
