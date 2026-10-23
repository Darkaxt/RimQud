# Regional garment fitting and curved body visibility

Workflow version: **regional-curved-v1**, approved by the user on 2026-10-20.
New/revised garments now begin with [blender-first-v1](blender-to-2d.md): a
registered recipient proxy, complete garment model, depth/material masks and
direct cardinal renders. The regional/curved ownership rules below still apply.
For material finishing, use an accepted Blender material or generate a flat
material swatch from the selected material reference and apply it in Blender.
This default was selected by the user on 2026-10-23 after the mail-material trial.
ImageGen does not redraw the outfit, body or facings. Direct fitted renders with
manual finishing remain valid without an ImageGen attempt. A complete Blender
garment supplies hidden material; no AI isolation or painted reconstruction of
its existing hidden mesh is required. Regional fitting below applies to imported
or historical raster garments, not to fixing a newly mapped Blender material.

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

Footwear is eligible only with actual supporting anatomy or an explicitly
accepted support/attachment. Do not fit/render shoes directly on a footless
stump or woolly knee, invent feet in a proxy, or add anatomy to the body without
explicit authorization. Keep unsupported footwear withheld from approved sets.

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

Before correcting an apparent headgear intersection, compare the head proxy's
projections with the exact destination head textures in every required view at
the same camera, scale and pivot. Update a mismatched proxy, then fit the complete
item around that recipient. If the proxy already matches, correct the item rather
than changing the source head to accommodate it. Numerical clearance and intact
geometry require a final visual contact/occlusion check, including chin cords.

Lock the body, cardinal camera, physical scale, common canvas and contact. The
current examples use 512×1024 at contact (256,950); these are authoring coordinates,
not a universal native sprite size. West mirrors east only when permitted.

Before construction, record the per-view fit contract from section 6 of the
main skill: contact/coverage regions and their extent, orientation, visible/hidden
portions, depth and body/item ownership on the exact selected model. Annotated
images or labeled fit controls may supply the explanation. Compare the mapped
Blender renders in every facing with that contract before readiness; a usable
surface or correct anchor point alone does not establish structural fit.

## Default material route: generate the surface, render the fitted model

1. Fit the complete garment in Blender to the actual recipient and retain the
   registered source body, geometry, camera, scale and ownership controls. Fix
   structural defects in the model before judging a new surface material.
2. Reuse a suitable accepted material, or supply ImageGen only an actual material
   crop/reference and request a flat seamless swatch. Do not attach a recipient,
   a dressed character or rendered outfit views. Keep the prompt short and visual;
   omit body descriptions, internal fit contracts and object dimensions.
   Example: "Create a seamless square grayscale chain-mail texture based on this
   reference. Clear interlinked rings, uniform size, crisp dark outlines,
   restrained gray metal shading. Flat material swatch filling the image, with no
   garment shape, folds, perspective or lighting gradient."
3. Screen the returned swatch for credible links, repeated pattern scale, clean
   tiling, neutral tint and unwanted baked shading. Preserve the exact input,
   prompt, output and hashes. An appealing swatch is not yet a fitted garment.
4. Apply the texture to the existing garment mesh using suitable UVs or surface
   projection. Record mapping scale, orientation, seams and blend settings.
   Blender owns volume shading and fixed-camera facings; keep material tint
   separate from body tint. Preserve bold exterior and selective internal ink.
   A shared mapping value alone does not prove equal physical ring size: inspect
   distortion and course continuity on torso, barrel and junction surfaces.
5. Render all required facings in the original common frame, then compose with
   unchanged original-body pixels and existing source-bound ownership masks.
   Inspect silhouette, contact, girths behind legs, material scale and linework
   at full resolution and intended sprite size. If form seems flat, compare a
   clay render to distinguish deficient geometry from material shading. Correct
   missing chest/waist volume in Blender; a swatch cannot invent that volume.
6. Save the packed editable `.blend`, material and mapping controls, complete
   item-only renders, visibility passes and original-body compositions. Verify
   unchanged source bodies and relevant geometry/camera controls, and reopen
   saved layered compositions. Red-key removal and three-band/nine-cell bitmap
   fitting are not steps in this material-only route.

The initial mail trial is preserved at
`local/limbless-pilot-v1/equipment/mail-material-trial-v1/`: material reference,
exact prompt, generated swatch, packed scene, cardinal material/clay renders and
receipt. Its world-space box projection is a trial setting, not a universal UV
recipe or proof that every ring is undistorted. The user's selection establishes
the default route; it does not close outstanding garment or native acceptance.

## Historical whole-outfit red-key experiment

This is an alternative only when explicitly requested; it is not the default
material workflow or a readiness requirement. Retain its provenance when reading
older reports. If explicitly reused, fit the garment first, then submit only one
already-dressed composite: neutral clothing over a recipient whose entire visible
RGB, including contours and shading, is solid intense red `#FF0000`. Preserve
alpha and keep garment black ink neutral. Separate undressed-body and equipment
attachments are not the submission. Use a brief clothing-only edit request.

Extract clothing from that exact output, retain the removed-body mask, and never
transfer generated recipient RGB to the original. Review generated geometry,
black body-outline remnants, alpha and registration before selection. Complete
any genuinely missing hidden cloth from the editable source; keying cannot
recover occluded material. Retain rejected attempts. If shape changes, use direct
Blender art rather than concealing the defect with masks or repeated retries.

## Controlled fitting for imported or historical raster garments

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
metadata/reference/construct, selected material route, exact generated swatch
when used, mapping controls and packed model, full/visible renders, source-body
ownership masks, full facings, mask-off/on, neutral and Qud tints, and intended-size
view. Record contextual output, reconstruction and raster fit controls only for
a historical/imported route that actually uses them. Reuse accepted generation inputs without inventing
a new ImageGen call. Record which facings or constraints needed no transformation.

Review once for consequential source/fit/palette/ownership errors and correct
them coherently. Do not create a per-edit game test cycle. Mark generation-ready
only when the entry's authoring requirements and required independent agent
approval are satisfied; apply the main skill's review contract to every required
facing and recipient fit. Main-author inspection cannot replace approval. Keep native acceptance
pending. Finish that entry before activating another. Workflow invalidation
preserves all history, removes readiness and requires a new per-entry process log.

## Worked adult dromad evidence

This historical raster example is preserved under `art/conversion/fit-dromad-cloth-robe/`:

- `red-key-v1/`: actual contextual source and keying experiment.
- `regional-fit-v1/fit-regions.py`: source completion and three-band/nine-grid
  trials, with `source-packet.json` and per-method control coordinates/results.
- `curved-mask-v1/curve-cuffs.py`: smooth sleeve-opening mask trial, editable SVG
  curves, painted body and identical-cloth old/new comparisons.
- `late-mask-v3/assembly-east.png`: profile the user requested to keep unchanged.

These scripts are worked dromad-specific implementations, not generic launchers.
Their adult arm rectangles, row ranges and sampling windows must not be copied
blindly to other bodies. Reuse its math only for a raster-registration need on
the exact new registered body; do not reintroduce it into the material-only route. The HTML reports show the full input-to-output history;
earlier failed comparisons retain their correction and provenance notes.
