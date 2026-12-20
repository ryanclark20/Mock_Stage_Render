# Scrooge’s bedchamber

[The ghost’s entrance](Ghost/) · [Cold stills](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/Ghost/index.html) · [Audience loop in mist](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/Ghost/Motion/Audience.mp4)

[Late evening in the theater](Audience.png) · [Editable Blender set](Bedchamber.blend) · [Still viewer](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/review.html) · [Six masked projections](Six_projections.png)

[Firelight animation](Motion/) · [Hearth loop](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/Motion/D.mp4) · [Audience loop](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/Motion/Audience.mp4) · [Motion viewer](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/Motion/index.html)

![Frosted window, red velvet and candlelight](Set_drapery.png)

The bed is a physical stage prop. Screen E leaves the center of the walnut
recess clear, framed by two brass sconces and tied velvet. The other walls
hold the closed door, linen press, hearth and frosted sash windows. There is
no exterior view or lettering in the projections.

## Lighting and drapery study

| First pass | Second pass |
| --- | --- |
| [![Original drapery](study/first_A.png)](study/first_A.png) | [![Gathered velvet](full/A.png)](full/A.png) |

Open **Compare curtains** in the [still viewer](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/review.html) and drag the
divider across screen A. The hanging points now have different spacing,
with folds shaped independently from the brass rings to the hem. The
cords gather the fabric at different heights. Compare the tied pair here
with the nearly closed curtains on [F](full/F.png).

The raised walnut panels catch narrow highlights along their beveled edges.
Grain, wax and tarnish vary across the surfaces. Each sash pane has its
own frosted rim, and the light through the glass falls off toward the sill.

## From the seats

![Audience view looking toward E](Audience.png)

[Stage center](Stage_center.png) · [Side seat in section D](Side_seat.png)

The side view looks toward E from the modeled section D, row D, seat 13.
The room studies below hide the seats and screens to show the architecture
around the 38 ft stage.

| Inside | Overhead |
| --- | --- |
| [![Across the room](Set_inside.png)](Set_inside.png) | [![The set with its roof removed](Set_overview.png)](Set_overview.png) |

## Projection files

Open the [bedchamber viewer](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/review.html). Choose A–F and
**Full**, **Masked** or **Depth**. Click the picture for its original size.
The table below links to individual images.

![All six bedchamber screens](Six_projections.png)

| Screen | Full frame | Masked | Depth |
| --- | --- | --- | --- |
| A · Frosted sash | [Full](full/A.png) | [Masked](masked/A.png) | [16-bit](depth/A.png) |
| B · Door knocker | [Full](full/B.png) | [Masked](masked/B.png) | [16-bit](depth/B.png) |
| C · Linen press | [Full](full/C.png) | [Masked](masked/C.png) | [16-bit](depth/C.png) |
| D · Last embers | [Full](full/D.png) | [Masked](masked/D.png) | [16-bit](depth/D.png) |
| E · Paneled recess | [Full](full/E.png) | [Masked](masked/E.png) | [16-bit](depth/E.png) |
| F · Drawn velvet | [Full](full/F.png) | [Masked](masked/F.png) | [16-bit](depth/F.png) |

Each 1920 × 581 still stays upright. Use **full** when the playback system
applies the screen shape. Use **masked** for the provisional alternating
corner cuts with opaque black outside. The **depth** images store linear
camera distance, from black at the eye to white at 34 ft. The geometry
pass excludes the dust. Check the dark walnut, burgundy fabric and candle
highlights under show lighting. The masks still need venue measurements
and projector alignment.

## In Blender

Open **Bedchamber.blend** in Blender 5.3. The **House** scene uses packed
stills. **Panel A** through **Panel F** share the same modeled room.
**Set_inside** and **Set_drapery** show the room with its coffered ceiling.
**Set_overview** omits the ceiling. The side-seat camera is in House.

The main walls stand 23.5 ft from stage center with an 11.5 ft ceiling.
The wall behind E steps back to 27.22 ft. This is a scenic choice.
The physical bed’s size and blocking are independent of the model.
All six scenic
cameras share the 5 ft center eye. Their near-level framing keeps a
domestic scale. The original calibrated Output cameras handle the masks.

The [bedchamber builder](../../scripts/bedchamber.py) controls the joinery,
drapery, fittings and lights. The [interior output
script](../../scripts/interior_output.py) sets up the cameras, depth pass
and projection exports. After hand edits in Blender, rerender the affected
panels and replace the packed House images. Keep hand edits in a separate
file before rebuilding from the project root.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
& $blender -b --factory-startup Mock_Stage.blend --python-exit-code 1 -P scripts/bedchamber.py --
& $blender -b --factory-startup --python-exit-code 1 -P scripts/projection_sheet.py -- --bedchamber
```

Append **--test** to the first command for a quick E render, **--survey**
for six small proofs, or **--views** for the three set studies. These write
to .local. **--reuse** packs the existing full frames and rebuilds the
study views and masks without rerendering the projection art.
Use **--refresh D** to rerender only the hearth and repackage all six screens.
For edits to shared geometry or lighting, rebuild all six.
