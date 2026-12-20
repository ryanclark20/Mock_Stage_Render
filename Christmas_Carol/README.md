# A Christmas Carol · The mausoleum

**[Open all five previews](https://ryanclark20.github.io/Mock_Stage_Render/)**

**[See the new close vault](Vault/README.md)** · [Audience](Vault/Audience.png) · [Six projections](Vault/Six_projections.png) · [Compare views](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Vault/review.html)

![Close vault around the stage](Vault/Set_inside.png)

## Original gallery

This is a still projection study for the six screens in the round. The editable
scene uses chalk-grey limestone, stepped capitals, interrupted balustrades, iron
chains, barred windows and two surviving flames. Angled daylight catches
the fluted columns and the edges of the arches. Contact shadows deepen the
joints in the balustrade. The candle casts warm light near the inscription.

[Compare the lighting](Lighting/README.md) · [London square](London/README.md)

![Complete mausoleum](Set_overview.png)

The [interior](Set_inside.png) and [walkway](Set_gallery.png) views show
the scenery surrounding the round wooden stage. These open-roof studies
omit the seating and projection hardware. The added stone paving, steps and
lower gates are scenic design choices. The stage is shared with the house.

## Lower-level framing studies

The two variants use the same seat, lens and physical screen positions as
[the original audience preview](Audience.png). Each shifts the six scenic
camera windows down by the specified amount at the gallery plane 57 ft from
stage center. This changes the virtual framing only. The effect varies with
depth. The calibrated camera framing remains in the original file.

| Framing | Audience | Detail | Lighting |
| --- | --- | --- | --- |
| 4 ft lower | [Wide](Lower_4ft/Audience.png) | [Center screen](Lower_4ft/Detail.png) | Original |
| 8.5 ft lower | [Wide](Lower_8.5ft/Audience.png) | [Center screen](Lower_8.5ft/Detail.png) | Added light on the gates |

Each variant contains an independent Blender file and full and masked
frames. The eye object's **Lower framing (ft)** property controls the
scenery cameras. As in the original study, the House uses packed stills.
To create both sets from the original saved file, run from the repository root.

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -b --factory-startup Christmas_Carol\Mausoleum.blend --python-exit-code 1 -P scripts/crypt_framing.py -- 4 8.5
```

Substitute a single number above 0 and up to 12 to try another framing.
Offsets of 7 ft and greater get extra gate light. Use `--test` with the
offset for a quick Panel E preview in `.local`. Regenerating the same
offset replaces that variant's generated files.

## Viewing and playback

Open [Mausoleum.blend](Mausoleum.blend) in Blender 5.3. The House scene
contains the six packed PNGs on the original projection surfaces. Render with
F12 for the audience view. Switch to a Panel scene for the actual 3D set.
The gallery is shared across all six cameras. Its repeated architectural
parts use collection instances. Changes to the source geometry affect all copies.

![View across the stage](Audience.png)

[Stage center](Stage_center.png) · [All six masked outputs](Six_projections.png)

Each PNG is 1920 × 581. Keep the artwork upright on every channel. The
alternating cut corners are already accounted for. Use one of these sets.

- [full](full) contains complete frames for playback systems that apply a mask.
- [masked](masked) uses black outside the provisional six-point screen profiles.
  The black corners are opaque. There is no projector warp or edge blending.

| Section | Detail | Profile viewed from center |
| --- | --- | --- |
| A | Draped chains over funerary urn | Left cut |
| B | Clock at five minutes to midnight | Right cut |
| C | Hourglass | Left cut |
| D | Crescent moon relief | Right cut |
| E | Jacob Marley monument | Left cut |
| F | Stone cross | Right cut |

The demo uses the provisional stage-center eye, 5 ft above the deck, and the
screen layout stored in the master. Actual projection size, physical masks,
black level and playback mapping still need a venue test. Check dark detail on
the balustrade and the letters on the monument under show lighting.

## Rebuild

Run from the repository root in PowerShell. This replaces the generated demo
and its images. Save any custom edits in a separate copy first.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
& $blender -b --factory-startup Mock_Stage.blend --python-exit-code 1 -P scripts/mausoleum.py --
& $blender -b --factory-startup --python-exit-code 1 -P scripts/projection_sheet.py
```

The generator uses the saved master, leaving it unchanged. After updating
theater.json, regenerate the master first with scripts/build.py. The set is
built for the current provisional bearings and elevation. Recheck framing
after changes. Add `--test` after the separator for a quick E render in
`.local/study_crypt.png`. Add `--reuse` to reuse all six already rendered full
frames when regenerating the packaged study, masks and previews.

The House preview is a snapshot. It will not follow geometry or lighting
edits in the panel scenes until the six renders are refreshed. Standard
rebuilds recreate the geometry from the script. For manual edits in Blender,
render each panel into its full PNG, then replace its packed House image
with the new PNG and pack again. The file uses CPU rendering as a portable
default. The generator uses OptiX if available.
