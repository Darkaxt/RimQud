# RimQud pilot: design and plan

Status 2026-12-22: ACTIVE. This is the single authority for the pilot. It replaces the stage plan in
`limbless-pilot-spec.md` and the ledger in `limbless-pilot-progress.md`, which stay as history and as the record of
owner decisions. The "Carried over" table maps every old requirement.

## 1. Outcome

An installable, local Caves of Qud mod that draws the starting village in a RimWorld-like style. Characters are the
hard part and the point of the pilot: bodies, clothes, hats and weapons are **3D models, turned into drawings by one
shader, and baked into four views**. Qud keeps the simulation, controls, saves and interface.

## 2. Requirements

Source: O = owner instruction, D = derived here and open to change. Section 8 lists where this plan departs from earlier
recorded decisions.

| ID | Requirement | Src |
| --- | --- | --- |
| R1 | Qud owns simulation, inventory, combat, death and saves. The mod only draws: it writes nothing into objects or saves, and switching it off mid-game or removing it restores the original look with the same save. | O (no save data: D) |
| R2 | Bodies, clothes, headgear and weapons are authored in 3D. One drawing shader produces south, east, north and west views; west is rendered, not mirrored. | O (real west view: D) |
| R3 | The result keeps the Chanfana Mali style: proportions, forward lean, thick black outline, sparse inner lines, one flat shadow tone. | O |
| R4 | Adult anatomy is kept as drawn. Repair what the generator broke; do not remove or invent features. Detailed bodies are used only for creatures positively classified as adult. Known young creatures use a separate featureless base, always clothed, at 30% or 50% scale; anything whose age is unclear keeps the Qud sprite. | O (classification and fallback: D) |
| R5 | RimWorld conventions: no arms or lower legs, floating hands, separate heads placed by the engine, headgear moving with the head. | O |
| R6 | Three families (human, dromad, sheeptaur), both sexes, thin/standard/hulk/fat: 24 bodies, 96 views. An NPC's build is computed from the world seed and its Qud identity over a fixed list of four builds, so it never rerolls and needs no saved data. | O (fixed list: D) |
| R7 | Clothes fit the body: volumes stay readable under cloth, tightness is adjustable, no arm holes, garments for four-legged bodies run over the animal back. | O |
| R8 | What an actor wears is what Qud says it wears: equip, remove, swap, recolour, loot. Slots the art style does not show (feet, rings and similar) are listed as **not drawn** and never hide the actor. A body, head or held item without art sends the whole actor to its Qud sprite, with the reason logged. | O (rules: D) |
| R9 | Silhouette and colour roles come from the Qud sprite. A player can tell a farmer from Tam without reading a label. | O (legibility test: D) |
| R10 | Weapons have rest, carry and aim poses, and one- and two-handed sizes. | O |
| R11 | Anything unsupported shows Qud's own sprite over the new ground, never a black box or a gap. If the ground under it is not certain, the whole cell stays original. Nothing is drawn that Qud does not currently show: unseen, remembered and hidden things follow Qud. | D |
| R12 | Art is accepted at play size first, then close up. | D |
| R13 | A changed turn takes at most 16 ms longer to appear on screen than without the mod, at the 95th percentile of paired differences, on the owner's laptop, on the finished village. First-time stalls are reported separately. | D |
| R14 | Map art (ground, paths, walls, water, plants) is at the agent's discretion, within R9 and R11. Day, night and fog must read. | O |
| R15 | Footwear is not drawn while bodies have no feet. The item stays equipped in Qud and the rest of the actor is drawn. | O |
| R16 | An agent that did not make an asset approves its current version, by hash, before the stage closes. A changed file loses its approval. | O |

## 3. What is known

| Question | Evidence | What it does and does not show |
| --- | --- | --- |
| Can replacement graphics draw through Qud's map camera and follow equipment, loot, death and saves? | `evidence/limbless-pilot-v1/stage2-presentation-native-verification.json`: 54 captured phases with assertions, 80 body and facing cases | Works in a harness limited to Joppa, on fixtures whose gear was cleared first. West was mirrored. Untouched residents were not tested, and those wearing shoes fall back |
| Can a shader turn a generated 3D body into a Mali-like drawing? | `local/limbless-pilot-v1/toon-shader-trial-v1/sheet.png` | Yes for one male human and one male dromad. On 2026-12-22 the owner called the result much better than before; neither body is accepted as a master yet |
| Do generated bodies match the side drawings? | Outline overlap before: human 0.79, dromad 0.78, sheeptaur 0.73. After a gentle bend: 0.97, 0.94, 0.95 | The side outline improved. Volume and repair are not approved: the number is measured against the drawing it was fitted to, and a 0.99 version was crushed |
| Which generator? | TripoSG sees only the front drawing; ReconViaGen uses three and its backs match better here. Its sheeptaur has six legs | ReconViaGen suits these two bodies. It is not a new general ranking |
| Can wool be geometry? | Both generated attempts were hard lumps. Grey creases (`toon-shader-trial-v1/sheeptaur-soft-wool`) look better but still follow the lumps | These two attempts failed. Drawn tufts are the next try |
| How big is an actor on screen? | About 25 px at the 1280x800 full-map view | The present outline is about 0.3 px there, so small sizes need their own ink |

Not tested: cloth on these bodies, carrying a garment from one build to another, merged layers, an installable mod, real
speed, anything outside Joppa.

## 4. Design

**Body masters.** Generate from the three Mali drawings, clean (`clean_body_mesh.py`), despeckle and gently bend to the
drawings (`fit_body_to_drawings.py`), then repair locally by hand. One master per family and sex.

**Builds.** Preferred: reshape the master of the same family and sex to each build's drawings through a coarse cage that is
saved, so the same cage can carry the clothes. Fallback: a separate body per build with clothes refitted. Stage 2 decides.
Male and female are separate masters; clothes are refitted between them.

**Sheeptaur.** The repaired human torso joined to a plain, smooth four-legged barrel modelled in Blender. Wool is a tuft
pattern applied by the drawing step to a wool region, plus a scalloped outline.

**Clothes.** Separate meshes grown from the body surface with a set amount of ease, then settled with cloth simulation.
Each garment declares its layer (under, middle, outer, head) and its colour regions. RimWorld apparel is a reference for
cut, seams and colour areas, not a source of pasted sprites.

**Drawing.** Blender writes direction, depth, occlusion and region passes (`toon_passes.py`; regions are not built yet).
`compose_toon.py` makes two tones and ink. Each output size has its own ink preset. The 25 px preset has one strong
outline, a few high-contrast colour areas and one identifying gap or accent per actor.

**One frame.** Every bake of an actor uses the same camera, scale, pivot, depth unit and pixel grid. The present scripts
centre, scale and crop each input separately, which would misplace a hat or robe; that is fixed before any gear is baked.

**Layers.** The reference is the complete character rendered as one 3D assembly. The first thing tried in game is a body and
garment baked together, for the few supported combinations, with colour regions kept separate and the head, headgear, hands
and held item as anchored parts. Merging separately baked garments by depth while the game runs is used only where it
matches the reference and saves work. If used, solid samples merge before filtering and the ink is drawn once around the
union. Cached results are keyed by body, facing, items, palette, pose and size.

**Mod.** One renderer with one art path, taken from the probe. The older art modes, capture code and Joppa tables stay in
the harness. It draws only the frame Qud accepted as visible. The scene is kept and only changed cells
update. Assets come from a manifest, not from code. The manifest is also the ledger: source, mesh, views, fits, hash and
approval per asset.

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
| 0. Look | Repair the human and dromad masters; sheeptaur on a smooth four-legged body with drawn tufts, rump and tail; ink presets for 25, 40 and 80 px; one locked frame | Owner accepts the three families; an independent agent approves the current hashes, including a 45-degree view | ACTIVE |
| 1. Tam | List every untouched Joppa resident with what would be drawn, not drawn or fall back, and why, with the evidence that each is an adult (missing data is not evidence). Then Tam as a complete 3D assembly: robe, Shillelagh, head, hands, four views, shown in the harness with his real, untouched gear | In game beside Qud's Tam at three zooms and four facings; robe off and on; original view on and off. A first speed probe. **Owner looks before stage 2** | NOT STARTED |
| 2. Clothes | Carry one robe through the cage from the standard male dromad to fat and to thin. Refit it once to the standard female. One tight shirt over the same steps. One over-the-back sample on the sheeptaur. Two layers and a hat checked against the complete assembly | Fits pass the checks below; time per transfer against time per refit recorded; route for builds and for layers chosen | NOT STARTED |
| 3. Installable mod | New renderer, manifest, fallback rules, on/off switch, separate test driver | Installed in a test profile; R1, R6, R8, R10 and R11 pass on the installed package with the assets that exist | NOT STARTED |
| 4. Joppa | Remaining bodies, clothes for the farmers, Mehmet and Yrame, weapon poses, palettes, map art | Tam, a farmer, Mehmet and Yrame are visible in their own gear; every other fallback has a reason; R6, R9 and R13 pass on the full map; day, night and fog captures reviewed | NOT STARTED |
| 5. Delivery | A second area, compact report, installed skill updated to match, local install | Every requirement reconciled with evidence; R13 repeated on the final build | NOT STARTED |

Stage 3 may start once stage 1 has fixed the format of the baked files.

### Checks

- **R1:** switch off in mid-game, then remove the mod and load the same save. Graphics, input and inventory are original and
  the save holds nothing from the mod.
- **R2, R5:** four real views. West uses an asymmetric item, so mirroring would show. The head stays seated and the hat
  follows it while moving, turning and re-equipping.
- **R3, R12:** the owner judges a sheet at 25, 40 and 80 px first, then close up, beside the reference.
- **R4:** a table of adult, young and unclear cases. Unequip, cached images and reload never put a detailed body on a young or
  unclear creature. Unequipping a young creature shows its simple clothes.
- **R6:** 24 bodies and 96 views in the manifest by stage 4. An ordinary, unforced NPC keeps its build across reload, leaving
  and returning, and adding new art.
- **R7:** on the mesh: no cloth inside the body, no inverted or self-crossing faces, two ease settings measured. By eye:
  collar, closed shoulders, hem, hump, folds bridging, over-the-back coverage.
- **R8, R10:** the driver uses Qud's own events and compares Qud's item IDs and slots with what is finally on screen: item,
  tint, corpse, drop, loot, one and two grips, weapon size, rest, carry and aim.
- **R9:** first an unlabelled farmer and Tam on the real map, to someone not told which is which; then the reference beside it.
- **R11:** ground and foreground checked separately. Visible, remembered and unseen and back; day and night; old and new
  positions; hidden targets, including no turning towards one; corpse with loot; status effects; a later mod changing the
  sprite; mutants and large creatures; text mode, targeting, menus, zoom and zone change.
- **R13:** the same recorded turns with the mod on and off, same camera, from the same start point to the frame on screen, no
  capture or logging. 200 turns per zone, including movement, equipment changes and fog.

The existing harness verifier expects the harness itself, mirrored west views and 20 bodies, so it cannot check the mod.

## 6. Carried over

| Old item | Now |
| --- | --- |
| Step 0, BODY-3D-TEMPLATES-ALL | Same body coverage plus four human builds, later: masters in stage 0, builds in stages 2 and 4. See section 8 |
| P0 source fidelity, P0 linework | R9, R3 |
| P1 bodies, builds, separate head | R4, R5, R6. The Mali-based body drawings are now references for the meshes |
| P2 equipment and P2 silhouette | R7, R9, stages 1, 2 and 4 |
| P2 footwear | R15, still not drawn |
| P3 hands and weapon poses | R5, R10 |
| P4 shared player/NPC resolver, stable variants | R6, R8 |
| P5 native lifecycle | R1, R8; existing results are evidence for the harness only |
| P6 terrain, P7 day/night/fog | R14, stage 4 |
| P8 report, P9 skill and delivery | Stage 5: compact report, installed skill matching the repository |
| P10 detailed ledger | The manifest in section 4 |
| Independent approval of each current output | R16 |
| Red masks, regional bitmap fitting, ImageGen outfit refinement | Retired. ImageGen may still supply flat material swatches |

## 7. Risks to watch

- Cloth on a body with rolls and a hump may need manual help; stage 1 tests a loose robe first, stage 2 a tight shirt.
- Depth merging needs identical framing across layers and may fringe at soft edges.
- The harness reads a RimWorld shader bundle. The mod may be able to use Qud's own shaders for flat sprites.
- Most pilot scripts are still uncommitted, so earlier results cannot be rebuilt from the repository alone.

## 8. Changes to earlier decisions

On 2026-12-22 the owner restated the design (everything in 3D, a 2D shader, four views per NPC) and asked for the pilot to be
reorganised on that basis. Two older rulings change as a result. They are proposals reported to the owner, not his words:

| Earlier ruling | This plan | Why | If refused |
| --- | --- | --- | --- |
| 2026-10-27: 3D templates of every body before any clothing | One dressed character first, then the other bodies | Clothes on these bodies are the unproven part; one trial shows whether 24 bodies are worth making | Build all bodies in stage 0 |
| 2026-10-25: TripoSG for every new shape, ReconViaGen only when it fails to run or export | ReconViaGen where three matching drawings exist and the number of limbs comes out right | Clothes and four views need a correct back and side | Regenerate with TripoSG and repair the back by hand |

Stages 0 and 1 need no new generation for the human and dromad, so the second change costs nothing until more bodies are made.

## 9. Review record

- Approach audit rimqud-1797896133837 by Astra 6.3 at efbada5: BLOCK, six blockers (A1-A6), three improvements (A7-A9), one
  maintenance note (A10). All accepted and worked into this revision. A10 is answered by writing a new renderer in stage 3
  instead of growing `probe/JoppaRenderer.cs`.
- Recheck at 6d8db3d: AUTHORIZE for the approach. It does not accept assets or answer the two proposals in section 8.
