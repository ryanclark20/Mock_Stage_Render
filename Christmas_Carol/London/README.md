# London square · A Christmas Carol

The stage sits in a winter market square. The cottages give way to taller
brick houses, timber-framed gables and an arch over the coach entrance.
Follow the lettering on the comparison sheets to find each street. No
letters appear on the buildings or in the playback files.

**For local review**, open [review.html](review.html) in a browser with
the London folder intact. Select a section, choose **Compare** and move
the divider. Switch to **Depth** to check the distance to the facades.
On GitHub, use the images and table below.

## Winter daylight

![The winter sun on the cottages](Day/Set_street.png)

A low sun casts long shadows. The gas lamps are off, the windows reflect
the sky, and dark smoke rises above the brick stacks.

[Across the square](Day/Set_inside.png) · [Overhead](Day/Set_overview.png) · [Stage center](Day/Stage_center.png) · [Blender scene](Day/London_Day.blend)

## Gaslit dusk

![Looking toward the cottages from the street](Set_street.png)

Warm gas lamps and hearth light pick out the doorways. Cooler light grazes
the gables and snow, and the chimney smoke catches the last light of the sky.

[Across the square](Set_inside.png) · [Overhead](Set_overview.png) · [Stage center](Stage_center.png) · [Blender scene](London_Square.blend)

## From the audience

| Winter daylight | Gaslit dusk |
| --- | --- |
| [![Day](Day/Audience.png)](Day/Audience.png) | [![Dusk](Audience.png)](Audience.png) |

[Lighting comparison](../Lighting/README.md) · [Mausoleum](../README.md)

## Six projections

[Daylight comparison sheet](Day/Six_projections.png) · [Dusk comparison sheet](Six_projections.png)

Each PNG is 1920 × 581. Choose a full frame if the playback system supplies
its own mask. The masked files have opaque black corners. The letters on
the comparison sheets identify the screens and are absent from the artwork.

| Section | Daylight | Dusk | Viewed from stage center |
| --- | --- | --- | --- |
| A | [Full](Day/full/A.png) · [Masked](Day/masked/A.png) | [Full](full/A.png) · [Masked](masked/A.png) | Left cut |
| B | [Full](Day/full/B.png) · [Masked](Day/masked/B.png) | [Full](full/B.png) · [Masked](masked/B.png) | Right cut |
| C | [Full](Day/full/C.png) · [Masked](Day/masked/C.png) | [Full](full/C.png) · [Masked](masked/C.png) | Left cut |
| D | [Full](Day/full/D.png) · [Masked](Day/masked/D.png) | [Full](full/D.png) · [Masked](masked/D.png) | Right cut |
| E | [Full](Day/full/E.png) · [Masked](Day/masked/E.png) | [Full](full/E.png) · [Masked](masked/E.png) | Left cut |
| F | [Full](Day/full/F.png) · [Masked](Day/masked/F.png) | [Full](full/F.png) · [Masked](masked/F.png) | Right cut |

## Streets and depth

| Section | Sightline | Depth map |
| --- | --- | --- |
| A | The croft, handcart and distant spire | [A](depth/A.png) |
| B | Coach yard and passage through the arch | [B](depth/B.png) |
| C | Orchard bend and fruit stall | [C](depth/C.png) |
| D | Mill lane beside the brick row | [D](depth/D.png) |
| E | High street rising to the clock tower | [E](depth/E.png) |
| F | Market steps and the turning lane | [F](depth/F.png) |

![Geometry depth in section E](depth/E.png)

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

## Editing the set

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
