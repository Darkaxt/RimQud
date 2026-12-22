# RimQud pilot: design and plan

Status 2026-12-22: ACTIVE. This is the single authority for the pilot. It replaces the stage plan in
`limbless-pilot-spec.md` and the ledger in `limbless-pilot-progress.md`, which stay as history and as the record of
owner decisions. The "Carried over" table maps every old requirement.

## 1. Outcome

An installable, local Caves of Qud mod that draws the starting village in a RimWorld-like style. Characters are the
hard part and the point of the pilot. **Bodies are the original 2D Mali drawings.** Clothes, armour, hats and weapons are
made in 3D on hidden 3D copies of those bodies, drawn by one shader, and laid over the original drawings. Qud keeps the
simulation, controls, saves and interface.

Owner, 2026-12-22: "the 3D to 2D exported models should be used only as a reference during the armor and weapon
implementation, the original 2D shapes are still superior". A body rendered from 3D is never shown in the game.

## 2. Requirements

Source: O = owner instruction, D = derived here and open to change. Section 8 lists where this plan departs from earlier
recorded decisions.

| ID | Requirement | Src |
| --- | --- | --- |
| R1 | Qud owns simulation, inventory, combat, death and saves. The mod only draws: it writes nothing into objects or saves, and switching it off mid-game or removing it restores the original look with the same save. | O (no save data: D) |
| R2 | Bodies in the game are the original 2D drawings, unchanged. 3D bodies are fitting forms only. Clothes, armour, headgear and weapons are authored in 3D and drawn by one shader. Three body drawings give four facings, with west the mirrored east drawing; gear gets four real renders, so one-sided details stay on their true side. | O (west rule: D) |
| R3 | Gear matches the Mali drawings it sits on: same line weight, sparse inner lines, one flat shadow tone. | O |
| R4 | Adult anatomy is kept as drawn, because the drawings themselves are used. Fitting forms are repaired only where the shape matters for fitting; do not remove or invent features. Detailed bodies are used only for creatures positively classified as adult. Known young creatures use a separate featureless base, always clothed, at 30% or 50% scale; anything whose age is unclear keeps the Qud sprite. | O (classification and fallback: D) |
| R5 | RimWorld conventions: no arms or lower legs, floating hands, separate heads placed by the engine, headgear moving with the head. | O |
| R6 | Three families (human, dromad, sheeptaur), both sexes, thin/standard/hulk/fat: 24 bodies, 96 views. An NPC's build is computed from the world seed and its Qud identity over a fixed list of four builds, so it never rerolls and needs no saved data. | O (fixed list: D) |
| R7 | Clothes fit the body: volumes stay readable under cloth, tightness is adjustable, no arm holes, garments for four-legged bodies run over the animal back. | O |
| R8 | What an actor wears is what Qud says it wears: equip, remove, swap, recolour, loot. Slots the art style does not show (feet, rings and similar) are listed as **not drawn** and never hide the actor. A body, head or held item without art sends the whole actor to its Qud sprite, with the reason logged. | O (rules: D) |
| R9 | Silhouette and colour roles come from the Qud sprite. A player can tell a farmer from Tam without reading a label. | O (legibility test: D) |
| R10 | Weapons have rest, carry and aim poses, and one- and two-handed sizes. | O |
| R11 | Anything unsupported shows Qud's own sprite over the new ground, never a black box or a gap. If the ground under it is not certain, the whole cell stays original. Nothing is drawn that Qud does not currently show: unseen, remembered and hidden things follow Qud. | D |
| R12 | Art holds up when the player zooms in as far as he likes, as with RimWorld's Camera+ and HD textures: the close-up is the first check, the full-map view the second. Gear is baked at twice the resolution of the body drawings. | O (bake size: D) |
| R13 | A changed turn takes at most 16 ms longer to appear on screen than without the mod, at the 95th percentile of paired differences, on the owner's laptop, on the finished village. First-time stalls are reported separately. | D |
| R14 | Map art (ground, paths, walls, water, plants) is at the agent's discretion, within R9 and R11. Day, night and fog must read. | O |
| R15 | Footwear is not drawn while bodies have no feet. The item stays equipped in Qud and the rest of the actor is drawn. | O |
| R16 | An agent that did not make an asset approves its current version, by hash, before the stage closes. A changed file loses its approval. | O |

## 3. What is known

| Question | Evidence | What it does and does not show |
| --- | --- | --- |
| Can replacement graphics draw through Qud's map camera and follow equipment, loot, death and saves? | `evidence/limbless-pilot-v1/stage2-presentation-native-verification.json`: 54 captured phases with assertions, 80 body and facing cases | Works in a harness limited to Joppa, on fixtures whose gear was cleared first. West was mirrored. Untouched residents were not tested, and those wearing shoes fall back |
| Can a shader turn a 3D form into a Mali-like drawing? | `local/limbless-pilot-v1/toon-shader-trial-v1/sheet.png` | Close, for one male human and one male dromad, but the owner prefers the originals. The shader is therefore for gear, which has not been tried yet |
| Do the forms match the drawings? | Side outline overlap before: human 0.79, dromad 0.78. After a gentle bend: 0.97 and 0.94. Built sheeptaur form: side 0.91, front 0.80, back 0.80 | Usable starting points. The number is measured against the drawing used for fitting and says nothing about volume |
| Which generator? | TripoSG sees only the front drawing; ReconViaGen uses three and its backs match better here. Its sheeptaur has six legs, so that form is built by hand (`tools/build_sheeptaur_body.py`) | Good enough for these fitting forms. It is not a new general ranking |
| Do the three drawings of a body agree with each other? | Sheeptaur width to height: front 0.79, back 0.60 | Not always. One rigid form cannot match every view, so each view needs its own small correction |
| How big is an actor on screen? | About 25 px at the 1280x800 full-map view | The 0.3 px outline measured earlier came from the retired 3D-drawn bodies. The reduced original ink is still to be measured |

Not tested: cloth on these bodies, carrying a garment from one build to another, merged layers, an installable mod, real
speed, anything outside Joppa.

## 4. Design

**Bodies.** The registered Mali-based PNGs, byte for byte. Nothing in this plan redraws them.

**Fitting forms.** A hidden 3D copy per body. It needs the right outline and volumes, not beauty: no wool, no fine detail.
Two routes:

- *Generated* (human, dromad): made from the three drawings, cleaned (`clean_body_mesh.py`), gently bent to the drawings
  (`fit_body_to_drawings.py`).
- *Built* (sheeptaur): only the torso goes through that cleaning and bending. The assembled form
  (`build_sheeptaur_body.py`) keeps its separate, numbered parts, because they say which leg is in front. If cloth needs one
  closed surface to rest on, a smooth union is derived from it as an extra file. The cleaner must never run on the assembly:
  it keeps only the largest piece.

**One fitted copy per view.** The camera of each view looks at the form, and the form's parts are moved in 3D until the outline
meets that view's template (`fit_form_to_view.py`). Legs drawn inside the outline follow a few traced points instead. Movement
is limited, and depth is never changed. The garment is then built on that copy, so there is one form and one garment recipe,
with small differences per view. This replaced a flat width adjustment, which moved the legs off their lines. Weapons stay
rigid; only their attachment points move.

**West.** The body is the mirrored east drawing, so the form is mirrored for that view as well: the leg that is near in the
drawing is near in the form. Gear is still rendered from the west, with one-sided details and weapon hands on their true
side.

**Builds.** Preferred: reshape one form per family and sex to each build's drawings through a coarse cage that is saved, so
the same cage carries the clothes. Fallback: a separate form per build with clothes refitted. Stage 2 decides. Male and
female have separate forms; clothes are refitted between them.

**Clothes.** Separate meshes grown from the body surface with a set amount of ease, then settled with cloth simulation.
Each garment declares its layer (under, middle, outer, head) and its colour regions. RimWorld apparel is a reference for
cut, seams and colour areas, not a source of pasted sprites.

**Drawing.** Blender writes direction, depth, occlusion and region passes (`toon_passes.py`; regions are not built yet).
`compose_toon.py` makes two tones and ink. Each output size has its own ink preset. The 25 px preset has one strong
outline, a few high-contrast colour areas and one identifying gap or accent per actor. Bodies at that size are the same
drawings reduced. If their ink is too weak there, it is strengthened as a display step; the source files never change.

**Weapons.** Held weapons and hands go where RimWorld puts them (`tools/weapon_pose.py`, ported from RimWorld 1.7 and Show Me
Your Hands). At rest the weapon is not shown. Drafted, it lies across the body and points inward. Attacking, it moves 0.4
cells towards the target; melee weapons stand 65 degrees back from the aim and the body lunges, guns point at the target and
recoil. Facing north, weapons are drawn behind the body. Characters may have any number of hands (mutations, robots):
hands float in rows by Qud's own upper, middle and lower tags, weapons on opposite sides cross, and only the striking one moves.
Extra arms are therefore no longer a reason to fall back to Qud's sprite. In Qud, "drafted" means in combat, and a missile weapon is shown
while it is being fired.

**Colour.** Gear is exported white with grey shadow and black ink, so the game can tint it. A mask beside it marks what takes the
item's main colour (red) and its detail colour (green), as Qud gives every item both. Shadow stays rare and lines thin: measured
on the owner's reference clothing, about 94% of the cloth is flat white and up to a third of the picture is ink.

**Hand-drawn finish.** Baked lines are more even than the ink of the bodies. Once shapes and fits are settled, one pass with an
image model (Nano Banana) gives the gear varied line weight and hatching. It runs on gear only, inside our own outline; body
pixels stay the originals. The owner's trial on the robe sheet on 2026-12-22 worked. Until then, even lines are accepted.

**One frame.** The camera is registered to the drawing's own canvas: same scale, pivot and pixel grid for the form and every
piece of gear, so a render lands on the drawing without moving it. The present scripts centre, scale and crop each input
separately; that is fixed before any gear is baked.

**What covers what.** Gear is rendered complete, never cut in the render. The form supplies a separate depth and part pass.
Compositing decides per pixel which is in front: at the outside, the drawing's own transparency is the edge; inside, only the
named boundary for that contact counts (this neck, this near leg), searched within a small distance. Unclear places are listed
for review, never snapped to whatever ink is closest. If the projection adjustment is good enough, no snapping is built.

**Independent marks.** On each original drawing, once per body and view, a few small regions are marked by hand: *must be
covered* and *must stay visible*, away from soft edges. They are not made from the form, so they can catch its mistakes. They
serve every garment of that type and are not masks for cutting.

**Layers.** The reference is the drawing with the complete outfit baked on it in one render. That is also what is tried first
in game, for the few supported combinations, with colour regions kept separate and the head, headgear, hands and held item as
anchored parts. Merging separately baked garments by depth while the game runs is used only where it matches the reference
and saves work. If used, solid samples merge before filtering and the ink is drawn once round the union of the gear. The
drawing keeps its own ink. Cached results are keyed by body, facing, items, palette, pose and size.

**Mod.** One renderer with one art path, taken from the probe. The older art modes, capture code and Joppa tables stay in
the harness. It draws only the frame Qud accepted as visible. The scene is kept and only changed cells
update. Assets come from a manifest, not from code. The manifest is also the ledger: source, mesh, views, fits, hash and
approval per asset.

**Map.** RimWorld-derived ground, walls and plants recoloured to Qud's palette, following the 19 October capture.

### Options not chosen

- *Live 3D actors in Qud.* Would give free rotation and builds, but adds shader bundles and per-frame cost for a
  four-direction, turn-based game. Baked views also match RimWorld.
- *Bodies drawn from the 3D models.* Tried on 2026-12-22; the owner judged the original drawings better.
- *2D garments stretched or masked over 2D bodies.* Tried for days; every new body reopened the fit.
- *3D templates for all 20 bodies before any clothes (old Step 0).* Commits all the body work before cloth is proven.

## 5. Stages

Each stage retires one risk and ends with something the owner can look at.

| Stage | Work | Done when | Status |
| --- | --- | --- | --- |
| 0. Projection proof | Camera registered to the drawing canvas; forms for the male human, dromad and sheeptaur. Sheeptaur first: a plain shell with a collar, a strip that passes behind the near leg and in front of the far leg, and a different mark on each side. Then the same on the other two | In all four facings: every marked region is exercised, no body shows in a must-cover region, no gear covers a must-stay-visible region, and marks, legs and contacts are right in west. A test overlay shifted on purpose fails every check. An independent agent approves the seams at play size and close up, by hash | ACTIVE |
| 1. Tam | List every untouched Joppa resident with what would be drawn, not drawn or fall back, and why, with the evidence that each is an adult (missing data is not evidence). Then Tam: his original body drawing with a 3D robe, Shillelagh, head and hands, four views, shown in the harness with his real, untouched gear | In game beside Qud's Tam at three zooms and four facings; robe off and on; mod on and off. Ink presets for 25, 40 and 80 px chosen on him. A first speed probe. **Owner looks before stage 2** | NOT STARTED |
| 2. Clothes | Carry one robe through the cage from the standard male dromad to fat and to thin, on their own drawings. Refit it once to the standard female. One tight shirt over the same steps. One over-the-back sample on the sheeptaur. Two layers and a hat checked against the complete outfit bake | Fits pass the checks below; time per transfer against time per refit recorded; route for builds and for layers chosen | NOT STARTED |
| 3. Installable mod | New renderer, manifest, fallback rules, on/off switch, separate test driver | Installed in a test profile; R1, R6, R8, R10 and R11 pass on the installed package with the assets that exist | NOT STARTED |
| 4. Joppa | Remaining body drawings registered, forms for bodies that need gear, clothes for the farmers, Mehmet and Yrame, weapon poses, palettes, map art | Tam, a farmer, Mehmet and Yrame are visible in their own gear; every other fallback has a reason; R6, R9 and R13 pass on the full map; day, night and fog captures reviewed | NOT STARTED |
| 5. Delivery | A second area, compact report, installed skill updated to match, local install | Every requirement reconciled with evidence; R13 repeated on the final build | NOT STARTED |

Stage 3 may start once stage 1 has fixed the format of the baked files.

### Checks

- **R1:** switch off in mid-game, then remove the mod and load the same save. Graphics, input and inventory are original and
  the save holds nothing from the mod.
- **R2, R5:** four gear renders. One-sided items on each side show the right mark, visible leg and contact in west. The head stays seated and the hat
  follows it while moving, turning and re-equipping.
- **R2:** the body as finally drawn in the game, without gear, is compared with the registered original, allowing only scale,
  flip and tint. An input hash alone is not enough.
- **R3, R12:** the owner judges a sheet close up first, beside the reference, then at 25, 40 and 80 px. In the game: sharp at every
  zoom step, with no shimmer when zoomed out.
- **R4:** a table of adult, young and unclear cases. Unequip, cached images and reload never put a detailed body on a young or
  unclear creature. Unequipping a young creature shows its simple clothes.
- **R6:** 24 bodies and 96 views in the manifest by stage 4. An ordinary, unforced NPC keeps its build across reload, leaving
  and returning, and adding new art.
- **R7:** on the mesh: no cloth inside the body, no inverted or self-crossing faces, two ease settings measured. By eye:
  no body showing past the cloth, collar, closed shoulders, hem, hump, folds bridging, over-the-back coverage.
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
| Step 0, BODY-3D-TEMPLATES-ALL | Same purpose, fitting templates, later: three forms in stage 0, the rest in stages 2 and 4. See section 8 |
| P0 source fidelity, P0 linework | R9, R3 |
| P1 bodies, builds, separate head | R2, R4, R5, R6. The Mali-based drawings remain the bodies in the game |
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

On 2026-12-22 the owner restated the design (gear designed in 3D, a 2D shader, four views per NPC), asked for the pilot to be
reorganised on that basis, and later that day ruled that the original 2D bodies stay. Two older rulings change as a result. They are proposals reported to the owner, not his words:

| Earlier ruling | This plan | Why | If refused |
| --- | --- | --- | --- |
| 2026-10-27: 3D templates of every body before any clothing | One dressed character first, then the other bodies | Clothes on these bodies are the unproven part; one trial shows whether the method works before every form is made | Build all forms in stage 0 |
| 2026-10-25: TripoSG for every new shape, ReconViaGen only when it fails to run or export | ReconViaGen where three matching drawings exist and the number of limbs comes out right | Clothes need a form with a correct back and side | Regenerate with TripoSG and repair the back by hand |

Stages 0 and 1 need no new generation for the human and dromad, so the second change costs nothing until more bodies are made.

## 9. Review record

- Approach audit rimqud-1797896133837 by Astra 6.3 at efbada5: BLOCK, six blockers (A1-A6), three improvements (A7-A9), one
  maintenance note (A10). All accepted and worked into this revision. A10 is answered by writing a new renderer in stage 3
  instead of growing `probe/JoppaRenderer.cs`.
- Recheck at 6d8db3d: AUTHORIZE for the approach. It does not accept assets or answer the two proposals in section 8.
- 2026-12-22, after that verdict: the owner's ruling on original bodies replaced the 3D-drawn bodies. Sections 1 to 5 changed;
  recheck requested.
- Recheck at ac49b2f: BLOCK on two points, the cover rule with its pass condition (A11) and near and far legs in west (A12),
  plus two improvements (A13, A14). All accepted.
- 2026-12-22, stage 0 on the sheeptaur (male standard): all marked regions pass in four views, and every check fails when the
  gear is pushed out of place. Outline match front 0.89, side 0.95, back 0.95. Independent review pending. The tail check
  touches no gear from the side.
- 2026-12-22, stage 0 on the dromad (male standard): a plain robe passes over the hump and behind the neck; all marked regions
  pass in four views. Outline match front 0.96, side 0.94, back 0.94. No drape or folds yet. The human is still to do.
