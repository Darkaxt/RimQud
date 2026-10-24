# Single-image body reconstruction benchmark

Authoritative scope: user instructions of 2026-10-24 and resume of 2026-10-25. This is a Stage 1
authoring experiment under `limbless-pilot-spec.md`, not a game release.

## Objective and stopping boundary

Run one sequential generation per candidate and selected body, starting with the
base human template. Rank the human results, then test Sheeptaur and Dromad to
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
or a different checkpoint. A gated dependency needs the user's existing access;
do not accept terms on their behalf or use an unofficial mirror to bypass access.

## Acceptance criteria

- B01: Preserve and hash one exact RGBA front image per selected body, with matching
  side/back drawings, when available, reserved for evaluation only. Human male
  standard is the first fixture; use the existing approved body assets unchanged.
  Do not feed side/back to inference. Every candidate gets the same front for
  that body. The historical Meshy input remains `inputs/meshy-front.png` (640x640), SHA256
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
  recorded accounting headroom; retain the raw OS job peak measurement. The real
  allocation-denial audit found that this raw peak can include denied requests;
  do not equate it with successfully committed RAM. Report this limitation and
  the sampled private/resident figures alongside allocation failures.
- B05: Audit PID scoping, child lifetime, pre-start job assignment, synthetic
  memory-denial behavior, recording and fail-closed missing-counter behavior.
  Synthetic audit uses small allocations and no GPU/model workload.
- B06: Preserve one attempt per candidate/body pair, seed 42 where supported, selected
  quality/offload settings and the exact preprocessing recipe. A failed/OOM run
  counts as that candidate's attempt; no silent retries or seed searching.
- B07: Compare untextured front, side, back, 45-degree and rotatable geometry
  with the selected source and the Meshy quality target. Judge neck length/lean, neck bulge, hump, chest/sternum, abdomen,
  flanks, whole-body proportions, invented anatomy, detached parts and continuity.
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

Execution remains inside the existing ACTIVE Stage 1. The benchmark is ACTIVE;
the original setup evidence is immutable historical preparation proof. Current
trial authorization, input hashes, settings, results, access blockers, independent
review and rankings belong to the new trial manifest/report. No later game stage
is opened by this experiment.
