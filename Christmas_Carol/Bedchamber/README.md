# Scrooge’s bedchamber

[Late evening in the theater](Audience.png) · [Editable Blender set](Bedchamber.blend) · [Local viewer](review.html) · [Six masked projections](Six_projections.png)

![The bed recess seen from the stage](Set_bed.png)

Warm candlelight catches the fluting around the bed. A line of cold light
falls across the wool coverlet. A polished brass knocker catches
the light across the room, and a few embers glow beneath the looking glass.
The window glass is opaque, with no exterior and no lettering in the scene.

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

Open **review.html** from the local Bedchamber folder. Choose A–F and
**Full**, **Masked** or **Depth**. Click the picture for its original size.
On GitHub, use the links in the table.

![All six bedchamber screens](Six_projections.png)

| Screen | Full frame | Masked | Depth |
| --- | --- | --- | --- |
| A · Frosted sash | [Full](full/A.png) | [Masked](masked/A.png) | [16-bit](depth/A.png) |
| B · Door knocker | [Full](full/B.png) | [Masked](masked/B.png) | [16-bit](depth/B.png) |
| C · Linen press | [Full](full/C.png) | [Masked](masked/C.png) | [16-bit](depth/C.png) |
| D · Last embers | [Full](full/D.png) | [Masked](masked/D.png) | [16-bit](depth/D.png) |
| E · Four-poster | [Full](full/E.png) | [Masked](masked/E.png) | [16-bit](depth/E.png) |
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
**Set_inside** and **Set_bed** show the room with its coffered ceiling.
**Set_overview** omits the ceiling. The side-seat camera is in House.

The main walls stand 23.5 ft from stage center with an 11.5 ft ceiling.
The bed wall steps back to 27.22 ft, with the front posts 19.8 ft from
the center along the E axis. These are scenic choices. All six scenic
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
