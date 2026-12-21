# London square

[Scene directory](../README.md) · **[Open live demo](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/London/review.html)** · [All six screens](Six_projections.png) · [Blender model](London_Square.blend)

A road climbs past the coach arch to the clock tower. The two cues share the same streets, cottages and chimney stacks. No lettering appears in the artwork.

[![Screen E · High street](full/E.png)](full/E.png)

## Live demo

Compare the same streets at dusk and in winter daylight. Open **[Compare](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/London/review.html#compare)** and drag the divider. Choose **Audience** for the view across the stage or select a screen from **A–F**.

## Screenshots

| Gaslit dusk · Audience | Winter daylight · Audience |
| --- | --- |
| [![Gaslit dusk from the seats](Audience.png)](Audience.png) | [![Winter daylight from the seats](Day/Audience.png)](Day/Audience.png) |

Daylight casts long shadows across the paving. At dusk the lamps and windows trace the route through the square.

| Version | Seats | Stage | Interior | Detail | Plan |
| --- | --- | --- | --- | --- | --- |
| Gaslit dusk | [Audience](Audience.png) | [Stage center](Stage_center.png) | [Inside](Set_inside.png) | [Street](Set_street.png) | [Overhead](Set_overview.png) |
| Winter daylight | [Audience](Day/Audience.png) | [Stage center](Day/Stage_center.png) | [Inside](Day/Set_inside.png) | [Street](Day/Set_street.png) | [Overhead](Day/Set_overview.png) |

[Daylight files](Day/README.md) · [Daylight model](Day/London_Day.blend) · [Lighting studies](../Lighting/README.md)

## Projection files

**1920 × 581 PNG** · Keep all six images upright. Use **Full** when the media server applies the mask. **Masked** has opaque black corner cuts on the left for A, C and E and on the right for B, D and F.

[![Gaslit dusk · Six masked outputs](Six_projections.png)](Six_projections.png)

| Screen | Gaslit dusk | Winter daylight | Depth |
| --- | --- | --- | --- |
| A · The croft | [Full](full/A.png) · [Masked](masked/A.png) | [Full](Day/full/A.png) · [Masked](Day/masked/A.png) | [Dusk](depth/A.png) · [Day](Day/depth/A.png) |
| B · Coach yard | [Full](full/B.png) · [Masked](masked/B.png) | [Full](Day/full/B.png) · [Masked](Day/masked/B.png) | [Dusk](depth/B.png) · [Day](Day/depth/B.png) |
| C · Orchard bend | [Full](full/C.png) · [Masked](masked/C.png) | [Full](Day/full/C.png) · [Masked](Day/masked/C.png) | [Dusk](depth/C.png) · [Day](Day/depth/C.png) |
| D · Mill lane | [Full](full/D.png) · [Masked](masked/D.png) | [Full](Day/full/D.png) · [Masked](Day/masked/D.png) | [Dusk](depth/D.png) · [Day](Day/depth/D.png) |
| E · High street | [Full](full/E.png) · [Masked](masked/E.png) | [Full](Day/full/E.png) · [Masked](Day/masked/E.png) | [Dusk](depth/E.png) · [Day](Day/depth/E.png) |
| F · Market steps | [Full](full/F.png) · [Masked](masked/F.png) | [Full](Day/full/F.png) · [Masked](Day/masked/F.png) | [Dusk](depth/F.png) · [Day](Day/depth/F.png) |

[Daylight six-screen sheet](Day/Six_projections.png) · [Example depth map](depth/E.png)

## Production notes

The croft includes a handcart and distant spire. B looks through the arch and C passes a fruit stall. D follows the brick row. E leads to the clock tower and F turns down the market steps.

Each 16-bit grayscale PNG stores linear Cycles Z in full-frame coordinates.
Black is zero, white is 250 ft or farther, including the sky. Multiply an
unsigned sample by 250 / 65535 for feet. Read as data without a display
transform. The images are single-sample geometry passes. They omit the smoke
and participating air to keep the distances clean. They are for compositing
and inspection, not projector calibration.

The virtual eye remains at 5 ft above stage center. The artistic shift
relative to each calibrated camera is −0.227 for A, C and E, −0.262 for B,
−0.242 for D and −0.236 for F. Each shift is in horizontal sensor widths.
The masking pass restores the physical camera calibration. Screen profiles
and venue mapping are still provisional. These are still images.

### Editing the set

Open either Blender file and choose **Set_street**, **Set_inside** or
**Set_overview** from the Scene menu to walk around the model. The overhead
cutaway omits fog. The dark distant roofs are scenic silhouettes.
**Panel A** through **Panel F** render one street each, with the other
five plots omitted for performance. The panel compositor adds distance
haze and lens glow. **House** uses the packed results on the six screens.
After manual changes, render the affected panels and replace their packed
screen images in House. Work on a copy to preserve hand edits.

- [town_plan.py](../../scripts/town_plan.py) holds the road widths, offsets,
  levels, lot positions and street furniture in feet. Each plot uses local
  X across the screen and Y away from the stage. Vary the alignment of a
  street first, then place the buildings along it. Keep the road open in
  the camera view. Change both cues from this same plan.
- [scenic_look.py](../../scripts/scenic_look.py) contains reusable brick,
  tile, paving, window and depth shading. The surface height signals drive
  bump normals. Modeled steps, curb stones, roof courses and near cobbles
  cast real shadows. Material occlusion darkens joints and contact points.
- [london.py](../../scripts/london.py) builds the geometry, places lights
  and makes the atmospheric volume. For another set, adjust the density of
  **Cold air** for scattering near the lights and **Distance haze** in the
  compositor for distant contrast. Keep the depth range fixed between cues.

## Rebuild

Run from the repository root in PowerShell. Save edits to a separate copy
before rebuilding. These commands replace the generated London files.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
& $blender -b --factory-startup Mock_Stage.blend --python-exit-code 1 -P scripts/london.py --
& $blender -b --factory-startup --python-exit-code 1 -P scripts/projection_sheet.py -- --london
& $blender -b --factory-startup Mock_Stage.blend --python-exit-code 1 -P scripts/london.py -- --day
& $blender -b --factory-startup --python-exit-code 1 -P scripts/projection_sheet.py -- --london --day
```

Add `--test` to either london.py command to test E at dusk or E and B
by day. Look under `.local` for the results. Use `--views` for the three
small set previews. Use `--full-only` to render just the six full frames
and `--reuse` to package the existing frames and render the masks and previews.
Use `--survey` to check all six camera crops at reduced resolution.
Regenerate the comparison sheet after changing any masks.
