# Resumed model trials

Benchmark status: BLOCKED, inside existing unfinished Stage 1. User resumed local tests on 2026-10-25.
Human male standard is first, with matching side/back reserved for evaluation.
Then rank and test Sheeptaur/Dromad male standard where successful candidates
can resolve transfer uncertainty. No game stage or production art is changed.

The independent reviewer `benchmark_conversion_review` is launched with inherited
main model and requested Low reasoning. It will score produced untextured geometry
and estimate refinement hours. Missing meshes remain unscorable.

Current evidence: `manifest.json`, `access.json`, `nirne-staging-repair.json` and
`allocation-audit/audit.json`. Raw per-attempt logs and samples remain under
`D:/Tools/RimQud/3d-benchmark-v1/trials-20261025`.

- TripoSR human: failed mesh extraction with allocation error; no mesh.
- TripoSG human: Windows access violation while safetensors loads; no inference
  result. This is a loading failure, not a fidelity rejection.
- Hi3DGen human: normal map produced, then geometry-model initialization crashed.
  NiRNE staging filter and old Diffusers import binding were repaired first;
  both setup logs remain preserved. No mesh exported.
- SPAR3D: external checkpoint-access blocker, official HEAD returns401.
- Pixal3D, TRELLIS.2 FP8, ReconViaGen: external DINOv3-access blocker, official
  HEAD returns401. No unofficial gated-weight mirror is used.

Resource limits remain10,000,000,000 bytes each. New audit found raw Windows job
peak can include denied allocations; it does not demonstrate actual peak private
memory by itself. The native limit readback confirms the9.9GB cap after page
rounding. Sampled resident/private and GPU peaks remain separate observations.

Independent failed-outcome review and evidence reconciliation are delivered in
`review-human-outcomes.json`, `verification.json` and `report.md`. No conversion
is approved; scores and refinement estimates are null. All trial process trees
have exited. The three accessible human trials failed, and four candidates remain
blocked by official gated access.

Outstanding B07/B09/B10 acceptance: exported geometry, anatomical scores,
refinement estimates, ranking and species follow-through. A successful accessible
generator under the limits, or official access to the remaining checkpoints plus
successful generation, resolves these dependencies. The full comparison and
overall Stage 1 are incomplete. No production replacement or game stage began.
