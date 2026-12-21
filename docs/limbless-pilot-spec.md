# Focused limbless conversion pilot

> **Superseded 2026-12-22 by [pilot-design.md](pilot-design.md).** Kept as history and as the record of owner decisions.

Authorization: user enabled the complete pilot objective on 2026-10-21.
This specification governs the bounded second-pass pilot. The previous full-set
Stage 3 remains unfinished; this explicitly authorized pilot permits generating
and testing its selected replacements without rebuilding all 156 entries first.
No historical native acceptance is credited to a replacement asset.

## Required outcome

### Step 0 — complete the reusable 3D body-template library

2026-10-27 explicit user addition, `BODY-3D-TEMPLATES-ALL`: before further
clothing/equipment fit authoring, generate, correct and approve a reusable 3D
fitting template for **every body shape in use**. Step0 is the first work item
within existing Stage1, preserving the four implementation-stage IDs. Current
coverage is 20 recipients: four human, eight Sheeptaur and eight Dromad variants,
bound to the current authoring catalog's 60 south/east/north drawings. Any new
recipient must enter this inventory and pass the same gate before gear fitting.
Three benchmark fixtures or two anatomical studies cannot satisfy full coverage.

Each recipient needs its own source-bound editable geometry or an explicitly
saved and independently approved variant of a shared mesh. Retain actual species,
sex and build: chest/pectoral or breast volumes, sternum, abdomen/fat distribution,
waist/love handles, back, neck bulge/lean, hump and animal barrel where present.
A generic neutral barrel, flat cutout, rotationally ribbed envelope, uniformly
scaled different body or engraved linework in place of real volume fails.
Polygon count and matching silhouettes alone cannot pass. Inspect neutral
front/side/back, 45-degree and continuous rotation; anatomy must remain readable
away from source cameras. Preserve source body/head pixels, pose, attachments,
scale and the headless/armless short-knee body plan. Do not invent arms, extra
legs, feet or support; Sheeptaur requires exactly four animal legs. Record
uncertain hidden depth honestly.

Every entry must bind exact source hashes, template/variant identity, generation
settings and corrections, reusable editable mesh/scene, orientation/scale and
attachment metadata, rotatable preview, neutral required views and an independent
review of its current mesh hash. Correct serious anatomy and fitting-surface
defects before explicit template-use approval. Raw benchmark exports and
provisional anatomical-v2 studies remain candidates/history until they pass this
gate; their earlier reviews do not approve the new library.

Use TripoSG as primary and ReconViaGen only for primary execution failure, per
the closed PoC. Poor geometry requires correction/review, not another per-shape
model benchmark. Model work uses the installed Coordinator local-AI gate through
the integrated runner, sequentially, preserving current authorized workload
caps. Keep weights and outputs persistent and per-run caches disposable; do not
double-wrap an already gated runner. E: remains unavailable.

After **all** templates pass, resume garment corrections and the two-item
demonstration using their approved exact recipient templates. Clothes stay
separate editable meshes with adjustable ease/tightness and drape that preserve
the body's recognizable volumes. This supersedes provisional anatomical-v2
meshes as authority for new fitting; keep prior studies and limits as history.
Footwear remains withheld pending actual support; native integration stays
parked on reviewed garment inputs. This is a plan/coverage update only: no model
generation, installation, equipment replacement or game run is started here.

2026-10-22 red-mask trial (explicit user revision): use the new Standard Female
red-overlay template for one complete sheeptaur south/front-facing generation
(user corrected the initial east assumption while that request was running), process
the actual generated PNG with the supplied updated remove_red_mask.py, then
finish and restore the corresponding visible original nipple details through
PhotoCraft. Retain all stages and exact input/script hashes; preserve headless
body ownership and the wool-covered sheep lower body. This is an authoring
trial, not acceptance of the remaining facings or native rendering. Trial
requirements and evidence are recorded in
local/mali-imagegen-templates/red-mask-v1/trials/female-standard-sheeptaur-south-v1/request.json.

2026-10-22 current execution boundary: today is restricted to the eight
sheeptaur and eight dromad variants: Thin, Standard, Hulk and Fat for each
gender, with south/east/north bodies. Work only on their source preparation,
complete-body generation, registration, restoration and body-only review.
Heads, hands, equipment, terrain and renderer integration remain outside
today's work; their existing pilot requirements are retained without new work.
Existing dromad `standard` is male Standard and `stocky` is male Fat;
retain those historical folder IDs without overwriting approved bodies.

2026-10-22 corrected authority: D:/Downloads/RimWorld_Texture_Pipeline (1).html,
SHA256 868af1562c40f7cd33b6a05ac0a293e1643387a467ad1ed602e64ba0fda22d21.
This report replaces the prior report instructions: generate COMPLETE sprites
with both human upper torso and sheep lower body in ImageGen. The lower-only,
immutable-upper, exact-generated-pixel and colored-placement-input methods are
withdrawn. Preserve old experiments as history, with no acceptance credit.
User authorized both routes for comparison: exact historical B then C using the
documented references, and revised template A with only labeled placeholders
filled. Use identical report-embedded cleaned male-east references for the first
comparison. No appended prompt instructions or substitute reference canvases.
The original animal screenshot is required for historical correction C; do not
silently replace it. Validate actual complete sprite quality and record limits
on any reliability conclusion. Historical per-step pauses are superseded by the later autonomous-continuation
instruction. Current stage states and unresolved acceptance criteria are below.

P0-SOURCE-FIDELITY (explicit user clarification): the original Qud silhouette
and visual structure are the reference for EVERY texture, tile, body, object and
item, not equipment alone. Preserve source-supported proportions, negative space,
material/color roles, recognizable features and density while adapting shading
and outlines to the selected RimWorld style. For terrain, liquids and connected
surfaces, preserve source pattern/spacing, coverage and neighboring continuity;
do not force these into an upright object silhouette. Check actual game-scale
integration and adjacency as well as isolated artwork. Description/donor art may
clarify ambiguity, unseen structure and rendering style, never silently substitute
a generic shape. Explicit user-directed limbless body simplification is retained;
record it as an authorized abstraction of the source body plan.

P0-LINEWORK (explicit user visual correction): the generated body drafts are too
clean/soft. Preserve crisp dark outer AND internal linework, stronger source-like
shadow boundaries and the retained Mali texture detail; do not select smooth
pastel shading as the final style. Inspect final registered actor-scale views,
not raw alpha-zero RGB previews, before accepting line weight/material contrast.

P1. Supply adult limbless human, dromad and sheeptaur body families based on the
installed Chanfana Mali body art. At least two eligible variants per family must
make random assignment observable. Preserve exact donor provenance privately;
use reversible covered references for ImageGen, retain original detail layers,
and manually restore intended details after generated geometry is registered.
P1-SHEEPTAUR-BUILDS (user clarification): the sheeptaur requires Thin, Standard,
Hulk and Fat for each gender: eight variants and 24 required south/east/north
body views. The earlier two-build selection was an incomplete subset, not full
coverage. Retain existing body files unchanged. Existing male `stocky` is
Hulk-based and female `stocky` is Fat-based; those historical folder IDs must
not imply that Hulk and Fat are interchangeable. Expose canonical build names
and track every missing sex/build/facing explicitly.
P1-ADULT-FINAL-PREVIEWS: final adult body reviews use restored body assets.
Featureless/covered inputs are preparation or explicitly labeled diagnostic
assets, not silent substitutes for the requested final restored textures.
P1-MINIMAL-MASK (explicit user correction): manually cover only nipples/areolae
and exposed genital details. Preserve all other source pixels, torso contour,
internal ink, shading and wool. Do not blank the whole torso/body. No groin mask
is needed where wool already covers it; unaffected rear views remain unchanged.
For sheeptaurs restore only nipples on the human torso: genital anatomy belongs
to the sheep lower body, which remains wool-covered. Never transfer human-donor
groin patches onto the hybrid. Human bodies separately exercise genital restoration.
Store exact local masks and originals. After ImageGen, restore the corresponding
source patches with recorded placement/scale; check left/right identity, facing,
orientation and surface attachment against the donor. A source-file hash alone
does not validate the post-generation restoration. Reject mirroring, inversion,
rotation or invented detail. The earlier alpha-only/whole-torso inputs are
superseded; they removed required source structure and are not accepted references.
P1-COMPLETE-BODY-PIPELINE (corrected report and subsequent user selections):
Generate the complete human upper torso and species lower body together from
actual cleaned directional Mali templates and the approved complete species
anchor. The withdrawn protected-upper/lower-only method is historical only.
Preserve source design visually; register with positive uniform scaling and
translation, then restore only appropriate visible original source details with
precise saved local masks. Sheeptaurs restore nipples only, never human pelvis.
Require complete source-faithful sprites, actual-size and small visual reviews,
transparent unclipped facings and independent review/disposition. Current
Hulk/Fat sheeptaurs have substantial thick thighs ending at rounded woolly
knees, with no lower legs, feet or hooves. Human and dromad simplifications
follow their selected intrinsic body plan; no mutation limbs baked into bases.
The cleaned reference library at local/mali-imagegen-templates/v1/templates/
is the required reusable starting point for new Mali-based race conversions.
Check manifest hashes against actual inputs. The old exact historical/direct
comparison remains recorded as incomplete research; it does not replace the
now selected production route or justify reopening a withdrawn architecture.
All three facings share physical scale, neck/head attachments and contact. Bodies
have no drawn arms or lower legs/hooves; selected sheeptaur upper legs end at rounded knees. Native anatomy/mechanics remain authoritative.
Distinctive heads, dromad neck/hump and sheeptaur wool barrel remain identifiable.

P1-SEPARATE-HEAD (explicit user correction, 2026-10-22): the body texture is
headless and is not a complete character canvas. Do not inject a head or other
unrequested anatomy into it, or add an unsupported placeholder to body-only
turnarounds. Select actual eligible head textures through the installed parent
mod definitions and keep them as separate assets. If the parent defines a head
pool, record the fixture selection without claiming a uniquely prescribed head.
Head work must leave approved body PNGs byte-identical, verified with before/after
hashes. Existing generic-head previews do not prove parent-mod head selection or
placement and receive no acceptance credit for those requirements. Preserve their
review history as superseded context; body shape/restoration findings remain
applicable only to unchanged body bytes. The renderer owns head selection and
placement at runtime. Stage1 authors separate body/head assets and fits headgear
to the selected head model independently of body build. Reuse each headgear fit
across Thin/Standard/Hulk/Fat bodies sharing that head; refit for changed head
geometry, not body type. No offline per-body head placement or whole-body head
composition is a prerequisite for body authoring or head-only equipment fitting.
Stage2 owns runtime head placement and integrated depth; Stage3 owns applicable
in-game visual capture. Earlier manually placed head/body studies are historical
diagnostics and receive no runtime placement credit.
The user permits new species-specific head and hand textures when the race
requires them. Start with the inspected parent assets; custom replacements must
retain separate texture ownership and must not alter the approved body PNGs.

P2. Rebuild the selected residents' equipment in Blender, retaining editable
models, parameter controls, source/model hashes, full uncut item textures and
separate material/ownership masks. Selected residents: Mehmet (human), Tam
(dromad), Warden Yrame (sheeptaur interpretation explicitly selected by user).
Initial weapon sequence: Vibro Blade (sword), Shillelagh (cane), Iron Vinereaper
(half-moon cutting head on a stick; source confirms crescent form).
Remaining actual equipment: Woven Tunic, Sandals, Wide-brimmed Hat, Cloth Robe,
Chain Mail, Horns, Leather Boots. Reuse and refine saved Blender horns rather
than discarding their editable geometry. Footwear requires actual supporting anatomy or an explicitly accepted support/attachment. Do not render shoes directly on a footless body stump or woolly knee, invent feet in a proxy, or add anatomy to body textures without explicit authorization.

P2-SILHOUETTE (explicit user correction): always base equipment on the original
Qud silhouette. Inspect shaft/head proportions, alignment, opening/negative space,
tips and attachment before modeling. Description and donor art clarify materials,
hidden thickness and rendering style, but cannot substitute a generic weapon
shape. In particular, reject the historical Vinereaper's oversized sideways moon:
the source is a narrow diagonal shaft continuing into a compact open cutting head.
Record ambiguous glyph interpretation and compare the reconstructed source-facing
projection before approving the derived views. This applies to every pilot item.

P3. Three cardinal facings (south/east/north), west symmetry/handedness review,
independent floating hands, primary/detail tint ownership, source-supported
weapon proportions and handedness, grip anchors, combat and idle poses. Geometry
must remain one intact object; pose transforms never bake hands into weapons.
Include an actual native two-handed/multi-slot item in the lifecycle fixture,
with source metadata determining grip count and scale. Multi-slot references
deduplicate by native item identity; inventory-only items are never worn.

P3-HAND-SOURCE: inspected installed RimWorld 1.6 vanilla equipment rendering
draws a separate weapon plane without visible hand sprites. Floating hands are
an explicit pilot feature. Installed Show Me Your Hands (2475965842) is the
source reference for separate main/off-hand sprites, weapon-local grip offsets
and rotations, actor/apparel tint and scale/depth handling. Its RimWorld hooks
are reference behavior, not an already-integrated Qud implementation. The linked
Materializer add-on (3732369646) advertises custom-body alignment/depth fixes but
is absent from the inspected local Workshop folder; its implementation and
performance claims remain unverified. Keep native Qud equipment ownership and
combat state authoritative while implementing the requested hand/pose contract.
User supplied the possible feet-mod reference
https://steamcommunity.com/sharedfiles/filedetails/?id=3757368653 for later
consideration. Feet exploration/implementation is explicitly outside this pilot
round; do not add feet to body textures or expand the current hand work into it.

P4. NPCs and the player use the same race/body-family/equipment resolver. Named
interpretations may override family selection. Resolve current anatomy and body
changes without a player exclusion. Unsupported families retain native art.
Deterministic body variation uses world seed plus serialized native identity,
and persists the selected variant key/version through native save/load. Appending
variants or changing dictionary order must not reroll existing selections.

P5. Native checks: equipment removal, replacement and recoloring; real combat
entry/exit driving weapon poses; death/corpse ownership; loot transfer and recipient
re-equipping; save/load; movement/facing; player rendering. Source state owns
behavior. Do not infer combat merely from any visible creature, add arbitrary
resting timers, or replace native inventory/death/combat simulation.

P6. Replace dense cobblestones with separated source-like stones and substantial
grass gaps. Replace shoreline spray-like vegetation with readable reed/bamboo-like
stems supported by the native sprite. Preserve continuous ground, material tint,
plant transparency, contact, footprint and native water/visibility semantics.

P7. Validate actual Qud camera output for movement, day/revealed, night/revealed,
day/native fog and night/native fog; preserve normal installations/profiles and
hidden identities. Inspect representative game-scale gear/body combinations and
measure rendering performance with several equipped actors. Offline plates alone
do not pass native acceptance.

P8. Deliver a lightweight lazy HTML report, grouped by affected Qud element:
final artifacts and visual variations first; game screenshots and verification
appended. Keep intermediate authoring stages out of its primary surface. Clearly
distinguish authoring previews from native evidence and unresolved findings.

P9. After pilot acceptance, update the repository conversion skill and its bound
Codex installation; verify deployed parity. Reconcile the existing conversion and
Blender ledgers with exact current assets/evidence. Complete verified source commit
and appropriate versioned local usable pilot delivery, with delivery verification;
do not publish third-party body textures or invent a public release destination.

P10. Immediate user-directed procedural corrections: create and maintain a detailed
implementation ledger covering every required asset and behavior, then register
this as a before-implementation requirement in the conversion skill. Synchronize
and validate the bound installed copy. Explicitly record that the detailed ledger
was introduced after the initial authoring here; do not rewrite that history.
Apply the source-first requirement to every texture/tile/body/object/item. These
instruction fixes are current Stage 1 work; the complete proven-workflow update
required by P9 still depends on actual pilot validation.

## Stages and current reconciliation

| Stage | Status | Requirements and acceptance |
| --- | --- | --- |
| 1. Author selected bodies and complete equipment sets | ACTIVE | Step0 BODY-3D-TEMPLATES-ALL first: approve every body template before garment correction; P0-P3 and P10 authoring/approval criteria remain; footwear stays withheld |
| 2. Integrate and validate native appearance lifecycle | BLOCKED | Parked on reviewed garment inputs; P4-P5 and P7 lifecycle, equipment, combat, death/loot, save/load and movement evidence remain required |
| 3. Correct terrain and validate integrated views | BLOCKED | P6-P7: source-faithful paths/reeds, all four native captures, game-scale and performance review |
| 4. Reconcile, deploy guidance and deliver pilot | NOT STARTED | P8-P9: compact final report, no unresolved pilot criteria, skill parity, ledgers, verified commit and local usable delivery |

P0 source fidelity applies throughout, with verification owned by the relevant
stage. Stage1 SOURCE-ALL covers its body/equipment authoring comparisons and
intended-size compositions. Stage3 PATH-SOURCE and SHORE-SOURCE own terrain/plant
source comparisons; ENV-INTEGRATE and the captures own actual integrated fidelity.
Stage4 RECONCILE-FINAL checks the complete requirement across all categories.
This corrects the derived ledger's earlier cross-stage wording; no terrain,
plant or native fidelity check is removed or treated as completed by Stage1 art.

Stage1 is ACTIVE for Step0 all-body 3D templates and subsequent garment corrections. The earlier 47 supported conversions were independently approved after headgear v5 and weapon-state corrections; that evidence does not approve new templates or replacement garments. The catalog binds 20 body sets/60 views and the prior editable equipment/masks/proofs. Source body bytes remain unchanged. Six unsupported footwear fits remain withheld and unapproved because actual support is absent.
The earlier missing views, withheld north and rejected generation attempts below
are historical; they no longer describe canonical body availability.

Stage2 is BLOCKED, parked on reviewed corrected garments. Earlier native lifecycle implementation and seated head-attachment evidence across 20 variants/four facings are retained; other Stage2 acceptance still requires reconciliation after authoring prerequisites pass.
Stage3 stays BLOCKED on native integration/captures; Stage4 is NOT STARTED. No Stage2 completion or pilot release is credited.

Stage-boundary assessment: full 3D template coverage and reviewed garment corrections are current internal advancement blockers; six footwear fits additionally require actual support. Earlier supported 2D approvals remain evidence for their exact assets, not completion of these new prerequisites.
Authoring selection and verification: local/limbless-pilot-v1/stage1-authoring-v1/.

Authoring checkpoint: rejected raw alpha extrusion because diagonal sprite pixels
became scalloped physical shafts. Current initial weapon controls reconstruct
continuous source-frame profiles. Vinereaper's historical oversized sideways moon
is rejected; no native acceptance claimed. Human covered input sets and retained
original layers prepared; first ImageGen two-variant male sheet received independent
review. Halo and silhouette-drift findings withhold selection/registration; exact
findings and main-agent dispositions are saved in the implementation ledger.

User-directed procedural correction: the conversion skill now requires a complete
implementation ledger before authoring/integration, rather than treating a stage
table or asset-generation list as exhaustive. The source-fidelity rule covers all
textures/tiles/bodies/objects/items. These established rules are updated immediately;
the broader proven-workflow skill revision still follows successful pilot validation.

## Evidence locations

- Persistent controls/models/PNGs: `art/pilot/limbless-v1/`.
- Authoring provenance and validation: `evidence/limbless-pilot-v1/`.
- Private original/covered donor layers: ignored `local/limbless-pilot-v1/`.
- User review: `docs/limbless-pilot.html` (to be generated).
- Installed Blender: `D:/Tools/Blender/blender-5.2.2-windows-x64/blender.exe`.
- Original adult body donors: installed Chanfana Mali body directory; SheepCentaur
  ZIP remains an input prototype, not proof of registration or game compatibility.

2026-10-22 explicit execution correction: ImageGen prompt A must be sent verbatim,
with only its build/facing/direction placeholders filled. Append no additional
instructions. Retain the first augmented call as rejected historical evidence.

<details><summary>Superseded report execution history</summary>

> 2026-10-22 execution override: follow the procedure in
> `D:/Downloads/RimWorld_Texture_Pipeline.html` in its stated order. Perform one
> report step, present its actual deliverable/evidence, then pause for the user.
> Do not advance to the next report step during that pause. These are checkpoints
> inside the existing Stage 1, not additional implementation stages. Earlier
> experiments do not receive credit as execution of this restarted procedure.
> The report step 3.bis variant, explicitly authorized on 2026-10-22, was to
> create a separate pixel-edited comparison that removes nipples/areolae and all
> visible genital details, including crotch hair and scrotum, with matching local
> body shading instead of opaque squares. Preserve original pixels outside saved
> local edit masks; permit only necessary local contour/alpha corrections for
> protruding anatomy. Retain the original Step 3 square-covered comparison.
> Add a short neutral upper-leg divider crease in each facing, following the
> source posture and view; keep the bodies limbless and featureless in the groin.
> Step 3.bis was accepted by the user on 2026-10-22. Step 4.bis established
> source-relative per-view waist boundaries, immutable original
> upper-torso masks, replaceable lower regions and narrow waist seams. Use the
> accepted pixel-cleaned images only for the public-facing mask visualization;
> the protected raster is the original donor upper torso. No placement canvas,
> new lower silhouette, generation or assembly until the corresponding report step.
> Step 4.bis is retained for the pixel-edited branch. User additionally authorized
> Step 4 for the original Step 3 square-covered branch. Keep both branches
> separately reviewable, with identical original-source waist masks and transforms;
> only cleaned-reference upper previews and overlays differ. Present the square
> branch as Step 4. Both Step 4 branches have been presented. The user authorized
> Step 5 and Step 5.bis together: prepare separate square-covered and pixel-edited
> placement canvases with identical explicit sheep attachment/footprint coordinates.
> Preserve original 640 x 640 canvases and neck anchors when the full footprint fits.
> Record all bounds, overlap and transforms; no independent occupied-bounds fitting.
> Both Step 5 branches were presented; user continuation authorizes Step 6 and
> Step 6.bis. Execute report prompt A, one separate opaque-wool lower layer per
> call, starting east before south/north, for both donor builds and both reference
> branches. Original human upper pixels remain untouched. Record prompts, raw
> outputs, visual findings and transparency/placement limits. Present all outputs
> and pause before Step 7 assembly.
>

</details>

2026-10-22 user-authorized knee-form experiment: create a separate complete
east sprite with four short sheep upper-leg forms ending in rounded wool-covered
knees, omitting everything distal to the knees. Use the supplied animal graphic
as the convention reference. This explicitly varies the corrected report no-leg
rule for this candidate only. Preserve previous candidates and record the new
prompt as a user-requested edit, not a verbatim historical prompt.

2026-10-22 user requested local source-detail restoration for the knee-form
east sprite. Apply the prior sheeptaur-specific instruction: restore visible
human nipples/areolae only from the original source, with correct orientation
and accurate masks. Do not transfer the replaced human pelvis onto sheep wool.
The local restoration is presented; other-view/native acceptance remains pending.


2026-10-22: User accepted the restored male Hulk east knee-form sheeptaur and requested the other five shapes: male south/north and female Fat south/east/north. Generate complete sprites using cleaned directional Mali sources and approved complete species reference; retain short wool-covered upper legs ending at knees. Restore visible human nipples locally from corresponding source only; no human pelvis on sheep body. Deliver six-view HTML and native-size previews. This authoring set does not complete registration, independent review or game validation.

2026-10-22: User requested substantially thicker upper thighs suited to the heavy body shapes. Test male/female east first, retaining short rounded knee ends, same torso/barrel and no lower legs.


2026-10-22 template-library request: prepare every installed Chanfana Mali adult body PNG as an ImageGen reference via local pixel removal only. Inventory male/female Female, Male, Thin, Fat and Hulk builds, three facings each (30 PNGs). Remove visible nipples/areolae, genitalia, pubic hair and scrotum with small authored edits; preserve original shape, linework, canvas and pixels outside recorded masks. Keep unmodified back views byte-identical. Retain reversible local source-detail patches, exact source/output hashes and inspection evidence. Save private reusable templates with original filenames and compact HTML. No ImageGen conversion or native integration requested.

Template scope clarified by user: exclude Male_Naked_Female and Female_Naked_Male groups; 24 selected adult PNGs remain. Age support uses render scales only: child 0.30, teen 0.50, adult 1.00, senior 0.70. No new age textures or runtime changes in this authoring request. Child/teen use remains featureless. Adult library v1.0 delivered in local/mali-imagegen-templates/v1 with checks recorded in evidence/limbless-pilot-v1/mali-template-library-delivery.json.

2026-10-22 autonomous continuation: user left the active full pilot plan to the agent. Continue authorized stages without the earlier per-report-step user pauses. Reuse the verified cleaned template library for new races. Age scale constants only: child .30, teen .50, adult 1.00, senior .70; no separate age textures. Record native age metadata availability truthfully.

2026-10-22 user-authorized square-template trial: retry female standard east and stocky thick-thigh north with the local square-covered source references. Preserve prior rejected calls and body designs. North original has no covers and matches the pixel-template RGBA; record that it is not an independently changed mask condition. Evaluate returned pixels before registration/family acceptance. No native gate or required view is waived.

2026-10-22 body-round stopping boundary: after finishing the available body artifacts
and report verification, pause at the user's explicit request to discuss another
shape-generation fallback. Do not execute another fallback, generate more shapes,
or resume equipment/runtime work during this pause. Current body coverage is
12 complete directional sets, 3 partial sets and 1 unavailable set (39/48
selected restored views). Nine facings remain unresolved because of recorded
generation rejections or their dependency on a missing accepted profile; the
complete 16-variant requirement is not satisfied. Evidence and the body-only
report are under `local/limbless-pilot-v1/body-round-20261022/`.

2026-10-22 explicit manual-compositing authorization: the user requested reuse
of the accepted male Thin species exports and manual replacement of the human
body with the corresponding female Thin/Standard Mali artwork for the remaining
female views. This overrides the ImageGen complete-sprite route for these nine
missing facings only: sheeptaur female Thin/Standard south/north; dromad female
Thin south/east/north; dromad female Standard south/north. No ImageGen calls.
Retain the exact female donor's proportions, inclination, ink and visible adult
details. Sheep bodies exclude the replaced human pelvis; dromads retain the
applicable original female lower anatomy. Keep heads/arms separate and leave
all 39 selected body PNGs unchanged. Save editable layers, masks, uniform donor
transforms, local seam work and provenance; inspect all nine composites at a
shared scale and ground baseline. Report these as manual candidates until their
source fidelity and joins have been reviewed. This resumes body authoring only;
equipment, terrain and runtime work remain paused. The user's slimmer-barrel
correction concerns horizontal sheep body length, not raising the belly; retain
this correction and the donor side-view inclination in the manual trial.

2026-10-22 manual-route scope correction: work one shape at a time. First show
the actual curved cuts and raw placement, then pause for the user's decision
on how to join them. Do not conceal the cut with polygonal fleece patches,
cloned wool, gap filling or other invented seam treatment. Start with female
Thin sheeptaur south only. Earlier nine-view composites remain unselected
drafts, not completed or approved outputs. The remaining requested facings stay
tracked, but no further shape or seam work proceeds before this review. Record
the alternate procedure in the skill later, after it has been reviewed; do not
promote this unfinished experiment into skill instructions now.

The user's next orange-line correction replaces the deep sheep-center notch:
for female Thin sheeptaur south, cut the sheep source horizontally at waist
y=485 and retain every original pixel below it. Keep the curved female donor
cut and its placement unchanged. Show the guide, separate cuts and raw
placement, then pause. Remaining source anatomy at the join is exposed for
review; this instruction does not authorize painting it away or covering it.

The user rejected the broad slice as butchering rather than manual editing.
Current correction is a localized, hand-traced old-torso removal contour down
to the waist guide, retaining the original wool flanks above that guide.
Preserve exact source pixels outside the recorded removal mask. The existing
lower-abdomen shading remains explicitly unresolved in the raw-placement
preview; do not call this a finished join or advance to another shape.

Latest explicit instruction: overlay the female torso directly on the intact
male sheeptaur and remove only the exposed male excess. This supersedes the
cut-apart presentation for this front-view trial. Keep the original sheep base
below the orange waist guide, plus the surrounding wool flanks, unchanged;
show the overlay before/after excess removal and pause for review. No cloned
fleece, filler, further shape, selection or skill update is authorized here.

2026-10-22 red-template request: use PhotoCraft native editing commands to make
a separate versioned set from all 24 existing sex-matched adult pixel-cleaned
Mali templates. Female front/profile views receive red chest and crotch bands;
male front/profile views receive only a crotch band. Red is #ff0000 at exactly
80% layer opacity, contour-bound to the original body, preserving shading,
canvas, alpha silhouette and the unmodified source layer underneath. Retain
the eight north views unchanged because there are no visible details to cover.
Provide editable layers, flat PNG references, provenance and a compact HTML
gallery. Reopen delivered files and verify opacity, original preservation,
outside-band pixel identity and exact recovery when hiding the covering.
Keep the existing library and all selected race outputs unchanged. This is
template preparation within body-authoring Stage 1; no ImageGen calls, new race
generation, runtime work or skill update is included in this request.

The user subsequently authorized repair of the two damaged male side profiles
and a quick masked-template report. Retain v1 files unchanged; create corrected
neutral bases for Male Thin east and Male Standard east with local PhotoCraft
contour/ink repairs, then reapply the same 80% red layers. Deliver version 1.1
with before/after evidence and all 24 masked/reference views. The other 22
exports must remain unchanged. Reopened editable files and the final served
package remain part of this template-only acceptance boundary.

User subsequently authorized generation of the nine missing body views using
the verified red-reference library. Resume body authoring only, one variant at
a time: female Thin sheeptaur south/north first, followed by female Standard
sheeptaur south/north, female Thin dromad east/south/north, and female Standard
dromad south/north. Use complete sprites and actual directional donor references;
keep red chest covering where present in these generation drafts. Review shape
before local detail restoration, registration or selection. Preserve all 39
selected body PNGs. Show the first variant pair for user review before moving
to another variant; no equipment, terrain, runtime or skill-update work here.

User challenged the severity of the Thin sheeptaur SOUTH thigh critique. Main triage retains south v1 for paired review: rounded wool knee lobes and partly occluded far limbs do not justify automatic regeneration. Generate NORTH, then show the pair; do not turn stylistic review suggestions into blockers.

2026-10-22 current user-authorized route for the nine missing views: replicate
the layered PhotoCraft patch demonstrated in sheeptaur-male-thin/registered-v1/
body-south.psd. Keep the matching male species body as the reusable base; overlay
the corresponding original female Thin/Standard directional torso, trim the
replaced male upper body and join locally. Preserve the sheep barrel/thighs or
dromad neck/hump and lower body, and all 39 existing selected PNGs. This replaces
the preceding ImageGen-generation route and its first-pair pause for this task.
Deliver nine separate layered PSDs and transparent PNGs in a versioned private
folder, with exact source provenance, transforms/masks, boundary review, reopened
file verification and a compact final-artifacts-first HTML report. Reuse the
user's Thin sheeptaur front PSD as the construction authority. No ImageGen,
head/hand/equipment/terrain/runtime authoring or skill update is part of this task.

2026-10-22 fit correction: lower the transplanted long-neck modules on female
Thin/Standard dromads and narrow the hump laterally to fit female shoulders,
checking coherent required views. Preserve actual female donor anatomy. For
sheeptaurs and future four-legged humanoids, use Standard Male's compact side
proportion as the visual reference: exposed rear barrel behind the upright
torso is approximately 120% of that torso's profile width (Standard Male
reference: 185/155 px). Shorten excess middle belly only, moving intact rear
quarters toward the fixed torso/front thighs; do not squash the whole body,
raise the belly, or reduce thigh mass. Existing compact Hulk/Fat builds are
not lengthened. Current outliers are male Thin and female Thin/Standard.
Keep source outputs unchanged and save native layered v2 derivatives and a
race/sex/build-sorted comparison report. These are body-authoring corrections,
not a runtime or equipment stage, and do not authorize an ImageGen call.

2026-10-22 user correction superseding the v2 belly-only shortening rule:
Preserve a visible organic middle barrel. Local belly shortening has a minimum
retained length, implemented initially as 75% of the source inter-thigh belly
span. Additional reduction must be shared across the rest of the sheep lower
body, including rear/front quarters, with smooth transitions and the upright
human torso retained. Do not translate the hindquarters into the forequarters
to force the approximate Standard Male proportion. Apply this to the three v2
outliers; retain v2 dromad corrections and all original sources. v2 sheep
shortening is rejected by the user. The 75% floor and initial 85% non-belly
length retention are implementation choices for these review candidates, not
previously user-validated measurements. Deliver editable native v3 derivatives
and a compact before/v2/v3 comparison. No skill update or runtime work.

2026-10-22 user-approved v3 proportions; bounded inclination trial:
Estimate forward lean from original Mali side-body donors first, report landmarks
and estimated angle. Apply the same estimated clockwise forward rotation to all
eight dromad east views, retaining the complete body's connected shape. Then
apply it to just one sheeptaur (female Standard): circle the human area and
rotate it through a continuous soft spatial transformation at the sheep join,
without cutting out a section or rotating the sheep barrel/legs. Show the nine
results with before/after and editable files, preserving every earlier input.
No rollout to remaining sheeptaurs or other facings in this trial.

2026-10-22 accepted inclination trial and authorized completion:
Retain all eight accepted dromad east rotations and the accepted female Standard
sheeptaur east rotation. Apply the same native circular, smoothly blended 13-degree
human-region rotation to the other seven sheeptaur east views. Fit each ellipse
and waist pivot to the actual torso without changing the approved organic barrel
proportion or rotating whole sheep bodies. Preserve originals, front/rear views,
separate asset contract and previous outputs. Reopen PSDs, verify composites and
source recovery, inspect every junction, and deliver all 16 updated side views in
a race/sex/build-sorted report with before/after, PNG and layered PSD links. The
broader equipment/runtime pilot remains unfinished; this closes the body-pose round.

2026-10-22 closeout request (authorized maintenance within current authoring scope):
Consolidate local/limbless-pilot-v1 around canonical bodies, reusable editable/source
assets, current equipment/environment reports and compact historical provenance.
Preserve 48 current species PNGs, 32 unchanged species front/rear views, all selected
PSDs, original user PSD, existing human fixtures, actual Blender models/controls,
current equipment/report dependencies and persistent reusable template library.
Before removing old generated namespaces, copy/verify exact retained bytes, record
relocations and deletion scope, verify new report/assets, then use the installed
transactional-cleanup reviewed ticket workflow. Delete superseded renders/logs and
rejected bitmap attempts; do not modify external art or active game installation.
Update repository and bound installed conversion skill: male-first species bases,
PhotoCraft female donor fitting, compatible heavy-base geometry reuse, source-measured
forward lean, species-conditional organic shortening; preserve final sex-specific
donor anatomy, separate-part ownership and current-ledger authority. Independent
skill consistency review is explicitly requested; resolve clear requirement conflicts
and deploy/validate matching copies. This is not completion of the broader native
equipment/lifecycle pilot and does not authorize ImageGen or game changes.


2026-10-22 closeout reconciliation of previously superseded method requirements:
The male-first/native female PhotoCraft method in the closeout request governs
new race authoring. A complete final directional sprite may combine a verified
species base and original target-sex donor; female ImageGen regeneration and
uniform-only transforms are not prerequisites. Native layered fitting, local
smooth warps and source-measured pose corrections are authorized. Existing
approved species bodies satisfy the base step without redundant generation.
Earlier literal report experiments and dated unfinished-coverage notes remain
historical, not current instructions. Historical route-reliability comparisons
do not block this explicitly selected default. The current private body index
is local/limbless-pilot-v1/body-review-index.json (16 sets/48 views); retained
historical paths resolve through relocations.json. Equipment compositions still
need fitting to the current poses and native checks remain unverified.


2026-10-22 explicit Stage1 completion authorization:
The user requested completion of Stage1. This supersedes the earlier body-only
execution boundary. Keep Stage1 as the sole ACTIVE stage. Reconcile obsolete
missing-female-view blockers against the canonical 16-set/48-view body index;
finish current-body equipment fits, source/linework reviews, separate actual-head
headgear fits, independent floating-hand idle/combat authoring and the lightweight
final-artifact report. Retain final restored body sources unchanged. Resume saved
Blender meshes and controls instead of rebuilding accepted objects. Where bodies
changed, renew their recipient proxies/fit evidence. Use PhotoCraft native tools
for raster composition. Refine garments only after 3D fitting, preserve exact
requests/results and select direct/manual output if refinement degrades geometry.
Close Stage1 only after every assigned acceptance criterion passes. Stage2 and
native game operations remain outside this request; no partial pilot release.

2026-10-22 reusable fitting-mesh trial, explicitly authorized:
Within Stage1, prove the mail use case using a persistent source-bound sheeptaur
fitting mesh with common topology and body-build/sex shape keys. Separate the
human garment surface from the sheep barrel/upper-leg occlusion volumes. Bind
controls to the current source views and retain authored hidden-depth estimates.
Fit one reference mail mesh and transfer its topology through the same controls;
correct collar, shoulders, clearance and hem explicitly. Inspect S/E/N renders
over unchanged current body textures before extending the technique to other
equipment or races. This is an authoring trial, not native validation or full
Stage1 completion. The user additionally authorized the local PhotoCraft repair
of the female-standard north lower-back/fleece join; preserve its original and
record the exact changed region and updated source hashes.

Mail trial coverage clarified by the user: for four-legged recipients extend
the mail over the animal back and flanks, like horse armour, connected to the
human torso garment. This explicitly supersedes the earlier torso-only/no-barding
adaptation for this recipient. Preserve the leg/tail openings and shared mesh
deformation; do not add plate armour or change the source body's anatomy.
Sew the marked torso/barrel notch closed on both sides. The armless templates
require continuous closed garment shoulders: no arm gaps, sleeve holes or tubes.
Hands remain separate renderer-owned attachments. This supersedes the earlier
short-sleeve opening interpretation for these simplified recipients.

Mail surface/retention refinements authorized during the trial: preserve the selected garment shape, replace the oval print with linked steel rings of equal physical diameter across all panels (including gussets), and add two fitted leather underbelly girths with side attachment points and leg clearance. These are authored adaptations, not new native Qud metadata. Keep the source body textures unchanged.

2026-10-23 mail back-flow correction: the user rejected the joined-shirt/blanket
appearance. Round the garment surface continuously from the human back onto
the animal back and carry the ring courses through that bend. Preserve equal
ring diameters, underbelly girths, closed shoulders and unchanged body textures.
Inspect the female Fat side view and the other two trial recipients in all views;
this correction does not imply acceptance of the remaining garment finishing.

2026-10-23 girth clarification: position both girths in the animal belly span
between the fore and hind leg roots; straps must not hang over the legs. Fit
their underside to the body instead of hiding a misplaced strap with a mask.
Use the original-pilot body-visibility ownership procedure for near/far depth:
retain complete separate gear and a source-bound colored/body-foreground mask
so the original legs occlude straps in side and rear views. The approximate 3D
proxy's visibility pass alone is insufficient when it disagrees with the sprite.
Also audit the female Fat east restored detail against the pre-inclination
body and original Mali donor before attributing its appearance to the lean.


### 2026-10-23 — mail linework and continued correction

The user requested improved male Standard side belly straps and the remaining mail adjustments. Final equipment exports require bold black exterior contours plus selective neckline, hem, overlap and major-fold lines matching the reference. A pale material pass or an ink layer visible only in contextual previews is insufficient. Uniform physical rings, continuous torso-to-back cloth, actual belly contact and source-based leg occlusion remain required. Skill maintenance records these requirements without accepting the current candidates; Stage 1 remains ACTIVE.


### 2026-10-23 — optional refinement and required red-key preparation

The user clarified that the entire ImageGen refinement is optional because it may alter body shape. When chosen, whole-recipient red/dark-red preparation, including outlines, and separate neutral equipment are required; later ownership masks do not replace this preparation. Direct fitted art with manual finishing is valid without a refinement attempt. The requested red-key trial returned an output-stage moderation rejection and no image; this is not shape-comparison evidence.


### 2026-10-23 — isolated material generation on the fitted Blender garment

The user selected a different trial: give ImageGen the existing mail texture as reference, generate only a flat material, apply it to the existing fitted Blender model and render its cardinal views. ImageGen receives no body or outfit turnaround. Start with male Standard south/east/north. Preserve the fitted body/garment geometry, source body PNGs, camera and scale; retain neutral material and separate ownership masks. This replaces the current full-outfit refinement/3x3 fitting experiment for this trial. Verify texture readability, projection scale, fit, shading and contours on the original body before adopting the route or updating the skill with validated results. Stage 1 remains ACTIVE.


### 2026-10-23: selected material-only default

The user accepted the flat chain-mail material trial and instructed that this become the skill default. ImageGen supplies only material swatches from material references; Blender applies them to fitted models and owns shape, shading and cardinal views. Preserve body pixels and source-bound equipment ownership. Whole-outfit red-key work remains historical unless explicitly requested; regional bitmap fitting is for actual imported/historical raster needs. Mali body conversion remains separate. Stage 1 stays ACTIVE; this route selection does not approve every garment or native integration.


2026-10-23 P0-INDEPENDENT-APPROVAL (user correction): every conversion requires an independent agent to review and explicitly approve its exact current outputs, including all required views/states and actual recipient fits. Main-author checks do not substitute. Previous Stage1 closure is withdrawn until this gate passes. One permitted reviewer may process the inventory sequentially, with a distinct decision and hashes for each entry.

2026-10-23 P2-FOOTWEAR-SUPPORT (user rejection): current sandal/boot fits on footless body stumps and woolly knees are withdrawn. Shoes cannot render until actual supporting anatomy or an explicitly accepted support/attachment exists. Do not introduce anatomy or a new support design without an accepted requirement. Preserve rejected artifacts as history; do not list them among accepted conversions.

2026-10-23 P3-RIMWORLD-POSE-REFERENCE (user request): inspect RimWorld itself for natural resting, drafted-carry and aiming positions, including actual one/two-hand item and hand-reference behavior. Do not equate drafted with actively aiming, or invent one-/two-hand distinctions unsupported by vanilla and the selected separate-hand source. Bind authoring poses to that evidence before independent approval.


### 2026-10-23 — finish review and corrections before Stage2

The user requires the complete independent conversion review before corrective authoring begins. Resolve the confirmed Stage1 findings and independently review changed outputs; pause before starting Stage2. Weapon corrections include the installed RimWorld ordinary-rest, drafted-carry and active-aim distinctions and actual one-/two-hand grip references. Before hat corrections, compare the 3D head proxy projection/volume with the exact destination head textures in all required views and update the fitting mesh if needed. Do not change the head/body artwork to fit the proxy. Unsupported footwear remains withheld until an explicit support requirement is resolved; no invented anatomy.


### 2026-10-23 — reviewed corrections and remaining footwear support

Full 53-entry independent review is finished with no unreviewed entries. The current supported 47-entry selection is independently approved after hat v5 and weapon-state corrections. Hat review includes the native enlarged sprite, explicit dark crown-base band and user-supplied fedora structure reference; corrected crown/proxy clearance and rounded cord are verified. Weapon contracts/proofs distinguish rest, drafted carry and target-driven active aim with source-axis calibration and separate main/support grips. All 60 body PNG hashes are unchanged. Six unsupported footwear fits remain withheld and unapproved; the complete Stage1 gate remains BLOCKED pending actual supporting anatomy or an explicitly accepted attachment. This is not a tracked deferral or stage completion. No supporting anatomy has been invented. Stage2 is NOT STARTED and execution stops before it as requested.


### 2026-10-23: resume Stage2 on approved supported assets

The user instructed continuation after the Stage2 explanation, lifting the prior pause. Stage2 is ACTIVE for P4/P5 native integration using approved assets. Stage1 remains BLOCKED solely on footwear; footwear stays withheld, with native mechanics/ownership unchanged and truthful native fallback where no approved fit exists. This does not approve shoes, authorize new anatomy, remove Stage1 requirements or complete the pilot. Native lifecycle checks use an isolated profile, preserve normal saves/settings and stop short of claiming acceptance until observed.


### 2026-10-23: seated runtime head attachment

The user supplied RimWorld gameplay references and rejected heads perched above the neck. Stage2 must seat the separate head into the neck/shoulder silhouette with visible overlap in every supported facing, preserving intrinsic long necks. Headgear follows the exact same attachment translation. Source body and head textures remain unchanged; this is renderer placement, not body authoring. A touching alpha edge alone does not satisfy HEAD-ENGINE-PLACEMENT.


### 2026-10-23: restrained mail chest contour and NPC world scale

The user requests a modest sternum recess and natural chest curvature in the mail garment, without exaggerated or sexualized shaping. Refine the three currently selected mail recipient meshes, preserving full coverage, continuous barding, ring scale, leg ownership and all source body/head textures. Reuse the accepted material. Independent all-facing garment review is required before replacing the selected mail exports. Stage1 is temporarily ACTIVE for this prerequisite fit correction; Stage2 is parked on its corrected recipient exports. After corrected authoring passes, Stage1 returns to its existing footwear BLOCKED state and Stage2 resumes.

Render NPC actors at 60 percent of the previous scale in the Qud world, around their existing ground/contact pivot. Body, head, worn gear, hands and held items share this rendering scale. Native cells, movement, anatomy and item mechanics remain unchanged. The player scale remains unchanged under this NPC-specific request. Verify actual map-camera output at the new scale.

The user clarified that 60 percent is illustrative, not an exact target. Compare the base/native Qud models with the current actors at identical camera/cell scale and document the measured ratio before selecting the reduction. Preserve relative species/body proportions. This clarification supersedes the exact 0.60 wording above.


### 2026-10-23: NPC semantic palette ownership

Color mappings must reflect the source NPC rather than tinting the whole actor with one tile color. Under the user-directed Yrame sheeptaur interpretation, the original blue accent belongs to sheep wool; human torso/head/hands retain human skin, horns and equipment retain independent colors. Keep source-bound per-surface masks separate from body RGB/alpha. Distinguish confirmed native colors from authored human-skin fallback choices when no explicit skin attribute exists; native tile foreground is not automatically skin. Verify both bare/equipped native outputs and region separation under item tint changes.

For reports, default the sheep/wool surface to white while retaining current skin, horn and equipment colors. Keep the source-colored native view available and label the neutral-wool diagnostic distinctly from actual map-camera output.

The user additionally identified mismatched head/body outline weights and missing equipment ink, potentially caused by different source resolutions. Measure the rendered physical line widths and sampling first; normalize crisp head/body/equipment linework to the same art style without changing accepted body textures. Inspect both close-up and actual intended gameplay size, including the newly calibrated NPC scale.


### 2026-10-24: detailed body fitting meshes and cloth drape

The user rejected the Dromad Fat robe silhouette as a solid lumpy shell and identified its plain material, then requested a trial of high-fidelity base-body meshes to support detailed clothing. Begin with the pictured Dromad Male Fat and a female Dromad Standard, bound to the accepted south/east/north body PNGs. Build genuinely detailed reusable fitting geometry, not merely subdivision of the old coarse envelope. Compare all projected silhouettes and retain source-bound anatomical volume; hidden depth is authored, not proven by three sprites. Preserve body/head source bytes and the current lean. Demonstrate a robe with independent cloth drape, coverage, readable folds, seam/hem ink and woven material on these fitting meshes. Keep native heads separate and no arm holes or invented limbs. Continue the female garment correction scope; this trial does not approve all meshes or trigger a full-set replacement. Stage1 is ACTIVE for the authoring prerequisite; Stage2 is parked pending reviewed corrected garments. Footwear remains withheld.

The user clarified the high-fidelity requirement: the 3D body must visibly reproduce the paired pectorals, belly fat, lateral love handles, neck bulge and rounded species hump as separate coherent anatomical forms. A rotationally ribbed silhouette envelope is rejected even with matching projected bounds or clean topology. At 45 degrees the untextured sculpt must remain recognizable as the same NPC without relying on the source image beside it. Deliver an interactive rotatable inspection view with front/side/back comparisons; judge feature placement and continuous volume rather than polygon count. Revise Male Fat first, then the female trial; preserve existing body/head assets.

The user supplied a painted T-shirt example as a fit/volume reference: cloth should preserve the underlying pectoral, belly-fold and hump shapes, with visible tension and gathers, rather than becoming a flat plate or replacing the body with a rigid lumpy shell. The example is intentionally undersized; normal garment ease must be retained. It illustrates required anatomical readability under fabric, not a request to turn every garment into a skin-tight copy or to add sleeve holes.

The user reaffirmed the purpose: keep the anatomical body as a reusable, rotatable 3D reference; construct clothing as separate meshes with controllable ease/tightness, tension, fold bridging and drape. Do not flatten the body to simplify clothes or rely on stretching finished 2D shapes.

### 2026-10-24: two clothing items on the anatomical studies

The user accepted the anatomical attempt as a useful basis and explicitly requested a couple of clothing items to inspect their renders on these models. Create a fitted woven shirt and a looser robe on both exact anatomical-body-trial-v2 models (Male Fat and Female Standard). This authorizes demonstration fitting on the provisional anatomical studies without claiming final source-body fidelity. Keep body geometry/source bytes unchanged; clothes remain separate editable meshes. Show distinct ease/drape, actual chest/belly/hump response, closed shoulders/no arm holes, intentional neck/hem boundaries, cloth material and strong selective ink. Deliver rotatable body+garment previews plus south/east/north/45-degree renders, complete/visible garment exports and body/cloth ownership diagnostics. Independently review all four demonstration fits before presenting them as accepted studies. Do not replace production equipment or launch the game. This trial remains in Stage1 and does not close full body-fidelity or native garment acceptance.
