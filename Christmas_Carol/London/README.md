# London square · winter daylight and gaslit dusk

Eighteen brick cottages face the stage. Each has a cross gable, a projecting
bay, an oak porch, diamond glazing and a pair of clay chimney pots. These
two lighting cues use the same house positions, screen masks and camera.
Neither cue includes shop lettering.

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

The virtual eye is 5 ft above the center of the stage. A vertical shift
of −0.201 in the scenic cameras brings the porches into frame while keeping
the chimney smoke visible. The masking pass uses the original calibration.
Screen positions, corner profiles and playback mapping need a venue check.
The smoke is modeled with procedural volumes. These are still images.

## Walk around the set

Open either file in Blender 5.3 and choose **Set_street**, **Set_inside** or
**Set_overview** from the Scene menu. The three views include the stage,
snow and paving. The outer silhouettes supply distant rooftops.
**Panel A** through **Panel F** render the cottage scenery alone.
**House** shows a snapshot of all six images on the theater screens.

The cottages are grouped by street in instanced collections. Use the
Outliner's Blender File view to find the original collections. The tile,
brick and smoke materials are procedural. After manual edits, render the
affected panels, replace their packed images in House and pack again.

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
Regenerate the comparison sheet after changing any masks.
