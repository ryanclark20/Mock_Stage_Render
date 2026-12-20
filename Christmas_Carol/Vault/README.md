# A Christmas Carol · The close vault

[Open the comparison](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Vault/review.html) · [Editable Blender scene](Mausoleum.blend) · [Earlier gallery](../README.md)

![Marley's memorial, section E](full/E.png)

The stone balcony turns around the stage in eighteen short bays. Its inner
edge is about 25 ft from center, roughly 6 ft beyond the assumed 19 ft
stage radius. The outer wall rises to 40 ft. These are virtual set dimensions.
The theater, seats and physical screens remain in their original locations.

## From the audience

| Original gallery | Close vault |
| --- | --- |
| [![Original audience view](../Audience.png)](../Audience.png) | [![Close audience view](Audience.png)](Audience.png) |

[Oblique close-up from section D, row D, seat 13](Side_seat.png) · [Stage center](Stage_center.png) · [Inside the set](Set_inside.png) · [Gallery](Set_gallery.png) · [Overhead](Set_overview.png)

The wide studies show an open-top scenic model. The audience preview shows
the actual images mapped to the six provisional screen shapes. Open the
[comparison viewer](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Vault/review.html). Try **Audience** and **Compare**, then move the divider. The same
seat is used for both audience views. The set study viewpoints change with
the size of the room.

## Projection plates

![All six outputs with the alternating corner cuts](Six_projections.png)

Use the full frames if playback supplies masks or the masked images for the
current corner profiles. The black corners are opaque. These are 1920 × 581
stills. Check black levels, mapping and the corner cuts on site before use.

| Section | Full | Masked | 16-bit depth |
| --- | --- | --- | --- |
| A · Funerary urn | [Full](full/A.png) | [Masked](masked/A.png) | [Depth](depth/A.png) |
| B · Five to midnight | [Full](full/B.png) | [Masked](masked/B.png) | [Depth](depth/B.png) |
| C · Hourglass | [Full](full/C.png) | [Masked](masked/C.png) | [Depth](depth/C.png) |
| D · Crescent moon | [Full](full/D.png) | [Masked](masked/D.png) | [Depth](depth/D.png) |
| E · Jacob Marley | [Full](full/E.png) | [Masked](masked/E.png) | [Depth](depth/E.png) |
| F · Stone cross | [Full](full/F.png) | [Masked](masked/F.png) | [Depth](depth/F.png) |

## Changing the sense of scale

The **Vault lens** cameras share the 5 ft stage-center eye. A 33.5 mm
lens on a 36 mm sensor looks up 25.95° so the piers converge and the
upper wall continues beyond the screen. The **Output** cameras keep their
original calibration for masking. Use the tilted lenses to change the
artwork and leave the calibrated cameras alone.

The original limestone shader is shared with the earlier gallery. Ambient
occlusion reaches 2.25 ft into the joints. Narrow shafts scatter through
a dust volume, with softer light on the reliefs and candles at the two
inscriptions. The **Solid depth** layer excludes dust. Its linear map runs
from black at the eye to white at 46 ft. The compositor uses it to soften
the rear wall. London uses a different distance range for the open streets.

The House scene uses six packed stills. After a manual edit, render the
affected Panel scenes and replace the corresponding packed images. Keep
a copy of hand edits before rebuilding. From the repository root run

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
& $blender -b --factory-startup Mock_Stage.blend --python-exit-code 1 -P scripts/mausoleum.py -- --vault
& $blender -b --factory-startup --python-exit-code 1 -P scripts/projection_sheet.py -- --vault
& $blender -b --factory-startup --python-exit-code 1 -P scripts/crypt_seat.py
```

Append **--test** to the first Blender command to preview E, **--survey**
for all six low-resolution views, or **--views** for the wide studies in
.local. The [vault builder](../../scripts/vault.py) controls the ring,
lenses and lighting. The [mausoleum generator](../../scripts/mausoleum.py)
supplies the stone, monuments and theater packaging. Leaving off **--vault**
regenerates the earlier gallery instead.
