# Regional garment fitting and curved body visibility

Workflow version: **regional-curved-v1**, approved by the user on 2026-10-20.
New/revised garments now begin with [blender-first-v1](blender-to-2d.md): a
registered recipient proxy, complete garment model, depth/material masks and
direct cardinal renders. The regional/curved ownership rules below still apply.
Contextual ImageGen texture refinement is optional. Direct fitted renders with
manual finishing are valid without an ImageGen attempt, particularly when
refinement risks changing the body or fit. If selected, refine only after fitting
the 3D garment to the actual body/head, and always prepare the whole-recipient
red segmentation reference described below. Preserve the fit and facings; if the
attempt degrades them, record the outcome and retain direct art. A complete Blender garment needs no AI isolation
or painted reconstruction of material already present in its hidden mesh.
This authoring recipe replaces generative garment re-isolation, baked limb
cutouts, whole-image-only fitting as a universal solution, and polygon cuff tops.
It does not require regenerating a usable source or deforming an already good fit.

## Inputs and identity

Resolve actual NPC/creature → unmutated race/body → description, original sprite,
runtime parts and actual equipped item. Read the item's own description, material,
palette, slot/laterality and silhouette. Select the proper registered age/sex/body
family and source-bound donor style reference; body shape is not a profession.
Keep mutation anatomy and outfit precedence explicit, separate from base art.

Respect the actual simplified recipient, not the anatomy implied by a familiar
shirt. Armless RimWorld-style bodies require closed shoulder surfaces, with no
arm holes, sleeve tubes or empty sockets. Do not add arms or bake floating hands
into the garment. The arm/cuff procedures in this reference apply only when the
accepted body contract includes visible arms; the historical adult dromad below
is such an example, not the template for the current armless bodies.

For the user-directed quadruped mail coverage, connect the human torso garment
to mail barding over the animal back and flanks. Keep upper-leg and tail clearance
explicit in each view. Close unintended triangular torso/barrel notches with a
connected fitted 3D panel; a masking patch does not repair that construction.

### Connected mail, physical rings and belly girths

For quadruped barding, flow the garment from the human back onto the animal
back with continuous curvature and material courses. Filling a triangular gap
alone can still leave the appearance of two pieces abutted together. Inspect
south and north as well as the side: shoulder coverage, the chest transition,
lower arch, leg clearances and hem must agree with the original recipient.
Do not raise the collar or square the shoulders merely to cover a proxy mismatch.

Mail must read as interlinked metal rings rather than isolated oval prints.
Keep one physical ring diameter and wire thickness across torso, barrel and
junction panels. Measure the saved construction, not just UV settings; stretched
UVs or a stretched fill panel must not enlarge the rings. Projection and surface
orientation may change apparent size, so distinguish foreshortening from actual
size drift. Check readable links and course continuity at intended sprite size;
fixed dimensions alone do not prove a convincing material.

Place leather girths in the actual belly span between fore- and hind-leg roots.
Fit their complete curves to the underside and their upper ends to the barding;
do not leave vertical tabs hanging over the legs or floating below the belly.
Check the rear view for far-side straps incorrectly drawn across hind legs.
The source belly and leg roots govern placement, not approximate cage bounds.
Use body ownership for genuine occlusion only after correcting the strap fit.

### Source ownership and proxy diagnostics

Keep complete equipment, visible equipment, semantic material colors, body
ownership and final contextual proofs separate. A colored ownership mask selects
pixels from the unchanged original body; its diagnostic red is never production
body color. Clip its regions by the original alpha. Avoid copying opaque rounded
proxy-leg patches onto the garment: these create white caps and cut its hem.
Where foreground legs occlude straps but the garment covers those leg roots,
compose source body, fitted straps, original foreground legs, then the visible
garment and its intentional ink. Determine ownership per item/view rather than
using that example as a universal layer stack.

An approximate 3D leg volume can cut false wedges or stray rows into a depth
render even when the garment mesh is intact. Inspect item-only and holdout passes
to trace such cuts before editing the source body or erasing garment pixels.
Retain full cloth; use the correct source ownership for leg occlusion and adjust
only the implicated proxy/visibility pass. Show mask-on, mask-off and colored
ownership proofs on the actual body. Verify body hashes and source overlay RGB,
inspect transparency, and reopen the saved layered document. These checks do not
replace visual review of contact, edge quality or complete wrapping.

For hats, horns and other head equipment, resolve the selected head model as
the fit recipient. Author its fit once per head geometry, independently of
Thin/Standard/Hulk/Fat body builds. Missing body variants or unfinished runtime
head placement do not block a head-only fit. The engine later positions the
separate head and its equipment; do not bake either into a body texture.

Lock the body, cardinal camera, physical scale, common canvas and contact. The
current examples use 512×1024 at contact (256,950); these are authoring coordinates,
not a universal native sprite size. West mirrors east only when permitted.

Before construction, record the per-view fit contract from section 6 of the
main skill: contact/coverage regions and their extent, orientation, visible/hidden
portions, depth and body/item ownership on the exact selected model. Annotated
images or labeled fit controls may supply the explanation. After the contextual
refinement, compare every facing with that contract before extraction; a usable
surface or correct anchor point alone does not establish structural fit.

## Optional contextual refinement; required preparation when selected

The optional decision is whether to refine at all, not whether to prepare the
segmentation reference. The following steps apply when refinement is selected.
Whole-body red keying enables extraction; it does not guarantee shape preservation.

Keep the submitted prompt short. Inspect the metadata and fit contract internally;
do not narrate them to ImageGen. The references already show the recipient, build,
pose and equipment. Include only the requested surface change, fixed shape/views
and the red-recipient/neutral-equipment color separation. Avoid redundant anatomy
descriptions, demographic labels, long negative lists, workflow history and
explanations of later extraction code. Add a detail only when it changes the
requested visual result or resolves an ambiguity in the references.

For example: "Fit the mail in image 2 onto the red figure in image 1. Add bold
black outlines and clean interlinked rings. Keep the shapes, three views and
placement unchanged. Keep exposed figure areas red and all equipment grayscale,
with crisp boundaries. Return the dressed red figure on transparency."

1. Construct the complete garment in Blender, fit it to the actual recipient
   body/head proxy and overlay its cardinal renders on the registered source.
   Recolor the entire recipient, including its outlines and shadows, into a
   saturated red/dark-red segmentation palette. Retain alpha, shading, coordinates
   and scale; keep the untouched body as the authoritative anatomical source.
   Supply neutral grayscale equipment separately in the same registered frame.
   This whole-recipient key is not the later red foreground-leg ownership mask.
2. Provide the red-recipient and neutral-garment references for contextual
   refinement, using the concise prompt contract above. Consult construction
   and item descriptions internally; send only indispensable visual details
   absent from the references. Preserve the exact prompt, input/output and hashes.
   Require every exposed recipient pixel, including contours, to remain red and
   equipment to stay neutral, with crisp boundaries and no red lighting on cloth.
   Request the dressed red recipient; remove the keyed red from that exact output
   to extract clothing. Preserve the removed-body mask separately. Never transfer
   generated recipient RGB into the original body. Treat generated body
   preservation as a proposal, never as registered truth.
   Before extraction, apply section 4's structural inspection to every facing.
   Check actual coverage and connected construction, including straps reaching
   over the full foot height/instep and joining their intended anchors. If the
   refined source is structurally unusable, reject it and reattempt contextual
   generation with explicit corrections; retain both attempts and the decision.
   Do not confuse this with a second call to isolate the item. Persistent failure
   returns to editable construction; extraction/fitting cannot conceal the defect.
3. If the refined candidate is selected, derive cloth from that same output.
   Otherwise use the complete direct garment render and record the fallback. Do not make a second
   ImageGen call to isolate it: a new drawing changes cuffs, proportions and lines.
   Exclude mannequin RGB, backdrop and body contours from actual visible fabric.
4. Keep complete cloth concealed by the body **before final 2D fitting**.
   The Blender mesh supplies hidden material; reconstruct only missing pixels
   in a selected refinement, without changing the already fitted 3D shape. Keying cannot recover
   hidden material. Record authored continuation separately, using visible fabric
   and explicit garment-side envelopes. Inspect closed holes and exterior-connected
   notches. A real neckline remains an opening; a hand-shaped missing region used
   only for draw order does not belong in canonical cloth alpha.

Retain source, reconstructed regions and full transparent cloth. Do not hide a
poor source by showing only its final masked composition. Do not change source
drawings between technique comparisons. An accepted facing may retain its earlier
successful registration while other facings are improved from the same drawing.

## Controlled fitting

Map source garment landmarks to the fixed body's corresponding neckline,
shoulders, cuffs, waist and hem. Preserve already aligned parts and record the
frozen region. A whole-image scale/translation is a useful baseline, not a mandate.

- Three bands: upper region adjusts, middle connects continuously, lower region
  stays at its selected baseline. Use garment landmarks, not equal thirds of a
  mostly transparent canvas. In skirt/trouser classes the relevant regions differ.
- Nine cells: add left sleeve, torso and right sleeve control when shared width
  cannot fit both sleeves. Adjacent cells share boundary coordinates. Keep the
  minimum required freedom; do not invent a generalized mutation-clothing solver.
- Sample the intact source through one coordinate map using appropriate alpha
  handling. Retain full output cloth, frozen-region evidence and all control points.
  Do not cut the bitmap into independently rescaled tiles with disconnected seams.

For arm-bearing recipients, inspect exterior fit **and** cuff overlap. Restoring original arm pixels alone
does not establish garment coverage. Existing painted masks may be wrong targets:
distinguish true sleeve coverage from exposed-hand outlines before fitting to them.
Do not cover an entire hand merely to make an inherited coverage-map count zero.

## Body visibility with natural openings

Paint visibility on the fixed unclothed model for that garment class and facing:
T-shirt-like, trousers-like, skirt-like, robe-like, etc. This defines which original
body surfaces render above that item. Aprons, boots, hats, eyewear and gloves need
their own ownership; do not add sleeve machinery to an object without sleeves.

Only for a recipient with visible arms, represent an ordinary cuff as fabric wrapping around an arm: a smooth editable
Bezier cross-section aligned to the actual fitted sleeve opening. Keep continuous
tangents, complete forearm/hand ownership and intended shoulder coverage. Avoid
straight diagonal-plus-horizontal spurs, arbitrary circles or corner-rounding
that ignores the garment. Preserve the front cuff's intended visible ink rim.

Rasterize curves with supersampling/antialiasing. Do not blur body or cloth art to
hide fit errors. White selects original body above cloth, black selects none,
gray represents edge coverage. Clip by actual body alpha so painted regions
cannot invent anatomy. Retain full body, full cloth, semantic mask and any derived
overlay separately. Apply visibility only after complete fitting, with independent
body and equipment tint. Do not draw bare hands over gloves or another held item.

## One-entry evidence and advancement

Log the actual sequence on the currently active clothing entry: source identity,
metadata/reference/construct, contextual output, full cloth reconstruction, fit
controls, curved masks, painted body, full facings, mask-off/on, neutral and Qud
tints, and intended-size view. Reuse accepted generation inputs without inventing
a new ImageGen call. Record which facings or constraints needed no transformation.

Review once for consequential source/fit/palette/ownership errors and correct
them coherently. Do not create a per-edit game test cycle. Mark generation-ready
only when the entry's authoring requirements are satisfied; keep native acceptance
pending. Finish that entry before activating another. Workflow invalidation
preserves all history, removes readiness and requires a new per-entry process log.

## Worked adult dromad evidence

The exact current example is preserved under `art/conversion/fit-dromad-cloth-robe/`:

- `red-key-v1/`: actual contextual source and keying experiment.
- `regional-fit-v1/fit-regions.py`: source completion and three-band/nine-grid
  trials, with `source-packet.json` and per-method control coordinates/results.
- `curved-mask-v1/curve-cuffs.py`: smooth sleeve-opening mask trial, editable SVG
  curves, painted body and identical-cloth old/new comparisons.
- `late-mask-v3/assembly-east.png`: profile the user requested to keep unchanged.

These scripts are worked dromad-specific implementations, not generic launchers.
Their adult arm rectangles, row ranges and sampling windows must not be copied
blindly to other bodies. Reuse the sequence and math with each new registered
body's source packet. The HTML reports show the full input-to-output history;
earlier failed comparisons retain their correction and provenance notes.
