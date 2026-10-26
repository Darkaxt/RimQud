# Three-view reconstruction benchmark — COMPLETE

Stage1 remains ACTIVE. These are experimental reconstructions, not approved production fitting meshes. The user-adjusted TripoSG Sheeptaur is accepted as an experimental authoring candidate; ready garment fitting and production approval remain unverified.

TripoSG is the universal default: human79, Sheeptaur79, Dromad72 average76.7/100. ReconViaGen is the sole execution-failure fallback:82,60,77 average73.0/100. Hi3DGen averages60.3 and Pixal3D58.0. The previous per-body recommendation is superseded. TripoSG also has lower average estimated cleanup effort and shorter observed execution times than ReconViaGen in these fixtures.

Generator selection is not approval of any raw mesh. TripoSG Dromad and ReconViaGen Sheeptaur still require correction before fitting; the six-leg artifact remains rejected as-is. No estimate is reduced or score raised on the assumption that removing legs will be easy. TripoSG is front-only; ReconViaGen uses three views and required an uncapped Sheeptaur continuation at13.88GB private RAM/11.15GB sampled dedicated GPU. This aggregate compares tested authoring utility across protocols, not same-protocol10GB compliance. Original budgeted rankings remain separate. Resource limits and any future exceptions remain governed by their actual task authorization. Candidates without all three fixture results have no comparable average; no extra inference is requested. Scores and refinement hours are subjective estimates, not production readiness or measured repair costs.

| Generator | Human | Sheeptaur | Dromad | Mean /100 | Mean estimated cleanup |
|---|---:|---:|---:|---:|---|
| triposg | 79 | 79 | 72 | 76.7 | 2.3-5.3 h |
| reconviagen-v05 | 82 | 60 | 77 | 73.0 | 3.7-7.7 h |
| trellis2-fp8 | 69 | 66 | 58 | 64.3 | 5.7-11.7 h |
| hi3dgen | 68 | 61 | 52 | 60.3 | 5.3-10.0 h |
| pixal3d | 79 | 24 | 71 | 58.0 | 6.3-12.3 h |

Run TripoSG by default for every new body shape, then correct and review its output. Use only ReconViaGen as fallback for primary execution failure. No per-shape benchmark matrix, per-species generator selection or new seed/model search is introduced.

Primary execution failure only: crash, allocation failure or no exported mesh. Preserve diagnostics. A successfully exported mesh with repairable anatomy/surface defects receives sculpt correction and independent review; it does not trigger another model comparison or quality-based fallback.

Aggregate includes the authorized uncapped ReconViaGen Sheeptaur full export. It is separate from the original budgeted table below; fixture rejection findings remain unchanged.

| Body | Model / protocol | Score | Refinement | Private RAM / dedicated VRAM* | Time |
|---|---|---:|---|---|---:|
| human | reconviagen-v05 / native_three_view_full_mesh_hybrid1024_cascade | 82 | 2–5 h | 9.90 / 7.70 GB | 584.2s |
| human | pixal3d / native_posed_three_view_estimated_cameras | 79 | 3–6 h | 9.84 / 6.31 GB | 271.0s |
| human | triposg / single_image_baseline | 79 | 2–5 h | 9.86 / 6.97 GB | 122.2s |
| human | trellis2-fp8 / native_named_three_view | 69 | 3–7 h | 8.20 / 3.30 GB | 125.5s |
| human | hi3dgen / native_multi_image | 68 | 4–8 h | 9.82 / 7.83 GB | 187.2s |
| human | triposr / single_image_baseline | 38 | 8–16 h | 7.39 / 3.44 GB | 121.8s |
| human | spar3d / single_image_baseline | 35 | 8–16 h | 9.78 / 7.33 GB | 58.5s |
| human | spar3d / experimental_native_core_posed_multi_image | 31 | 8–16 h | 9.84 / 7.40 GB | 153.2s |
| sheeptaur | triposg / single_image_baseline | 79 | 2–5 h | 8.23 / 4.79 GB | 202.5s |
| sheeptaur | trellis2-fp8 / native_named_three_view | 66 | 6–12 h | 9.87 / 6.04 GB | 310.6s |
| sheeptaur | hi3dgen / native_multi_image | 61 | 6–12 h | 9.89 / 7.84 GB | 179.6s |
| sheeptaur | spar3d / single_image_baseline | 31 | 12–24 h | 9.79 / 7.33 GB | 124.3s |
| sheeptaur | pixal3d / native_posed_three_view_estimated_cameras | 24 | 12–24 h | 9.54 / 5.95 GB | 243.8s |
| dromad | reconviagen-v05 / native_three_view_full_mesh_hybrid1024_cascade | 77 | 3–6 h | 9.87 / 7.40 GB | 458.1s |
| dromad | triposg / single_image_baseline | 72 | 3–6 h | 7.39 / 4.79 GB | 175.9s |
| dromad | pixal3d / native_posed_three_view_estimated_cameras | 71 | 4–7 h | 9.51 / 5.95 GB | 200.8s |
| dromad | trellis2-fp8 / native_named_three_view | 58 | 8–16 h | 8.23 / 3.31 GB | 164.7s |
| dromad | hi3dgen / native_multi_image | 52 | 6–10 h | 7.80 / 5.20 GB | 160.8s |

*Sampled process-tree maxima; dedicated VRAM is not an instantaneous hard quota. Native private-commit enforcement and all-descendant exit were checked. Raw OS job peak can include denied allocations. Times include the parent run when decoding continued a saved latent; earlier exploratory repairs are recorded separately.

DINOv3: authenticated official checkpoint access confirmed and CLI download independently size/SHA256 verified. The shared access blocker is resolved; native complete-model exports are included below. SPAR3D: official checkpoint independently hash-verified and human geometry exported under both recorded protocols. Failed runs remain in manifest.json and their persistent directories.

Earlier TripoSG fragment outputs used a generic scheduler instead of the checkpoint-declared custom scheduler, whose flow update has the opposite sign. Those artifacts and reviews are preserved, but excluded from model-quality ranking. The corrected scheduler is verified by triposg-scheduler-audit.json; the table includes fresh corrected runs.

## Human — reconviagen-v05

Protocol: native_three_view_full_mesh_hybrid1024_cascade. Score: 82/100.

[Mesh GLB](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/reconviagen-v05/release-decoder-hybrid-v6/artifact/mesh.glb>) · [Rotatable Blender inspection](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/reconviagen-v05/release-decoder-hybrid-v6/artifact/inspection.blend>)

Accept as a promising volumetric experimental authoring candidate. Not a ready garment-fitting or production-approved sculpt: groin spikes, relief artifacts and some anatomical proportion cleanup remain.

[Independent source-fidelity review](<C:/Users/darka/Documents/Projects/RimQud/evidence/limbless-pilot-v1/3d-benchmark-recovery-v1/review-human-reconviagen-full-hybrid.json>)

![Front geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/reconviagen-v05/release-decoder-hybrid-v6/artifact/proof/azimuth-270.png>)

![Oblique geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/reconviagen-v05/release-decoder-hybrid-v6/artifact/proof/azimuth-315.png>)

Source views: [south](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/human/body-south.png>) · [east](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/human/body-east.png>) · [north](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/human/body-north.png>)

## Human — pixal3d

Protocol: native_posed_three_view_estimated_cameras. Score: 79/100.

[Mesh GLB](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/pixal3d/retire-cpu-offload-three-view-v6/artifact/mesh.glb>) · [Rotatable Blender inspection](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/pixal3d/retire-cpu-offload-three-view-v6/artifact/inspection.blend>)

Accept as a volumetric experimental candidate; not ready for garment fitting without surface/anatomical cleanup, particularly abdomen, groin and pelvic seams.

[Independent source-fidelity review](<C:/Users/darka/Documents/Projects/RimQud/evidence/limbless-pilot-v1/3d-benchmark-recovery-v1/review-human-pixal3d-native-mv.json>)

![Front geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/pixal3d/retire-cpu-offload-three-view-v6/artifact/proof/azimuth-090.png>)

![Oblique geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/pixal3d/retire-cpu-offload-three-view-v6/artifact/proof/azimuth-315.png>)

Source views: [south](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/human/body-south.png>) · [east](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/human/body-east.png>) · [north](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/human/body-north.png>)

## Human — triposg

Protocol: single_image_baseline. Score: 79/100.

[Mesh GLB](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/triposg/native-scheduler-baseline-v6/artifact/mesh.glb>) · [Rotatable Blender inspection](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/triposg/native-scheduler-baseline-v6/artifact/inspection.blend>)

Rejected as a ready clothing-fitting base; promising refinable candidate with coherent source-like torso volume, but posterior artifacts and chest/shoulder corrections remain necessary.

[Independent source-fidelity review](<C:/Users/darka/Documents/Projects/RimQud/evidence/limbless-pilot-v1/3d-benchmark-recovery-v1/review-human-triposg-native-scheduler.json>)

![Front geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/triposg/native-scheduler-baseline-v6/artifact/proof/azimuth-270.png>)

![Oblique geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/triposg/native-scheduler-baseline-v6/artifact/proof/azimuth-315.png>)

Source views: [south](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/human/body-south.png>) · [east](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/human/body-east.png>) · [north](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/human/body-north.png>)

## Human — trellis2-fp8

Protocol: native_named_three_view. Score: 69/100.

[Mesh GLB](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/trellis2-fp8/retire-flows-three-view-v4/artifact/mesh.glb>) · [Rotatable Blender inspection](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/trellis2-fp8/retire-flows-three-view-v4/artifact/inspection.blend>)

Accept as a refinable experimental torso candidate, not a ready fitting sculpt. Full anatomical volume is present, but unsupported sheets/loops, nodules, groin spikes and sharp seams require resolution.

[Independent source-fidelity review](<C:/Users/darka/Documents/Projects/RimQud/evidence/limbless-pilot-v1/3d-benchmark-recovery-v1/review-human-trellis2-fp8-three-view.json>)

![Front geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/trellis2-fp8/retire-flows-three-view-v4/artifact/proof/azimuth-270.png>)

![Oblique geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/trellis2-fp8/retire-flows-three-view-v4/artifact/proof/azimuth-315.png>)

Source views: [south](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/human/body-south.png>) · [east](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/human/body-east.png>) · [north](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/human/body-north.png>)

## Human — hi3dgen

Protocol: native_multi_image. Score: 68/100.

[Mesh GLB](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/hi3dgen/isolated-decode-mv-v7/artifact/mesh.glb>) · [Rotatable Blender inspection](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/hi3dgen/isolated-decode-mv-v7/artifact/inspection.blend>)

Rejected as a ready clothing-fitting sculpt. Usable as a volumetric starting point after substantial anatomy correction; improved depth/detail alone does not satisfy source fidelity.

[Independent source-fidelity review](<C:/Users/darka/Documents/Projects/RimQud/evidence/limbless-pilot-v1/3d-benchmark-recovery-v1/review-human-hi3dgen.json>)

![Front geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/hi3dgen/isolated-decode-mv-v7/artifact/proof/azimuth-270.png>)

![Oblique geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/hi3dgen/isolated-decode-mv-v7/artifact/proof/azimuth-315.png>)

Source views: [south](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/human/body-south.png>) · [east](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/human/body-east.png>) · [north](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/human/body-north.png>)

## Human — triposr

Protocol: single_image_baseline. Score: 38/100.

[Mesh GLB](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/triposr/cpu-surface-v2/artifact/mesh.glb>) · [Rotatable Blender inspection](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/triposr/cpu-surface-v2/artifact/inspection.blend>)

Rejected as a fitting sculpt: recognisable front relief, not coherent rotatable source anatomy

[Independent source-fidelity review](<C:/Users/darka/Documents/Projects/RimQud/evidence/limbless-pilot-v1/3d-benchmark-recovery-v1/review-human-triposr.json>)

![Front geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/triposr/cpu-surface-v2/artifact/proof/azimuth-000.png>)

![Oblique geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/triposr/cpu-surface-v2/artifact/proof/azimuth-315.png>)

Source views: [south](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/human/body-south.png>) · [east](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/human/body-east.png>) · [north](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/human/body-north.png>)

## Human — spar3d

Protocol: single_image_baseline. Score: 35/100.

[Mesh GLB](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/spar3d/native-front-baseline-v2/artifact/mesh.glb>) · [Rotatable Blender inspection](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/spar3d/native-front-baseline-v2/artifact/inspection.blend>)

**User assessment: rejected.** Reject this exact human conversion as a usable 3D authoring candidate. The side-on geometry is a nearly flat cutout rather than the required volumetric torso.

[User rejection](<C:/Users/darka/Documents/Projects/RimQud/evidence/limbless-pilot-v1/3d-benchmark-recovery-v1/user-human-spar3d-rejection.json>)

Reject this native single-image artifact: successful mesh export remains a near-flat torso silhouette, not a usable anatomical authoring/fitting base.

[Current independent design assessment](<C:/Users/darka/Documents/Projects/RimQud/evidence/limbless-pilot-v1/3d-benchmark-recovery-v1/review-human-spar3d-native-front-b09-v2.json>)

![Front geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/spar3d/native-front-baseline-v2/artifact/proof/azimuth-090.png>)

![Oblique geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/spar3d/native-front-baseline-v2/artifact/proof/azimuth-315.png>)

Source views: [south](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/human/body-south.png>) · [east](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/human/body-east.png>) · [north](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/human/body-north.png>)

## Human — spar3d

Protocol: experimental_native_core_posed_multi_image. Score: 31/100.

[Mesh GLB](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/spar3d/joint-core-mv-v1/artifact/mesh.glb>) · [Rotatable Blender inspection](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/spar3d/joint-core-mv-v1/artifact/inspection.blend>)

**User assessment: rejected.** Reject this experimental three-view human conversion as a usable 3D authoring candidate. Both SPAR3D human protocols fail the required volumetric reconstruction.

[User rejection](<C:/Users/darka/Documents/Projects/RimQud/evidence/limbless-pilot-v1/3d-benchmark-recovery-v1/user-human-spar3d-joint-rejection.json>)

Reject this experimental joint-core artifact: thin-sheet geometry is not a usable anatomical authoring foundation.

[Current independent design assessment](<C:/Users/darka/Documents/Projects/RimQud/evidence/limbless-pilot-v1/3d-benchmark-recovery-v1/review-human-spar3d-joint-core-b09-v2.json>)

![Front geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/spar3d/joint-core-mv-v1/artifact/proof/azimuth-270.png>)

![Oblique geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/spar3d/joint-core-mv-v1/artifact/proof/azimuth-315.png>)

Source views: [south](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/human/body-south.png>) · [east](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/human/body-east.png>) · [north](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/human/body-north.png>)

## Sheeptaur — triposg

Protocol: single_image_baseline. Score: 79/100.

[Mesh GLB](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/sheeptaur/triposg/native-scheduler-sheep-v7/artifact/mesh.glb>) · [Rotatable Blender inspection](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/sheeptaur/triposg/native-scheduler-sheep-v7/artifact/inspection.blend>)

**User visual assessment: retain this design candidate, including its upper-back wool.** The earlier independent review is historical. Its mandatory upper-back-wool removal recommendation is superseded by this user preference. Additional underside views show four distinct feet and clarify the rear haunch-to-foot continuity; the earlier six-limb-mass hard rejection is withdrawn for this exact mesh. See sheeptaur-triposg-leg-clarification.json. A current independent assessment must reflect both corrections.

[User design acceptance](<C:/Users/darka/Documents/Projects/RimQud/evidence/limbless-pilot-v1/3d-benchmark-recovery-v1/user-sheeptaur-triposg-design-acceptance.json>)

Accept current user-adjusted appearance as an experimental authoring candidate. Withdraw prior six-leg rejection and back-wool removal requirement. Ready garment-fitting and production suitability remain unverified, rather than visually rejected.

[Current independent design assessment](<C:/Users/darka/Documents/Projects/RimQud/evidence/limbless-pilot-v1/3d-benchmark-recovery-v1/review-sheeptaur-triposg-design-v2.json>)

![Front geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/sheeptaur/triposg/native-scheduler-sheep-v7/artifact/proof/azimuth-270.png>)

![Oblique geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/sheeptaur/triposg/native-scheduler-sheep-v7/artifact/proof/azimuth-315.png>)

Source views: [south](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/sheeptaur/body-south.png>) · [east](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/sheeptaur/body-east.png>) · [north](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/sheeptaur/body-north.png>)

## Sheeptaur — trellis2-fp8

Protocol: native_named_three_view. Score: 66/100.

[Mesh GLB](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/sheeptaur/trellis2-fp8/isolated-decode-v6/artifact/mesh.glb>) · [Rotatable Blender inspection](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/sheeptaur/trellis2-fp8/isolated-decode-v6/artifact/inspection.blend>)

Accept as a coarse experimental fitting-base candidate because rotatable torso/quadruped volume and four principal animal legs are visually recoverable. Invented human arms, chest strips and plated wool require substantial removal/resculpting before fitting use.

[Independent source-fidelity review](<C:/Users/darka/Documents/Projects/RimQud/evidence/limbless-pilot-v1/3d-benchmark-recovery-v1/review-sheeptaur-trellis2-fp8-followup.json>)

![Front geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/sheeptaur/trellis2-fp8/isolated-decode-v6/artifact/proof/azimuth-270.png>)

![Oblique geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/sheeptaur/trellis2-fp8/isolated-decode-v6/artifact/proof/azimuth-315.png>)

Source views: [south](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/sheeptaur/body-south.png>) · [east](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/sheeptaur/body-east.png>) · [north](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/sheeptaur/body-north.png>)

## Sheeptaur — hi3dgen

Protocol: native_multi_image. Score: 61/100.

[Mesh GLB](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/sheeptaur/hi3dgen/sheep-no-cube-decode-v11/artifact/mesh.glb>) · [Rotatable Blender inspection](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/sheeptaur/hi3dgen/sheep-no-cube-decode-v11/artifact/inspection.blend>)

Rejected as a ready clothing-fitting sculpt. Hybrid category is recognizable, but torso proportions, animal body/leg clarity and source-specific continuity need substantial reconstruction.

[Independent source-fidelity review](<C:/Users/darka/Documents/Projects/RimQud/evidence/limbless-pilot-v1/3d-benchmark-recovery-v1/review-sheeptaur-hi3dgen.json>)

**Primary anatomy failure: six legs instead of four.** The user identified three leg positions along each side. This rejects the fitting base regardless of its aggregate score.

[User correction](<C:/Users/darka/Documents/Projects/RimQud/evidence/limbless-pilot-v1/3d-benchmark-recovery-v1/user-sheeptaur-six-leg-finding.json>)

![Front geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/sheeptaur/hi3dgen/sheep-no-cube-decode-v11/artifact/proof/azimuth-270.png>)

![Oblique geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/sheeptaur/hi3dgen/sheep-no-cube-decode-v11/artifact/proof/azimuth-315.png>)

Source views: [south](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/sheeptaur/body-south.png>) · [east](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/sheeptaur/body-east.png>) · [north](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/sheeptaur/body-north.png>)

## Sheeptaur — spar3d

Protocol: single_image_baseline. Score: 31/100.

[Mesh GLB](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/sheeptaur/spar3d/native-front-sheep-v3/artifact/mesh.glb>) · [Rotatable Blender inspection](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/sheeptaur/spar3d/native-front-sheep-v3/artifact/inspection.blend>)

Reject this artifact: thin front silhouette is not a coherent quadruped hybrid conversion or usable fitting foundation.

[Independent source-fidelity review](<C:/Users/darka/Documents/Projects/RimQud/evidence/limbless-pilot-v1/3d-benchmark-recovery-v1/review-sheeptaur-spar3d-native-front.json>)

![Front geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/sheeptaur/spar3d/native-front-sheep-v3/artifact/proof/azimuth-090.png>)

![Oblique geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/sheeptaur/spar3d/native-front-sheep-v3/artifact/proof/azimuth-315.png>)

Source views: [south](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/sheeptaur/body-south.png>) · [east](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/sheeptaur/body-east.png>) · [north](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/sheeptaur/body-north.png>)

## Sheeptaur — pixal3d

Protocol: native_posed_three_view_estimated_cameras. Score: 24/100.

[Mesh GLB](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/sheeptaur/pixal3d/native-mv-species-sheep-v7/artifact/mesh.glb>) · [Rotatable Blender inspection](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/sheeptaur/pixal3d/native-mv-species-sheep-v7/artifact/inspection.blend>)

Reject: duplicate detached-looking torso/ball and incoherent quadruped lower anatomy fail source fidelity and four-leg requirement.

[Independent source-fidelity review](<C:/Users/darka/Documents/Projects/RimQud/evidence/limbless-pilot-v1/3d-benchmark-recovery-v1/review-sheeptaur-pixal3d-native-mv.json>)

![Front geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/sheeptaur/pixal3d/native-mv-species-sheep-v7/artifact/proof/azimuth-270.png>)

![Oblique geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/sheeptaur/pixal3d/native-mv-species-sheep-v7/artifact/proof/azimuth-315.png>)

Source views: [south](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/sheeptaur/body-south.png>) · [east](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/sheeptaur/body-east.png>) · [north](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/sheeptaur/body-north.png>)

## Dromad — reconviagen-v05

Protocol: native_three_view_full_mesh_hybrid1024_cascade. Score: 77/100.

[Mesh GLB](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/dromad/reconviagen-v05/native-full-hybrid-dromad-v7/artifact/mesh.glb>) · [Rotatable Blender inspection](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/dromad/reconviagen-v05/native-full-hybrid-dromad-v7/artifact/inspection.blend>)

Accept as an experimental volumetric candidate with correct long-neck/solid-hump identity. Current incidental groin/nipple geometry and exaggerated anatomical boundaries prevent a ready-fitting claim.

[Independent source-fidelity review](<C:/Users/darka/Documents/Projects/RimQud/evidence/limbless-pilot-v1/3d-benchmark-recovery-v1/review-dromad-reconviagen-full-hybrid.json>)

![Front geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/dromad/reconviagen-v05/native-full-hybrid-dromad-v7/artifact/proof/azimuth-270.png>)

![Oblique geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/dromad/reconviagen-v05/native-full-hybrid-dromad-v7/artifact/proof/azimuth-315.png>)

Source views: [south](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/dromad/body-south.png>) · [east](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/dromad/body-east.png>) · [north](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/dromad/body-north.png>)

## Dromad — triposg

Protocol: single_image_baseline. Score: 72/100.

[Mesh GLB](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/dromad/triposg/native-scheduler-dromad-v8/artifact/mesh.glb>) · [Rotatable Blender inspection](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/dromad/triposg/native-scheduler-dromad-v8/artifact/inspection.blend>)

Rejected as a ready clothing-fitting base; promising refinable Dromad volume with actual solid hump and forward neck lean, but neck recess, exaggerated back ridge and surface artifacts remain.

[Independent source-fidelity review](<C:/Users/darka/Documents/Projects/RimQud/evidence/limbless-pilot-v1/3d-benchmark-recovery-v1/review-dromad-triposg-native-scheduler.json>)

![Front geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/dromad/triposg/native-scheduler-dromad-v8/artifact/proof/azimuth-270.png>)

![Oblique geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/dromad/triposg/native-scheduler-dromad-v8/artifact/proof/azimuth-315.png>)

Source views: [south](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/dromad/body-south.png>) · [east](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/dromad/body-east.png>) · [north](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/dromad/body-north.png>)

## Dromad — pixal3d

Protocol: native_posed_three_view_estimated_cameras. Score: 71/100.

[Mesh GLB](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/dromad/pixal3d/native-mv-species-dromad-v8/artifact/mesh.glb>) · [Rotatable Blender inspection](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/dromad/pixal3d/native-mv-species-dromad-v8/artifact/inspection.blend>)

Accept only as a refinable experimental candidate: recognizable long-neck torso with real depth, but narrow hump, neck-junction seams and panelled anatomy prevent ready-fitting status.

[Independent source-fidelity review](<C:/Users/darka/Documents/Projects/RimQud/evidence/limbless-pilot-v1/3d-benchmark-recovery-v1/review-dromad-pixal3d-native-mv.json>)

![Front geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/dromad/pixal3d/native-mv-species-dromad-v8/artifact/proof/azimuth-090.png>)

![Oblique geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/dromad/pixal3d/native-mv-species-dromad-v8/artifact/proof/azimuth-315.png>)

Source views: [south](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/dromad/body-south.png>) · [east](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/dromad/body-east.png>) · [north](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/dromad/body-north.png>)

## Dromad — trellis2-fp8

Protocol: native_named_three_view. Score: 58/100.

[Mesh GLB](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/dromad/trellis2-fp8/isolated-decode-v6/artifact/mesh.glb>) · [Rotatable Blender inspection](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/dromad/trellis2-fp8/isolated-decode-v6/artifact/inspection.blend>)

Reject raw fitting readiness. Recognizable Dromad neck/chest/torso volumes offer experimental sculpt reference utility, but interrupted surfaces and a severely asymmetric pelvic base prevent approving the current mesh for fitting.

[Independent source-fidelity review](<C:/Users/darka/Documents/Projects/RimQud/evidence/limbless-pilot-v1/3d-benchmark-recovery-v1/review-dromad-trellis2-fp8-followup.json>)

![Front geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/dromad/trellis2-fp8/isolated-decode-v6/artifact/proof/azimuth-270.png>)

![Oblique geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/dromad/trellis2-fp8/isolated-decode-v6/artifact/proof/azimuth-315.png>)

Source views: [south](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/dromad/body-south.png>) · [east](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/dromad/body-east.png>) · [north](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/dromad/body-north.png>)

## Dromad — hi3dgen

Protocol: native_multi_image. Score: 52/100.

[Mesh GLB](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/dromad/hi3dgen/dromad-phases-mv-v12/artifact/mesh.glb>) · [Rotatable Blender inspection](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/dromad/hi3dgen/dromad-phases-mv-v12/artifact/inspection.blend>)

Rejected as a ready clothing-fitting sculpt. Long-neck identity is recognizable, but the hollow hump and incorrect neck/back/chest transitions invalidate source-specific fitting geometry.

[Independent source-fidelity review](<C:/Users/darka/Documents/Projects/RimQud/evidence/limbless-pilot-v1/3d-benchmark-recovery-v1/review-dromad-hi3dgen.json>)

![Front geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/dromad/hi3dgen/dromad-phases-mv-v12/artifact/proof/azimuth-270.png>)

![Oblique geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/dromad/hi3dgen/dromad-phases-mv-v12/artifact/proof/azimuth-315.png>)

Source views: [south](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/dromad/body-south.png>) · [east](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/dromad/body-east.png>) · [north](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/dromad/body-north.png>)

# Native pipeline intermediates — excluded from final ranking

## Human — reconviagen-v05

Protocol: native_multi_image_coarse_intermediate. Score: 76/100.

[Mesh GLB](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/reconviagen-v05/surface-weights-decode-v4/artifact/mesh.glb>) · [Rotatable Blender inspection](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/reconviagen-v05/surface-weights-decode-v4/artifact/inspection.blend>)

**Intermediate only.** This is ReconViaGen's native VGGT/DINOv2 coarse geometry, not a completed full hybrid result. It is excluded from completed-candidate ranking.

**User visual assessment: promising overall volume from the supplied oblique view; pants fitting requires correction.** User considers the overall shape good enough for equipment from the supplied oblique view, with duplicated nipples and inverted genital geometry identified as defects. Conditional visual suitability for equipment from azimuth 315 only; not all-view or actual garment-fitting verification.

**Pants fitting blocker:** The inverted lower-front surface can affect garment conformance and exported shading. Correct the body surface, then inspect fitted trousers and their exported shading before accepting that use case. Preserve the raw benchmark mesh; any cleaned fitting derivative needs its own provenance and verification.

**User priority:** Retain as a lower-ranked fallback; do not spend time refining this coarse mesh. Finish observation and required review of the already-started Sheeptaur trial, then prioritize remaining stronger complete-model comparisons. Pants cleanup is conditional on choosing this mesh for that use case, not a new benchmark refinement task.

[User assessment and required cleanup](<C:/Users/darka/Documents/Projects/RimQud/evidence/limbless-pilot-v1/3d-benchmark-recovery-v1/user-human-reconviagen-coarse-assessment.json>)

Accept as a useful coarse experimental intermediate with full rotatable torso volume. Not a completed ReconViaGen candidate or ready fitting sculpt; significant incidental geometry cleanup remains.

[Independent source-fidelity review](<C:/Users/darka/Documents/Projects/RimQud/evidence/limbless-pilot-v1/3d-benchmark-recovery-v1/review-human-reconviagen-coarse.json>)

![Front geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/reconviagen-v05/surface-weights-decode-v4/artifact/proof/azimuth-270.png>)

![Oblique geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/human/reconviagen-v05/surface-weights-decode-v4/artifact/proof/azimuth-315.png>)

Source views: [south](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/human/body-south.png>) · [east](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/human/body-east.png>) · [north](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/human/body-north.png>)

## Dromad — reconviagen-v05

Protocol: native_multi_image_coarse_intermediate. Score: 75/100.

[Mesh GLB](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/dromad/reconviagen-v05/native-three-view-coarse-dromad-v6/artifact/mesh.glb>) · [Rotatable Blender inspection](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/dromad/reconviagen-v05/native-three-view-coarse-dromad-v6/artifact/inspection.blend>)

**Intermediate only.** This is ReconViaGen's native VGGT/DINOv2 coarse geometry, not a completed full hybrid result. It is excluded from completed-candidate ranking.

Useful coarse long-neck Dromad volume, but not the completed candidate or a ready fitting sculpt. Exclude from completed-candidate ranking pending full hybrid output.

[Independent source-fidelity review](<C:/Users/darka/Documents/Projects/RimQud/evidence/limbless-pilot-v1/3d-benchmark-recovery-v1/review-dromad-reconviagen-coarse.json>)

![Front geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/dromad/reconviagen-v05/native-three-view-coarse-dromad-v6/artifact/proof/azimuth-270.png>)

![Oblique geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/dromad/reconviagen-v05/native-three-view-coarse-dromad-v6/artifact/proof/azimuth-315.png>)

Source views: [south](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/dromad/body-south.png>) · [east](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/dromad/body-east.png>) · [north](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/dromad/body-north.png>)

# Uncapped Sheeptaur extension — separate from10GB benchmark

[Extension outcome and recommendation](<C:/Users/darka/Documents/Projects/RimQud/evidence/limbless-pilot-v1/3d-benchmark-recovery-v1/uncapped-sheeptaur.md>)

## Sheeptaur — reconviagen-v05

Protocol: native_three_view_full_mesh_hybrid1024_cascade. Score: 60/100.

[Mesh GLB](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/sheeptaur/reconviagen-v05/uncapped-full-hybrid-sheep-v7/artifact/mesh.glb>) · [Rotatable Blender inspection](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/sheeptaur/reconviagen-v05/uncapped-full-hybrid-sheep-v7/artifact/inspection.blend>)

**Uncapped extension; excluded from the10GB ranking.** No configured RAM/VRAM limits. Own run241.4s; chain583.3s; sampled peak private13.88GB/dedicatedGPU11.15GB. Physical hardware limits and measurement qualifications still apply.

Reject current full hybrid for four-leg anatomy: six terminal appendages are independently visible in new underside/low views. Full barrel and tail volume do not compensate for the accessory limb pair. Excluded from10GB ranking because uncapped.

[Independent source-fidelity review](<C:/Users/darka/Documents/Projects/RimQud/evidence/limbless-pilot-v1/3d-benchmark-recovery-v1/review-sheeptaur-reconviagen-uncapped-full-hybrid.json>)

![Front geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/sheeptaur/reconviagen-v05/uncapped-full-hybrid-sheep-v7/artifact/proof/azimuth-270.png>)

![Oblique geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/sheeptaur/reconviagen-v05/uncapped-full-hybrid-sheep-v7/artifact/proof/azimuth-315.png>)

Source views: [south](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/sheeptaur/body-south.png>) · [east](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/sheeptaur/body-east.png>) · [north](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/sheeptaur/body-north.png>)

## Sheeptaur — reconviagen-v05

Protocol: native_multi_image_coarse_intermediate. Score: 56/100.

[Mesh GLB](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/sheeptaur/reconviagen-v05/uncapped-coarse-sheep-v6/artifact/mesh.glb>) · [Rotatable Blender inspection](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/sheeptaur/reconviagen-v05/uncapped-coarse-sheep-v6/artifact/inspection.blend>)

**Uncapped extension; excluded from the10GB ranking.** No configured RAM/VRAM limits. Own run178.8s; chain341.8s; sampled peak private13.88GB/dedicatedGPU11.15GB. Physical hardware limits and measurement qualifications still apply.

**Intermediate only.** This is ReconViaGen's native VGGT/DINOv2 coarse geometry, not a completed full hybrid result. It is excluded from completed-candidate ranking.

Reject current intermediate as a usable four-legged fitting foundation. Six terminal appendages are supported by underside/low views; full hybrid must be assessed independently and remains outside completed-candidate ranking here.

[Independent source-fidelity review](<C:/Users/darka/Documents/Projects/RimQud/evidence/limbless-pilot-v1/3d-benchmark-recovery-v1/review-sheeptaur-reconviagen-uncapped-coarse.json>)

![Front geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/sheeptaur/reconviagen-v05/uncapped-coarse-sheep-v6/artifact/proof/azimuth-270.png>)

![Oblique geometry](<D:/Tools/RimQud/3d-benchmark-v1/recovery-20261025/sheeptaur/reconviagen-v05/uncapped-coarse-sheep-v6/artifact/proof/azimuth-315.png>)

Source views: [south](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/sheeptaur/body-south.png>) · [east](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/sheeptaur/body-east.png>) · [north](<D:/Tools/RimQud/3d-benchmark-v1/trials-20261025/inputs/sheeptaur/body-north.png>)
