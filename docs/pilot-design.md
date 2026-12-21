# RimQud pilot: design and plan

Status 2026-12-22: ACTIVE. This is the single authority for the pilot. It replaces the stage plan in
`limbless-pilot-spec.md` and the ledger in `limbless-pilot-progress.md`, which stay as history and as the record of
owner decisions. The "Carried over" table maps every old requirement.

## 1. Outcome

An installable, local Caves of Qud mod that draws the starting village in a RimWorld-like style. Characters are the
hard part and the point of the pilot: bodies, clothes, hats and weapons are **3D models, turned into drawings by one
shader, and baked into four views**. Qud keeps the simulation, controls, saves and interface.

## 2. Requirements

Source: O = owner instruction, D = derived here and open to change.

| ID | Requirement | Src |
| --- | --- | --- |
| R1 | Qud owns simulation, inventory, combat, death and saves. The mod only draws, and turning it off restores the original game. | O |
| R2 | Bodies, clothes, headgear and weapons are authored in 3D. One drawing shader produces south, east, north and west views; west is rendered, not mirrored. | O (real west view: D) |
| R3 | The result keeps the Chanfana Mali style: proportions, forward lean, thick black outline, sparse inner lines, one flat shadow tone. | O |
| R4 | Anatomy is kept. Repair what the generator broke; do not remove or invent features. Child and teen actors use scale only and stay featureless. | O |
| R5 | RimWorld conventions: no arms or lower legs, floating hands, separate heads placed by the engine, headgear moving with the head. | O |
| R6 | Three families (human, dromad, sheeptaur), both sexes, thin/standard/hulk/fat. An NPC's build comes from its identity and never rerolls. | O |
| R7 | Clothes fit the body: volumes stay readable under cloth, tightness is adjustable, no arm holes, garments for four-legged bodies run over the animal back. | O |
| R8 | What an actor wears is what Qud says it wears: equip, remove, swap, recolour, loot. | O |
| R9 | Silhouette and colour roles come from the Qud sprite. A player can tell a farmer from Tam without reading a label. | O (legibility test: D) |
| R10 | Weapons have rest, carry and aim poses, and one- and two-handed sizes. | O |
| R11 | Anything unsupported shows Qud's own sprite on the new ground, never a black box or a gap. | D |
| R12 | Art is accepted at play size first, then close up. | D |
| R13 | Drawing a changed turn adds at most 16 ms at the 95th percentile on the owner's laptop, without diagnostics. | D |
| R14 | Map art (ground, paths, walls, water, plants) is at the agent's discretion, within R9 and R11. Day, night and fog must read. | O |
| R15 | Footwear waits until something supports it. | O |
| R16 | An agent that did not make an asset reviews it before it counts as done. | O |

## 3. What is proven

| Question | Evidence | Verdict |
| --- | --- | --- |
| Can replacement graphics draw through Qud's map camera and follow equipment, loot, death and saves? | `local/limbless-pilot-v1/stage2-native-v4/native-run/limbless-result.json` (54 checks) | Yes, in a test harness limited to Joppa |
| Can a shader turn a generated 3D body into a Mali-like drawing in four views? | `local/limbless-pilot-v1/toon-shader-trial-v1/sheet.png` | Yes for human and dromad, one body each (male) |
| Do generated bodies match the side drawings? | Side outline overlap before repair: human 0.79, dromad 0.78, sheeptaur 0.73. After a gentle bend: 0.97, 0.94, 0.95 | Yes after repair, but overlap alone misleads: a stronger bend reached 0.99 and crushed the sheeptaur |
| Which generator? | TripoSG sees only the front, so its backs are guesses. ReconViaGen uses three drawings and its backs match. Its sheeptaur has six legs | ReconViaGen for human and dromad shapes. This departs from the closed benchmark, which scored general quality, not four drawn views |
| Can wool be geometry? | Both generators make hard lumps that draw as a brain | No. Wool must be drawn |
| How big is an actor on screen? | About 25 px at the 1280x800 full-map view | Fine inner lines turn to grey mush below about 40 px |

Not proven: cloth on these bodies, reshaping one body into other builds, layered garments, an installable mod, speed,
anything outside Joppa.

## 4. Design

**Body masters.** Generate from the three Mali drawings, clean (`clean_body_mesh.py`), despeckle and gently bend to the
drawings (`fit_body_to_drawings.py`), then repair locally by hand. One master per family and sex.

**Builds.** Preferred: reshape the master to each build's drawings, so clothes made on the master can follow the same
deformation. Fallback: a separate generated body per build with clothes refitted. Stage 2 decides.

**Sheeptaur.** The repaired human torso joined to a plain, smooth four-legged barrel modelled in Blender. Wool is a tuft
pattern applied by the drawing step to a wool region, plus a scalloped outline.

**Clothes.** Separate meshes grown from the body surface with a set amount of ease, then settled with cloth simulation.
Each garment declares its layer (under, middle, outer, head) and its colour regions.

**Drawing.** Blender writes direction, depth, occlusion and region passes (`toon_passes.py`; regions are not built yet).
`compose_toon.py` makes two tones and ink. Ink weight is set per output size: small sizes keep the outline and the
largest folds only.

**Layers.** Every garment and body is baked in the same frame with colour regions **and depth**. When an outfit changes,
the mod merges the layers by depth, draws the outer outline once around the merged actor and caches the result. This
replaces hand-made ownership masks, which caused most earlier fitting errors.

**Mod.** One renderer with one art path, taken from the probe. The older art modes, capture code and Joppa tables stay in
the harness. The scene is kept and only changed cells update. Assets come from a manifest, not from code.

**Map.** RimWorld-derived ground, walls and plants recoloured to Qud's palette, following the 19 October capture.

### Options not chosen

- *Live 3D actors in Qud.* Would give free rotation and builds, but adds shader bundles and per-frame cost for a
  four-direction, turn-based game. Baked views also match RimWorld.
- *2D garments stretched or masked over 2D bodies.* Tried for days; every new body reopened the fit.
- *3D templates for all 20 bodies before any clothes (old Step 0).* Commits all the body work before cloth is proven.

## 5. Stages

Each stage retires one risk and ends with something the owner can look at.

| Stage | Work | Done when | Status |
| --- | --- | --- | --- |
| 0. Drawing shader | Three families, four views, beside Mali | Human and dromad accepted by the owner; sheeptaur has a passing rebuild; ink rules set for 20, 40 and 80 px | ACTIVE |
| 1. One real character | Tam: male dromad, Cloth Robe, Shillelagh, head and hands, in 3D, baked, layered by depth, shown in the harness | In game beside Qud's Tam at three zooms, four facings, robe on and off. **Owner looks before stage 2** | NOT STARTED |
| 2. Clothes that follow the body | The same robe and one tight shirt on fat male and standard female dromads | Both garments fit both bodies in four views without hand-editing pixels; route for the other builds chosen and its cost per body and garment recorded | NOT STARTED |
| 3. Installable mod | Extract the renderer, manifest, fallback, on/off switch, build persistence, timing | Installs in a separate test profile; R1, R11 and R13 measured in Joppa and in one other zone | NOT STARTED |
| 4. Joppa | Remaining bodies, Mehmet and Yrame gear, weapon poses, palettes, map art | Every Joppa resident is converted or deliberately falls back; day, night and fog captures reviewed | NOT STARTED |
| 5. Delivery | A second area, skill and docs updated, local install | All requirements reconciled with evidence | NOT STARTED |

Stage 3 may run alongside stage 2: it does not depend on how garments are made.

### Checks

- R3, R9, R12: owner review of a sheet with the Mali or Qud reference beside the result, at 20, 40 and 80 px and close up.
- R7: rotating preview plus four views; cloth never cuts through the body, measured on the mesh.
- R1, R8, R10: the existing native checks, rerun on the mod instead of the harness.
- R11: a zone containing unsupported objects, compared cell by cell with the original.
- R13: timing recorded in normal play with captures off.

## 6. Carried over

| Old item | Now |
| --- | --- |
| Step 0, BODY-3D-TEMPLATES-ALL | Split: masters in stages 0-1, builds decided in stage 2, coverage in stage 4 |
| P0 source fidelity, P0 linework | R9, R3 |
| P1 bodies, builds, separate head | R4, R5, R6. The Mali-based body drawings are now references for the meshes |
| P2 equipment and P2 silhouette | R7, R9, stages 1, 2 and 4 |
| P2 footwear | R15, still withheld |
| P3 hands and weapon poses | R5, R10 |
| P4 shared player/NPC resolver, stable variants | R6, R8 |
| P5 native lifecycle | R1, R8; existing results are evidence for the harness only |
| P6 terrain, P7 day/night/fog | R14, stage 4 |
| P8 report, P9 skill and delivery, P10 ledger | Stage 5; the stage table above is the ledger |
| Independent approval | R16 |
| Red masks, regional bitmap fitting, ImageGen outfit refinement | Retired. ImageGen may still supply flat material swatches |

## 7. Risks to watch

- Cloth on a body with rolls and a hump may need manual help; stage 1 tests a loose robe first, stage 2 a tight shirt.
- Depth merging needs identical framing across layers and may fringe at soft edges.
- The harness reads a RimWorld shader bundle. The mod may be able to use Qud's own shaders for flat sprites.
- Most pilot scripts are still uncommitted, so earlier results cannot be rebuilt from the repository alone.
