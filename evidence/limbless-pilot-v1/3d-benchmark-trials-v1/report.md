# 3D reconstruction trial report v1

**BLOCKED: no candidate can yet be selected.** Three accessible candidates were
tested sequentially on the exact same human male standard front image. None
exported geometry. Four more candidates could not start because their official
gated dependencies still return 401. The full comparison is incomplete.

| Candidate | Trial seconds | Sampled private GB | Sampled resident GB | Sampled dedicated GPU GB | Outcome |
|---|---:|---:|---:|---:|---|
| triposr | 142.9 | 9.17 | 4.16 | 3.44 | No mesh |
| triposg | 133.8 | 2.31 | 1.55 | 0.30 | No mesh |
| hi3dgen | 88.1 | 9.88 | 6.67 | 5.20 | No mesh |

GB is decimal. Times cover launch, imports, loading and attempted export, not
just inference. Hi3DGen also had a 129.4-second failed pre-inference import setup
attempt, retained separately; the displayed 88.1-second trial follows that repair.
Cold/warm import caches differ. These failed paths do not support an efficiency
ranking. Sampled maxima are not exhaustive peaks.

- **TripoSR:** generated a latent scene, then CUDA allocation failed during
  torchmcubes extraction at the standard 256 resolution. No exported mesh.
- **TripoSG:** Windows access violation in safetensors loading before generation.
  Exact cause remains unresolved; this does not establish poor geometry.
- **Hi3DGen:** the staging filter initially omitted NiRNE's actual `.bin` weights
  and custom code. These were downloaded at the original pin. An old Diffusers
  import was bound to the same current class. It produced a normal map, then
  crashed initializing the geometry model near the native commitment ceiling.
  A normal map is not a 3D conversion, and crash cause is not conclusively isolated.
- **SPAR3D:** official model checkpoint access returns 401.
- **Pixal3D / TRELLIS.2 FP8 / ReconViaGen v0.5:** mandatory official DINOv3 access
  returns 401. Pixal's stock background model also returns 401, although the source
  alpha branch would not need background removal. No mirror bypass was used.

The requested independent agent inspected the actual logs, result records and
file inventories. Its [review](review-human-outcomes.json) accepts no conversion.
Fidelity scores and refinement-hour estimates are **null**, since there is no mesh
to inspect. There is no justified winner or refinement-cost comparison.

The 10 GB RAM and dedicated-VRAM ceilings were unchanged. The Windows Job limit
reads back 9,899,999,232 bytes after page rounding; GPU counters sampled owned
processes every 100 ms, with an additional 9.5 GB PyTorch allocator budget. This is
not a hard driver-level VRAM quota. The audit discovered that raw Windows job
peak can count a rejected request: a 200 MB VirtualAlloc returned NULL/error1455
under an 81 MB cap, private bytes stayed 10.8 MB, yet raw job peak reported 213 MB.
Thus TripoSG's raw 13.85 GB counter is not proof of a successful 13.85 GB commitment.
Raw counters, private/resident samples, GPU samples and errors are retained
separately in the [verification](verification.json).

**Sheeptaur and Dromad have not started.** Their exact source views are bound and
hashed, but no successful human generator is available for the transfer comparison.
Scoring, ranking and species follow-through remain blocked. Official access to
the remaining checkpoints, or a separately recorded low-memory loading/extraction
recipe and new trial, would make further comparison actionable. These results
do not prove that the models universally require more memory or produce poor shapes.

Durable raw evidence:
`D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/`.
All recorded model process trees have exited. No inference server, game rollout,
or production sprite replacement was performed. Existing Stage 1 remains unfinished.
