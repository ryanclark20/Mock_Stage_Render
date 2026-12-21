# Scrooge’s bedchamber

[Scene directory](../README.md) · **[Open live demo](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/review.html)** · [All six screens](Six_projections.png) · [Blender model](Bedchamber.blend)

Tied velvet and brass sconces frame the walnut recess on E. The bed is a physical prop on stage. The frosted windows conceal the exterior.

[![Screen E · Paneled recess](full/E.png)](full/E.png)

## Live demo

Compare the candlelit room with the ghost’s entrance. Open **[Compare](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/review.html#compare)** and drag the divider. Choose **Audience** for the view across the stage or select a screen from **A–F**.

## Screenshots

| Evening · Audience | Ghost cue · Audience |
| --- | --- |
| [![Evening from the seats](Audience.png)](Audience.png) | [![Ghost cue from the seats](Ghost/Audience.png)](Ghost/Audience.png) |

The stills show the room before and after the lights go out. The two motion cues below add flickering light or smoke and drifting mist.

| Version | Seats | Stage | Interior | Detail | Plan |
| --- | --- | --- | --- | --- | --- |
| Evening | [Audience](Audience.png) | [Stage center](Stage_center.png) | [Inside](Set_inside.png) | [Drapery](Set_drapery.png) | [Overhead](Set_overview.png) |
| Ghost cue | [Audience](Ghost/Audience.png) | [Stage center](Ghost/Stage_center.png) | — | — | — |

[Side seat](Side_seat.png) · [Ghost still gallery](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/Ghost/index.html) · [Curtain comparison](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/review.html#curtains)

## Motion cues

Both cues loop for ten seconds at 24 fps. Select a preview to play it.

| Firelight | The ghost’s entrance |
| --- | --- |
| [![Candles and a low fire](Motion/Hearth.webp)](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/Motion/index.html#firelight) | [![Mist and embers](Ghost/Motion/Hearth.webp)](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/Motion/index.html#ghost) |
| [Play loop](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/Motion/index.html#firelight) · [Audience](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/Motion/Audience.mp4) · [Cue notes](Motion/README.md) | [Play loop](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/Motion/index.html#ghost) · [Audience](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/Ghost/Motion/Audience.mp4) · [Cue notes](Ghost/README.md) |

## Projection files

**1920 × 581 PNG** · Keep all six images upright. Use **Full** when the media server applies the mask. **Masked** has opaque black corner cuts on the left for A, C and E and on the right for B, D and F.

[![Evening · Six masked outputs](Six_projections.png)](Six_projections.png)

| Screen | Evening | Ghost cue | Depth |
| --- | --- | --- | --- |
| A · Sash window | [Full](full/A.png) · [Masked](masked/A.png) | [Full](Ghost/full/A.png) · [Masked](Ghost/masked/A.png) | [16-bit](depth/A.png) |
| B · Door knocker | [Full](full/B.png) · [Masked](masked/B.png) | [Full](Ghost/full/B.png) · [Masked](Ghost/masked/B.png) | [16-bit](depth/B.png) |
| C · Linen press | [Full](full/C.png) · [Masked](masked/C.png) | [Full](Ghost/full/C.png) · [Masked](Ghost/masked/C.png) | [16-bit](depth/C.png) |
| D · Hearth | [Full](full/D.png) · [Masked](masked/D.png) | [Full](Ghost/full/D.png) · [Masked](Ghost/masked/D.png) | [16-bit](depth/D.png) |
| E · Paneled recess | [Full](full/E.png) · [Masked](masked/E.png) | [Full](Ghost/full/E.png) · [Masked](Ghost/masked/E.png) | [16-bit](depth/E.png) |
| F · Drawn velvet | [Full](full/F.png) · [Masked](masked/F.png) | [Full](Ghost/full/F.png) · [Masked](Ghost/masked/F.png) | [16-bit](depth/F.png) |

Depth maps use the room geometry shared by the two cues. The **depth** images store linear
camera distance, from black at the eye to white at 34 ft. The geometry
pass excludes the dust. Check the dark walnut, burgundy fabric and candle
highlights under show lighting. The masks still need venue measurements
and projector alignment.

## Production notes

The side seat is in section D, row D, seat 13.

### Lighting and drapery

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

### Editing the set

Open **Bedchamber.blend** in Blender 5.3. The **House** scene uses packed
stills. **Panel A** through **Panel F** share the same modeled room.
**Set_inside** and **Set_drapery** show the room with its coffered ceiling.
**Set_overview** omits the ceiling. The side-seat camera is in House.

The main walls stand 23.5 ft from stage center with an 11.5 ft ceiling.
The wall behind E steps back to 27.22 ft. This is a scenic choice.
The physical bed’s size and blocking are independent of the model.
All six scenic cameras share the 5 ft center eye. Their near-level framing keeps a
domestic scale. The original calibrated Output cameras handle the masks.

## Rebuild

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
