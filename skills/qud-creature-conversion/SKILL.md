---
name: qud-creature-conversion
description: Convert a Caves of Qud creature into a source-bound layered sprite through anatomy metadata, source-bound species anchors, male-first Mali generation, native PhotoCraft donor fitting and controlled refinement. Use for RimQud creature or NPC art authoring; not a renderer transplant or an automatic mod installer.
---

# Qud creature conversion

**Source fidelity applies to every texture, tile, body, object and item.** Begin
with the actual Qud sprite's silhouette and visual structure: proportions,
negative space, part alignment, recognizable features, material/color roles and
pattern density. Descriptions and donor references clarify ambiguity, hidden
depth and target shading; they must not replace the source with a generic design.
For terrain, liquids, plants and connected tiles, also preserve spacing, coverage,
footprint and neighboring continuity. Review the generated result beside its
source and in game-scale context. A user-directed body simplification is an
explicit recorded abstraction, not permission to ignore the species/body plan.

**Create the complete implementation ledger before implementation starts.** A
specification or stage summary alone is insufficient. Enumerate every authorized
requirement: each body variant, item and required facing/state; fit/mask/material
work; renderer changes; player and NPC resolution; equipment/combat/death/looting
and save/load checks; environment integration; reports, installed skill parity
and required delivery. Include only the task's actual scope, but omit none of it.
For each row record a stable ID, specification mapping, named owning stage,
concrete acceptance criterion, current status, evidence paths, remaining work and
any blocker/dependency. Keep a readable file alongside machine-readable state
when used. An asset-generation ledger does not replace this implementation ledger.
Reconcile the ledger against the full user objective before authoring, at meaningful
stage checkpoints and before final completion. Record newly clarified requirements
immediately. Rendered files, a worker's report, passing components or historical
assets do not complete unverified behavior. Distinguish created, reviewed, fitted,
integrated and natively validated results; keep rejected candidates and unresolved
findings explicit. Maintain the existing ledger rather than creating a new partial
checklist that silently loses previous requirements. Follow standing stage/WIP and
deferral rules; tracking a task elsewhere does not satisfy its acceptance criterion.

**Shape first.** For new or revised non-body assets, use
[the Blender-to-2D object route](references/blender-to-2d.md): one editable model,
body-fit proxies where needed, fixed cardinal renders, simple materials and
outlines. When an AI material is useful, **ImageGen generates a flat material
texture from the selected material reference; Blender applies it to the fitted
model and owns shape, shading and all views.** This is the default material route,
selected by the user on 2026-10-23. Reuse a suitable accepted material when possible.
Do not send body or dressed-character images for this material-only call. Whole-
outfit red-key refinement is historical and requires an explicit request to reuse;
it is no longer a default step or a readiness prerequisite. Direct Blender
materials with manual finishing remain valid. Mali bodies use the male-first/native female route below;
other bodies use their selected source-bound design anchor. Existing usable object art
stays provisional: finish remaining conversions and confirmed structural fixes,
then test the complete set in game before deciding further replacements. This
change does not restart every ledger entry or waive the full generation gate.

**Separate layers must share a projected art style.** Compare head, body and equipment
pixel density, sampling and physical line weight at the same world/play scale. A small
head texture enlarged over a high-resolution body can produce a heavy blurred border
while thin garment ink disappears. Correct the derived head/equipment presentation and
bind finished exports rather than raw material passes; preserve accepted body texture
bytes. Measure the resulting dark rim after resampling: a new thin stroke does not
remove an older thick border underneath it. Preserve facial features and registration
while replacing excess derived edge ink. Validate the downsampled native result on a
contrasting background: transparent PNGs viewed on black can hide the black boundary,
while a numerically thin stroke may disappear at play scale.

**Art-style finishing is required, not optional polish.** Match the selected
reference's strong black silhouette and selective neckline, hem, overlap and
major-fold lines at intended display size. Pale ring fragments, realistic metal
lighting or a smooth render do not replace that linework. Review the complete
equipment-only export as well as its original-body composition on a contrasting
background; a separate ink pass is an intermediate until assembled into the
delivered equipment texture. For fitted garments, read the construction,
physical material scale and source-ownership checks in
[apparel fitting](references/apparel-fitting.md).

**Keep ImageGen prompts brief and task-specific.** Let the supplied references
carry visible design details. State the requested edit and only the constraints
needed to preserve it. Do not copy the internal specification, workflow history,
anatomy catalog or extraction implementation into the prompt. Omit demographic
and anatomical descriptions that do not affect the requested edit. For object
materials, use the flat-texture prompt contract in apparel fitting; keep fit
contracts, body descriptions and object dimensions internal to construction.

**For Chanfana Mali body conversions, read and follow
[the complete-body conversion procedure](references/mali-body-conversion.md)
before preparing inputs or generating.** Finish the required male species bases
first, then fit original female donors with the installed PhotoCraft skill.
The final output contains the complete human torso and species body together;
this does not require female ImageGen regeneration or every pixel from ImageGen.
Do not count a lower-only wool layer as a complete body. Preserve the donor's
exaggerated build and strong dark linework. Compatible Hulk/Fat geometry may be
shared with the target donor correctly fitted; do not relabel final donor anatomy.
Measure and apply the original side-view lean. Apply organic lower-body shortening
only when the selected species/reference needs it, preserving a substantial belly
span and distributing further reduction across the lower body. The reference
records the approved pilot controls, not universal angles or length ratios.
For Hulk- and Fat-based bodies with visible upper legs, explicitly request
substantial thick thighs with broad body attachments, ending at rounded knees;
tiny knee knobs do not suit these builds. Keep the selected species topology
and user-approved simplification. Restore only the original details that belong
on visible retained anatomy, using local raster edits after shape review.

**Keep the body asset contract intact.** A headless/armless body must remain so.
Do not inject a head, hands, arms, extra appendages or other unrequested anatomy
into its texture, or add a placeholder head to its presentation without an
explicit request. Heads and other independently rendered parts use separate
source textures selected through the actual parent-mod definitions. Work on
those parts must leave the approved body PNGs unchanged. For Mali input
preparation, the documented local opaque-square reference is the tested fallback
when pixel-cleaned references prove unsuitable; read the route evidence and
limits in the complete-body procedure before choosing inputs.

**Footwear needs actual support.** Do not render shoes on a footless body stump
or woolly knee, or call such placement an accepted limbless abstraction. Require
supporting anatomy or an explicitly accepted support/attachment before fitting
and rendering footwear. A footwear proxy cannot invent missing feet/lower legs.
Keep unsupported shoes withheld, and do not add anatomy to an approved body
texture to make them fit without an explicit requirement.

**Bind colors to source-supported surface regions.** Inspect the actual NPC sprite and available native palette/material attributes before assigning tints. A tile foreground or accent may describe clothing, fur or another surface; it is not automatically skin color. Keep skin, fur/wool/scales, horns/hair and equipment independently tintable with source-bound masks, while preserving shading and ink. Record confirmed color provenance separately from authored fallback choices and user-directed interpretations. For the user-selected Yrame sheeptaur, map the original blue accent to the sheep region and retain human skin on the human torso, head and hands; do not tint the whole actor blue or brown. For the current pilot reports, default wool to white only, retain the other current colors, and offer the actual source palette separately with honest diagnostic labels. Verify the current NPC in actual native palette/context, including equipment tint changes.

**The renderer owns head placement.** Author bodies, heads and headgear as
separate assets. Body conversion does not require an offline head composition,
per-body head placement or an accepted head-to-body preview. Fit hats, horns and
other head equipment to the selected head model once; reuse that fit across
Thin, Standard, Hulk and Fat bodies that share the head. Refit for a changed
head model or geometry, not merely a different body build. Runtime selection,
placement and integrated appearance belong to renderer integration and native
validation; do not promote them into body-authoring blockers.

**First define the creature without mutations.** Create the reusable unmutated
race body before any named NPC's mutation-specific appearance. Derive ordinary
age/sex/body variants from that base, then fit actual equipped items separately.
Extra mutation-granted arms, feet, heads, tails and other appendages belong to
the separate mutation framework, not a one-off baked body for each NPC.
Resolve
identity and anatomy before interpreting the tiny sprite. Follow the project's
authoritative specification; this procedure does not authorize installations,
game launches, desktop takeover, publication or a change of project stage.

Current priority is ordinary race/body conversion. Retain mutation metadata and
its relationship to the baseline, but do not implement the mutation framework
during generation or block baseline art on that later work. Intrinsic species
anatomy is not removed as a mutation: a cat's normal tail and a dromad's long
neck/hump remain in their race base. Preserve native art for unsupported shapes.

This skill is maintained in the RimQud repository and can also be installed at
Codex level. Keep the repository source authoritative. When changing this skill,
also synchronize an existing installed copy bound to the same checkout, preserve
its local workspace locator, and verify the deployed skill/reference hashes.
The [conversion ledger](../../docs/conversion-ledger.md) governs current entry
status, together with the active task specification and implementation ledger.
The 2026-10-20 reset is a historical event, not an instruction to reset later
verified work. Work one entry at a time and append its actual
inputs/hashes, prompts, corrections, extraction and review evidence as performed.
Historical assets or a passing native batch never complete another entry.
**Generation first:** do not perform native or formal integration validation
until all pending textures, objects, creatures/NPCs and their required equipment
have completed the generation workflow. This applies to scenery as well as bodies.
Follow the gate in section 7; one completed asset is not permission to test it.
For a repository-local copy, the repository root is two directories above this
folder. For a globally installed copy, read `references/workspace-location.json`
and use its `repository_root`; check that it contains
`docs/faithful-joppa-spec.md` and `evidence/conversion-ledger.json`. Do not treat
the Codex skill directory as the project. If no locator exists, use the current
RimQud checkout or obtain its location before editing project assets.

Links that ascend outside this skill bundle (`../../docs`, `../../../evidence`,
`../../../art`, etc.) refer to that checkout: remove the leading `../` segments
and resolve the remainder under the repository root. References within this
bundle remain relative to the current skill/reference file.
Read [the metadata contract](references/metadata-packet.md) when preparing an
input packet and [the Tam example](references/tam-example.md) for the worked case
and evidence boundaries. Use existing exports rather than launching the game
again for already captured metadata.

## 1. Resolve NPC, race and body

Build this input chain:

**NPC/creature → exact blueprint and ancestry → species/race → native description
+ original sprite/palette + runtime body metadata + actual donor reference.**

- Prefer installed version-pinned definitions and the observed runtime object.
  Wiki data supplements them; record its revision/game version and conflicts.
- Keep mechanical body tree, description-based visible features, and authored
  interpretation distinct. A slot name or sprite blob is not proof of anatomy.
- Select a body family from the confirmed race and visible body plan. Use a
  human/Humanoid template only for human-based races; never make it the fallback
  for every creature. Shared equipment slots do not imply shared silhouettes.
  Inspect the actual original sprite alongside the description and runtime tree
  before choosing torso proportions, limb roots or a whole-body donor reference.
- A human-based mutant need not retain an ordinary bipedal lower body. If the
  source silhouette requires a remodeled trunk or pelvis, author that changed
  region separately from the reusable unmutated base. Do not force all base
  pixels to remain visible and then attach extra legs to its rear contour. Keep
  attachment, fore/hind identity and occlusion consistent across facings. Label
  uncertain hidden anatomy and user-selected interpretations explicitly; do not
  turn equipment slots into anatomical coordinates or invent an animal species.
- Resolve the unmutated race/body plan separately from the captured individual's
  mutation-altered tree. Do not make Irudad's extra arms/tail, Nima's extra arms
  or a named NPC's mutation-added feet the baseline for ordinary humans. Existing named-mutant
  drafts are historical inputs, not reusable race templates. Carry their exact
  mutation and attachment metadata forward to the separate framework.
- Record attached part IDs/parents, type/variant, laterality, mutation manager,
  natural/default equipment and actually equipped items where available.
  Separate inventory from worn/held gear. Missing exports are unknown, not zero.
- Read the runtime topology after mutations/builders/dismemberment. A wiki limb
  list that excludes mutation-added parts is only a baseline.
- References may come from RimWorld Core, DLC or installed mods. Record the exact
  asset and its role: perspective, outline, shading or anatomical feature. A
  camel reference does not turn Qud camelfolk into an ordinary camel.

## 2. Establish one source-bound unclothed design anchor

**Lock the camera before construction or refinement.** Use the actual selected
RimWorld reference's cardinal facing: south is straight front, north straight
back, east a complete right profile, and west the supported mirrored or authored
left profile. No three-quarter body, diagonal stance substituted for a facing,
isometric camera, or independently turned head over a frontal torso. Shading and
normal overlapping anatomy do not change the facing.

Apply this camera contract to furniture and props too. Align their footprint and
principal structural axes north/south or east/west. Use only the fixed, shallow
top visibility/depth established by the actual donor reference; do not invent
strong foreshortening, converging tabletop edges or a display-model camera. A
small shaded bevel is not itself a three-quarter view. A source Qud sprite may
be oblique: preserve its identity, materials, parts, patterns and palette, then
reconstruct those in the target cardinal view rather than tracing its camera.
Intrinsic diagonal parts, leaning books, bent limbs and hanging ropes remain
physical features; they do not authorize rotating the whole object.

Record the chosen facing and reference camera in the source packet and Blender
controls. Include them in a prompt only for body or explicitly requested whole-
image generation; omit them from a flat-material prompt. Furniture always requires front/south, side/east and back/north
art, even when Qud currently binds one fixed tile. Other fixed scenery may use
one documented cardinal map view unless its source/state requires more. Authored
furniture views do not establish native four-way rotation or automatic placement.
Reject a mismatched camera during authoring, before registration or clothing
extraction. Record it as unresolved on the entry and withhold generation-ready
credit until corrected/reviewed. Preserve rejected art and previous process logs.

Reconstruct the original silhouette using explicit editable geometry where
practical. Combine race description and anatomy with the sprite; do not merely
enlarge ambiguous pixels or invent a species from their appearance.

Create a neutral adult race/body template without clothing, held items or
occupation-specific posture. Keep distinguishing anatomy, palette roles and
compatible presentation. Personal cosmetics follow the project's current scope.
Child templates use plain, featureless mannequins without detailed anatomy.
Keep their body/head separate from removable clothing just as for adult templates;
do not bake garments into the body. Male/female child labels do not require
inventing body-shape differences unsupported by the selected references.

Treat the estimated shape as an interpretation until checked. Preserve the
selected front or side as the design anchor; record which was approved. Avoid generating a new body per named farmer
when they share a race and body plan.

## 3. Derive the other views from that anchor

This section's generative turnaround applies where body generation is needed.
For Mali bodies, follow the male-first and native female-fitting reference;
this section does not require regenerating female donors. For items, equipment,
furniture and other objects, render their required views from the same Blender
model under the object route above; do not have ImageGen invent those views.

Supply ImageGen with the selected design anchor and an explicit **race description and
anatomy summary**. Use the installed image-generation workflow. Request the same
creature at the same physical scale in strict front, complete right profile and
straight back views, with the locked camera above. Labels alone do not establish
those orientations; the actual contours and anatomical overlap must agree.

Label views **FRONT / SOUTH**, **RIGHT SIDE / EAST**, **BACK / NORTH**, below the
shapes. Prefer labels supplied by the review layout; generated text is not a
reliable view identifier. State which full-body view each panel represents.

Check that the entire body turns: feet and limb overlap, muzzle projection,
front/back feature visibility and hump/tail attachment must agree. A front torso
with a sideways head is not a side model. Side/back are proposals for unseen
surfaces, not new canonical race facts.

For furniture, use the selected front construction plus the Qud description,
original sprite, material/part metadata and actual directional RimWorld reference
to model the complete object in Blender and render its side and back. Optional
ImageGen material generation receives only a material reference, then Blender
maps the selected texture onto that same model. Preserve
the same object, structural parts,
material regions, physical scale and consistent map-camera elevation; no oblique
turntable view or independently fitted bounds. Use a shared placement pivot and
a common canvas large enough for every facing, with transparent margins. Record
any mapping from that authoring frame to the current native cell explicitly.
West may mirror east only when geometry, markings and attachments permit it;
otherwise record the unresolved asymmetry and author a separate west view.

**Establish furniture depth before rendering the turnaround.** Inspect the actual
directional reference textures together with their `GraphicClass`, `drawSize`,
footprint/`size` and per-facing mapping when available. Texture bounds alone are
not physical dimensions: account for transparent margins and the render mapping.
Compare front/end proportions in one shared physical frame. Prefer source Qud
dimensions when established; otherwise record depth as an authored estimate
informed by the selected reference, not a measurement recovered from the upright
Qud glyph. Do not choose an arbitrary thin slab merely to obtain an end view.
Carry the chosen width, depth, camera elevation and relevant component thickness
into the editable construction and evidence, not a flat-material prompt. Derive all
facings from those shared dimensions; do not independently compress the bench,
glassware or apparatus to fit a narrow side-view panel. Record which dimensions
are source-supported and which are authored estimates. A reference's rotated
texture-frame ratio is evidence about its mapping, not a target width ratio for
the converted object.

Cardinal furniture views follow the reference's map-camera convention; they are
not automatically edge-on engineering elevations. Preserve plausible volume and
readability of glassware, coils, racks and other attachments in profile rather
than collapsing them into lines. A narrower end is valid when supported by the
object and reference; equal widths or a fixed minimum ratio are not universal
rules. Inspect the full manual view set before refinement and again at intended
size after refinement. If a profile is unjustifiably compressed, correct the
shared inferred depth or component geometry and reproject the views, retaining
accepted front design and common scale. Do not stretch a finished side image or
independently fit its bounds. Log reference measurements, assumptions and the
before/after correction; this remains authoring, not a native-validation detour.

Review and patch the side/back construction, then finish through Blender
materials/contours, optionally using an ImageGen flat texture on the same model,
without changing the selected front design. Show each view and its
neutral/tint masks in the report. Label unseen construction as authored where
source evidence is absent. Preserve required cosmetic/occupied/folded states
separately; do not invent native states. All three views are required for furniture
generation-readiness, not just the currently bound facing. Record the extra views
as unbound authoring assets. Whether wall/table context should select a facing
is a later integration decision, not permission to implement placement logic now.

## 4. Correct structure, then finish through the selected route

Inspect once for the consequential errors: wrong species, appendage count,
attachment, front/back placement, side-leg orientation, clothing on a bare base,
or changed proportions. Correct the source geometry or make a focused image edit
using the appropriate image-editing workflow. Preserve the unchanged source.

For bodies using generative refinement, compose the corrected views and ask
for restrained, consistent shading/outline treatment while keeping anatomy,
scale and pose. Native female donor fitting stays in PhotoCraft: repair its
fit defects there without sending the original donor anatomy for regeneration. Do not try to correct a wrong
body by repeatedly asking for a prettier image. If the same invariant keeps
failing, return to the constructed geometry instead of extending a prompt loop.

**Review generated material swatches for material quality, then structurally
review their mapped Blender renders in every required view.** A flat swatch
cannot demonstrate body fit or cardinal geometry. For whole-image body refinement,
review the actual result before extraction or further fitting. This also applies after consequential native donor/pose
transformations. Follow [the fast structural review contract](references/fast-structural-review.md).
**Every conversion requires independent agent review and explicit approval of
its current outputs before generation-ready or authoring-complete credit.** This
applies to each body variant, equipment/object/tile conversion and its required
views, states and recipient fits, including consequential corrections. A single
reviewer may process a bounded inventory sequentially, but must record a decision
and reviewed hashes for every entry; a sample or batch-wide pass is insufficient.
The main author's checks complement this gate and cannot replace it. Follow
standing delegation authorization, model and concurrency rules. If a permitted
reviewer cannot run, retain the review requirement as pending rather than granting
approval from the author's own inspection. Reuse approval only for unchanged
reviewed bytes and applicable context; changed outputs require fresh approval.

Inspect structural quality at that same point. Apply this to every required view.
Compare every required facing with the fixed construction and source metadata:
check part continuity, attachment, thickness, coverage, openings and consistent
orientation. Inspect both the full final output and its intended-size view;
small display size does not excuse broken construction. Where feet exist, sandal
straps must wrap over the foot's actual height/instep and connect to their intended
anchors, rather than ending halfway up the foot as disconnected strips.
The main author must read any independent findings, inspect flagged regions and
record a reasoned disposition. Serious attachment, continuity, coverage, camera,
anatomy or cross-view defects block advancement. Minor polish suggestions or
ambiguous but physically possible projections do not automatically require a
regeneration. Preserve the review and decisions with exact image hashes; invalidate
the review when a subsequent refinement changes the reviewed output.

If quality is too low to preserve the intended structure through ordinary
registration and fitting, reject the output. For a Blender-authored object,
correct its model when structure is wrong, or retain its direct renders and
finish them manually when only the generated material is unsuitable. Material
generation is optional; when selected, apply the flat texture in Blender under
section 6. Record the actual direct-material or generated-material route. Neither
route requires red-key extraction or permits an open-ended retry loop.
For bodies actually using generation, reattempt contextual generation
with the specific defects and corrected construction made explicit. Do not
extract an unusable source or hide its defects with masks, deformation or reduced
preview size. Preserve the rejected output, exact prompt, defect notes and retry
inputs/results on the active entry. Inspect the retry at the same point; repeated
failure of the same structural constraint requires returning to editable geometry,
not an open-ended prompt loop. Withhold generation-ready credit until corrected.
This is generation-time art inspection, not native or formal integration validation.

Keep input/output hashes, exact prompts, selected output and superseded reasons.
Inspect alpha in the actual saved image or browser: RGB values in fully
transparent pixels can make a tool preview misleading. A selected refined sheet
is artwork, not proof of registered layers or native integration.

## 5. Register assets according to their layer ownership

Register each selected asset's required facings at a consistent physical scale,
canvas pivot and contact or attachment datum. Use the current specification's
coordinates; the earlier 512 × 1024/contact (256, 950) frame is a historical
example. Do not treat generated placement, equal sheet columns or independently
centered alpha bounds as registration. An asymmetric profile may extend forward
while its body/contact anchor stays fixed. Preserve transparent margins and
account for Qud's rectangular cells when mapping image pixels to world units.
Keep center/ground guides in report plates, not production textures.

For a headless body, register that body and its own masks without adding,
positioning or translating a head. Keep the separate head model's dimensions
and pivot for its headgear fits. The renderer owns the eventual head/body
connection and integrated depth. Do not require an offline neck-seam composite,
move approved body PNGs to satisfy one, or duplicate headgear fitting per build.
Body garments use body anchors; head equipment uses head-model anchors.

Split a complete-figure source only when that source actually contains the
parts and the selected asset contract requires separation. This does not apply
to an already headless Mali body or authorize adding anatomy merely to split it
again. Where extraction is required, input masks do not automatically segment
the refined output: inspect its actual ownership boundaries and retain the
source-supported hidden coverage. Record intentional occlusion and layer order.
Map Qud parts to the supported renderer contract; slots are not render bones,
and ordinary RimWorld humanlike nodes do not supply independent arms/legs.
Unsupported anatomy retains native art. Runtime seam checks belong to integrated
renderer validation, not a new body-authoring prerequisite.

## 6. Fit one garment or held item at a time

**Clothing follows the selected simplified body topology.** For armless
RimWorld-style recipients, model continuous closed shoulders: no arm gaps,
sleeve openings, empty sleeve tubes or implied missing limbs. Do not invent arms
to justify a conventional shirt. Floating hands remain separate attachments.
Apply cuff/arm visibility procedures below only to recipients whose accepted
body contract actually includes visible arms. For the user-directed quadruped
mail adaptation, continue the garment over the animal back/flanks as connected
barding, with the intended leg/tail clearance; sew unintended triangular gaps
at the human/animal junction in the 3D mesh rather than painting them over.

Read the actual item's blueprint, description, original sprite/palette, equipped
part and laterality. Start with one real item, not a profession costume.
The primary fitting/report composition shows only this item on the fixed
relevant recipient and its visibility layers: the headless body for body
garments, the separate selected head for headgear, or the actual hand/grip
reference for held items. A whole-character head/body composition is an optional
diagnostic, not a fitting prerequisite. Do not include an unrelated robe, hat, weapon or other equipment as
context: an older outfit layer can hide the actual fit or suggest a new defect.
Generate these single-item previews from the current registered body and item
parameters. Any additional outfit comparison must be separate, explicitly
labeled and list the exact versions of every included item; it does not replace
the single-item evidence or establish native outfit acceptance.

**Define the fit in every required view before construction/refinement.** Record
a short per-view fit contract as prose/table, annotated drawings, or labeled
geometry controls with equivalent information. Include the exact body/item
versions and shared scale/frame; anatomical attachment surface or coverage
boundary; the extent of the root/contact/grip region and the item's exit
direction; visible and hidden portions with layer order; and ownership of nearby
body features. Record west's actual mirror/asymmetry rule and distinguish native
facts from authored estimates. Cardinal labels or a list of point coordinates
alone do not describe a fit. Every facing must represent the same physical item
and attachment, rather than independently plausible drawings.

Keep this contract in construction controls and the entry's HTML evidence, not
the flat-material prompt. Compare the direct and final mapped renders against
each row before readiness. Record the observed result per facing, with an image reference
and a concrete correction for any failure. A root point falling inside body
alpha is not proof of attachment: the visible base must join the intended body
surface, and an ear/body contour must not become part of the item. For example,
paired horns cannot float outside the skull in front, originate at the rear in
profile and merge with ears in back. Garment openings, sandal straps and weapon
grips need the same item-specific explanation at their actual contact regions.

If attachment/continuity/ownership fails, withhold extraction/fitting advancement
and generation-ready credit; correct the geometry or contextual source first.
Surface detail from a failed drawing may be retained as a material reference,
but cannot make the structurally failed item fit pass. Existing equivalent
annotated/parameterized evidence can satisfy this record; a prose-only rewrite
does not require regenerating a usable asset. This is generation-time structural
inspection, not native validation or a new user-approval checkpoint.

For garments, follow [the approved apparel-fitting recipe](references/apparel-fitting.md)
and the Blender object route before constructing a replacement. Its production
sequence is: fixed race/body → registered Blender fit proxy → complete garment
model → direct material or optional ImageGen flat texture mapped in Blender →
fixed-camera renders and structural inspection → source-bound body visibility →
independent body/equipment tint → authoring review in every required facing.

For garments, generate only the material swatch when AI texturing is selected.
Use an actual material crop/reference and a short surface-only prompt. Map the
texture to the existing fitted mesh, retaining the source body, camera, scale,
coverage and ownership masks. Blender supplies consistent shape, shading and
facings. Save the texture, mapping controls and packed editable scene. Inspect
ring scale, seams, torso/back course continuity and reference-matched ink in all
views and at intended size. A texture cannot supply volume missing from the
model; inspect a clay pass when needed and fix deficient geometry in Blender.
Keep complete cloth independent of the final body-over-clothing visibility mask.
Do not use red-key extraction or bitmap warping to repair this material route.

For historical/imported raster garments needing registration, use the simplest
fit that meets the actual garment/body landmarks: preserve
already good regions, try three bands for broad upper/middle/lower differences,
and use nine cells for independent sleeve/torso adjustment. Use shared boundaries
and one sampling pass; do not restart an unconstrained local mesh. The selected
historical arm-bearing adult dromad example uses nine-grid front/back cloth, natural curved cuff masks,
and its unchanged accepted profile. Its adult coordinates are not child, human,
boot or hat defaults. Adapt each garment class to its actual coverage.

When the accepted recipient has visible arms, draw natural cuff openings as smooth editable curves, following cloth wrapping
around the arm, rather than polygon spurs. Retain complete exposed forearms/hands
and the original body contour. Antialias only geometric mask edges. Keep the
visible front cuff rim and shoulder coverage; no body/background-colored fill,
foreign body lines, limb-shaped destructive cutoffs or blurred artwork.

White mask means original body above garment, black means none, gray is edge
coverage. Body, garment and mask share frame, physical scale, pivot and facing.
Body overlay retains body tint; cloth retains equipment tint. Do not expose bare
hands above gloves or other worn/held gear. Record actual outfit precedence;
authoring masks do not prove support in an unnamed RimWorld mod or native runtime.

Retain exact prompts, output hashes, source completion, fit controls, masks,
mask-off/on and intended-size/palette plates on the one active ledger entry.
Compare techniques using identical generated material; disclose different inputs.
Existing failed drafts stay historical. Readiness invalidated by a workflow change
returns only after that particular entry has been processed and reviewed under
the new version. Native checks stay behind section 7's full-set generation gate.

Held tools/weapons retain their separate identity, directional art, attachment,
slot and laterality workflow. They do not gain sleeve masks or garment deformation.
Resolve weapon handedness before choosing size or pose. Read the complete
blueprint inheritance for `Physics.UsesTwoSlots` and explicit `UsesSlots`, retain
all occupied parts for the same equipped object, and use the actor-specific
`GetSlotsRequiredFor(actor, "Hand")` result when already captured. Static slot
flags and actual actor requirements are separate evidence: modifiers can change
the latter. One exported Hand link, an item name, or a RimWorld visual reference
alone does not prove a one-handed weapon. Mark unavailable runtime results unknown.

At minimum, distinguish one-handed and two-handed size/grip classes. Select and
record a body-relative overall size, head/blade length, handle length/thickness
and primary grip point; two-handed weapons also need enough handle span and an
explicit supporting-hand grip. Prefer available native dimensions/size fields
and descriptive lengths, then original-sprite proportions and the actual donor's
graphic `drawSize` as visual evidence. Record which measurements are native and
which are authored. Weapon class, weight and strength requirements are context,
not measured dimensions; two-handed does not automatically mean twice the length.
Keep unknown or conflicting metadata explicit instead of inventing measurements.

Preserve one canonical item's physical size across body families using their
registered pixel/cell-to-world mappings; a larger recipient does not automatically
enlarge its weapon. Any source-supported size variant or user-directed scale
change needs its own recorded reason. Do not normalize different weapons to the
same image bounds. Keep weapon scale independent of grip placement, draw angle
and resting/ready state. Show the chosen body-relative size at intended render
scale, and log handedness, source evidence, scale and grip decisions on the active
entry before selecting the fitting. A two-handed visual pose must not be claimed
from a one-hand overlay or from unsupported independent-limb rendering.

For a hand-held shaft such as the dromad's Shillelagh, anchor the grip inside the
palm, toward its body-facing side in south/front and north/back views; do not
place the shaft against or beyond the hand's outer edge. Derive each facing's
attachment from the actual equipped hand and laterality, rather than the item's
image bounds. Draw the original gripping hand above the shaft at the contact;
retain the complete item separately. Preserve accepted profile placement, item
scale and the fixed body/robe registration when correcting a front/back grip.
Show the grip and depth in all required facings in the entry's authoring report.
Keep an item-space grip landmark separate from the body's hand anchor: inward
palm placement does not establish the correct height along a handle. Record
provisional grip/pose choices explicitly. Resting and ready/drafted presentations
need separate item angle/depth controls and a source-supported game-state mapping;
their implementation/review belongs to the later assembly phase, after the
full-set generation gate, unless the user explicitly changes that priority.
Apply this ready-pose rule to one-handed held weapons, including knives, swords
and staves. For the ready/drafted side view, the weapon projects forward horizontally,
roughly 90 degrees to the upright body's long axis. A vertical tool beside the
torso is only an authoring display pose, not evidence of a correct ready pose.
Front/back placements must follow their directional hand/aim relationship;
record the intended pose and facing rather than treating one upright transform
as the final weapon presentation in every view. Apply pose changes to the intact
item and its grip/depth controls; do not regenerate the weapon or rotate the body.
Mutation overlays likewise remain separate from reusable unmutated body templates.

## 7. Validate only after every pending conversion is generated

Finish generation across the entire requested ledger before beginning native
or formal integration validation. All pending textures/terrain tiles, furniture,
plants, machinery, other objects, creatures/NPC bodies and separate clothing or
equipment must have their required construction, views/states, corrections and
selected material/finishing route recorded in the HTML evidence report. Record
generation or extraction only when actually used; neither is a universal prerequisite. A justified
non-art exclusion needs its source-based explanation. A single generated body,
family or small sample does not satisfy this gate.

During generation, inspect the artwork to correct anatomy, perspective, palette,
cut edges and layer ownership; recompose layers and show intended-size previews.
These are authoring steps. Do not turn them into per-asset game launches,
native acceptance batches, simulation/save/load tests, performance tests or
test-harness debugging. Record discovered integration concerns and keep generating.

Record an entry as generation-ready when its authoring steps are finished, then
move to the next generation entry. Keep pending native acceptance explicit;
generation-ready does not mean validated, integrated or overall COMPLETE. Pending
native checks must not force a validation detour before the next generation entry.

Only once every pending conversion is generation-ready, assemble the full set
and run the applicable native facing, contact, visibility, equip/unequip, palette,
hurt, look and save/load checks through the authorized hidden diagnostic.
Reuse applicable renderer evidence and validate the integrated set rather than
rerunning the gameplay suite for every asset. Preserve profiles and user processes.
Keep generation evidence and final native evidence separately identified.

## Output

Deliver the source-bound metadata packet, selected references, editable front,
exact prompts and selected turnaround, registered body/head/tint layers, actual
separate equipment layers, and the contemporaneous HTML process report. Native
evidence belongs to the final validation phase after section 7's gate. Retain unresolved
requirements in the existing project ledger. Stop at the user's requested scope:
documenting this method does not itself authorize generating the next creature.
## Source-bound scenery adaptation

For furniture, plants and terrain, use object blueprint -> native description,
original tile and palette -> Blender geometry/material or map-plane surface -> optional flat-material
generation and Blender mapping -> registered object or connected surface. A donor object is a visual
reference, not an excuse to replace an unfamiliar Qud machine with a generic bench.
Apply section 2's camera contract before tracing scenery: source-camera fidelity
must not override the target cardinal presentation. Keep terrain in the map
plane, with continuous world scale; do not render a tilted material sample slab.

Decode the installed shader's mask contract before tracing. In the audited Qud
build, Kobold dual-color output is
`A*((1-R)*foreground + R*detail) + (1-A)*background`: alpha is coverage, opaque
black is primary and opaque white is detail. Do not infer this from a raw mask
thumbnail or assume alpha is a detail channel. Keep source masks local; publish
source identity, hashes, editable conversion geometry and contextual native views.

Use world-continuous ground/water textures and neighbor-mask walls where the
source requires connectivity. Keep liquid depth, open doors and visibility under
native state ownership. Review seamless material scale in the complete village,
not only enlarged isolated tiles. Native glyphs and dynamically painted tile
variants need explicit provenance; they are not automatically non-art exclusions.

Before authoring or revising terrain, liquid or vegetation textures, read
[terrain and vegetation contracts](references/terrain-and-vegetation.md).
Record the actual destination shader's coordinate, opacity, tint and layer
contracts with the asset. A correct isolated PNG can still render incorrectly
when sampled as a cropped tile, given the wrong boundary opacity, or placed over
a different ground background. Keep the continuous substrate independent of
plant silhouettes; preserve registered plant contact/scale. These authoring
requirements do not move native validation ahead of section 7's generation gate.

Do not repeat the earlier fixed-mutant-body approach or force a human body onto
a source-confirmed nonhuman race. Distinguish intrinsic species topology, the
user-selected sheeptaur interpretation and genuine mutation-added parts. Preserve
the accepted race body; keep mutation overlays separate with their source metadata.
Historical Yrame drafts do not establish a universal human baseline.
