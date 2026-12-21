# The mausoleum

[Scene directory](../README.md) · **[Open live demo](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Vault/review.html)** · [All six screens](Six_projections.png) · [Blender model](Mausoleum.blend)

The stone balcony stands about 6 ft beyond the assumed stage edge. Light cuts through dust above the memorial and catches the piers of the upper walkway.

[![Screen E · Marley’s memorial](full/E.png)](full/E.png)

## Live demo

Compare the original gallery with the close vault. Open **[Compare](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Vault/review.html#compare)** and drag the divider. Choose **Audience** for the view across the stage or select a screen from **A–F**.

## Screenshots

| Close vault · Audience | Original gallery · Audience |
| --- | --- |
| [![Close vault from the seats](Audience.png)](Audience.png) | [![Original gallery from the seats](../Audience.png)](../Audience.png) |

Compare the same seat in both rooms. The scenic lenses and room dimensions change while the physical screens stay fixed.

| Version | Seats | Stage | Interior | Detail | Plan |
| --- | --- | --- | --- | --- | --- |
| Close vault | [Audience](Audience.png) | [Stage center](Stage_center.png) | [Inside](Set_inside.png) | [Gallery](Set_gallery.png) | [Overhead](Set_overview.png) |
| Original gallery | [Audience](../Audience.png) | [Stage center](../Stage_center.png) | [Inside](../Set_inside.png) | [Gallery](../Set_gallery.png) | [Overhead](../Set_overview.png) |

[Side seat](Side_seat.png) · [Original side seat](../Side_seat.png) · [Original gallery and framing studies](../Original_gallery.md) · [Original model](../Mausoleum.blend)

## Projection files

**1920 × 581 PNG** · Keep all six images upright. Use **Full** when the media server applies the mask. **Masked** has opaque black corner cuts on the left for A, C and E and on the right for B, D and F.

[![Close vault · Six masked outputs](Six_projections.png)](Six_projections.png)

| Screen | Close vault | Original gallery | Depth |
| --- | --- | --- | --- |
| A · Funerary urn | [Full](full/A.png) · [Masked](masked/A.png) | [Full](../full/A.png) · [Masked](../masked/A.png) | [16-bit](depth/A.png) |
| B · Five to midnight | [Full](full/B.png) · [Masked](masked/B.png) | [Full](../full/B.png) · [Masked](../masked/B.png) | [16-bit](depth/B.png) |
| C · Hourglass | [Full](full/C.png) · [Masked](masked/C.png) | [Full](../full/C.png) · [Masked](../masked/C.png) | [16-bit](depth/C.png) |
| D · Crescent moon | [Full](full/D.png) · [Masked](masked/D.png) | [Full](../full/D.png) · [Masked](../masked/D.png) | [16-bit](depth/D.png) |
| E · Marley’s memorial | [Full](full/E.png) · [Masked](masked/E.png) | [Full](../full/E.png) · [Masked](../masked/E.png) | [16-bit](depth/E.png) |
| F · Stone cross | [Full](full/F.png) · [Masked](masked/F.png) | [Full](../full/F.png) · [Masked](../masked/F.png) | [16-bit](depth/F.png) |

[Original six-screen sheet](../Six_projections.png) · [Lighting studies](../Lighting/README.md)

The depth maps cover the close vault. Check the profiles and black levels on site.

## Production notes

The inner balcony edge is about 25 ft from center. The walls rise 40 ft in eighteen bays. These dimensions belong to the virtual set. The side seat is in section D, row D, seat 13.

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

## Rebuild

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
