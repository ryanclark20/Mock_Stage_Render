# London square at dusk

Eighteen brick cottages face the stage. Each has a cross gable, a projecting
bay, an oak porch, diamond glazing and a pair of clay chimney pots. A little
snow catches on the tiles. The cottage lights vary from room to room and
the plumes share a single wind direction around the square.

![Looking toward the cottages from the street](Set_street.png)

## From the audience

![The view across the stage toward E](Audience.png)

[Stage-center view](Stage_center.png) · [Unmasked section E](full/E.png) · [Compare the mausoleum](../README.md)

## Six projections

![All six clipped images in section order](Six_projections.png)

Each PNG is 1920 × 581. Choose a full frame if the playback system supplies
its own mask. The masked files have opaque black corners. The letters on
the comparison sheet identify the screens and are absent from the artwork.

| Section | Full frame | Masked from stage center |
| --- | --- | --- |
| A | [A.png](full/A.png) | [Left cut](masked/A.png) |
| B | [B.png](full/B.png) | [Right cut](masked/B.png) |
| C | [C.png](full/C.png) | [Left cut](masked/C.png) |
| D | [D.png](full/D.png) | [Right cut](masked/D.png) |
| E | [E.png](full/E.png) | [Left cut](masked/E.png) |
| F | [F.png](full/F.png) | [Right cut](masked/F.png) |

The virtual eye is 5 ft above the center of the stage. A vertical shift
of −0.201 in the scenic cameras brings the porches into frame while keeping
the chimney smoke visible. The masking pass uses the original calibration.
Screen positions, corner profiles and playback mapping need a venue check.
The smoke is modeled with procedural volumes. These are still images.

## Walk around the set

![Looking across the circular stage and snowy square](Set_inside.png)

[Overhead model](Set_overview.png) · [Editable Blender scene](London_Square.blend)

Open the file in Blender 5.3 and choose **Set_street**, **Set_inside** or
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
```

For a quick test, add `--test` after the first command's final separator.
It renders section E to `.local/study.png`. Use `--views` for the three
small set previews. Use `--full-only` to render just the six full frames
and `--reuse` to package the existing frames and render the masks and previews.
Regenerate the comparison sheet after changing any masks.
