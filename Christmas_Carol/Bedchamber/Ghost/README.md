# Scrooge’s bedchamber · The ghost’s entrance

[Scene notes](../README.md) · **[Open live demo](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/Motion/index.html#ghost)** · [Audience loop](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/Ghost/Motion/Audience.mp4) · [Blender playback](Motion/Ghost_Loop.blend)

The flames are already out. Smoke trails from sixteen wicks as the mist crosses the walnut walls. Only the banked coals still cast a warm glow.

[![The ghost’s entrance · The hearth](Motion/Hearth.webp)](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/Motion/index.html#ghost)

## Live demo

**10 seconds · 24 fps · Silent**. Choose **Firelight** or **Ghost cue** to compare the same moment. Select **Full** for the whole projection, **Masked** for the outline or **Audience** for screens D, E and F across the stage. Pause and use **−1** or **+1** to step across the join.

## Screenshots

| Audience | Stage center |
| --- | --- |
| [![From the seats](Audience.png)](Audience.png) | [![From the stage](Stage_center.png)](Stage_center.png) |

The stills are the opening frames of the lossless loops. [Open the still gallery](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/Ghost/index.html).

## Projection files

| Screen | Full still | Masked still | Review loop |
| --- | --- | --- | --- |
| A · Sash window | [Full](full/A.png) | [Masked](masked/A.png) | [Play MP4](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/Ghost/Motion/A.mp4) |
| B · Door knocker | [Full](full/B.png) | [Masked](masked/B.png) | [Play MP4](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/Ghost/Motion/B.mp4) |
| C · Linen press | [Full](full/C.png) | [Masked](masked/C.png) | [Play MP4](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/Ghost/Motion/C.mp4) |
| D · Hearth | [Full](full/D.png) | [Masked](masked/D.png) | [Play MP4](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/Ghost/Motion/D.mp4) |
| E · Paneled recess | [Full](full/E.png) | [Masked](masked/E.png) | [Play MP4](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/Ghost/Motion/E.mp4) |
| F · Drawn velvet | [Full](full/F.png) | [Masked](masked/F.png) | [Play MP4](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/Ghost/Motion/F.mp4) |

## Production notes

The six silent loops run for 10 seconds at 24 fps. Each matching PNG is
the exact first frame of its lossless master. Hold the still as needed,
then start frames 1–240 on the same clock and wrap directly to 1. No
crossfade or duplicate end frame is needed. The still and the loop both
start after the candles go out.

The local **renders/Ghost-Loops.zip** has the full and masked stills and
lossless RGB H.264 masters at 1920 × 581. Use the full images if the media
server handles masking. Verify RGB support, black levels and screen
outlines at the theater. The screen geometry is provisional.

Keep the six lettered review MP4s alongside **Ghost_Loop.blend**.
In the House scene, press Space to play or render a frame to check the
projection surfaces. The review MP4s use independently encoded frames to
keep the faint mist consistent around the join. Blender and the viewer
crop their single bottom padding row. The viewer also supports WebM.

## Rebuild

The cold pass uses the original scenic cameras and mesh instances.
Blender removes the flame meshes from the render, extinguishes the candle
lights, and relights the room with reflected moonlight. Smoke starts at
the projected wicks. Procedural, depth-weighted mist and residual coal
heat are composited into the projection images. These effects are baked
for the six camera angles. The audience loop uses the House render and
the motion reprojected through its three visible screen planes.

Use the [same tools as the firelight pass](../Motion/README.md) and run
from the project root with the original bedchamber and depth maps in place.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
& $blender -b --factory-startup Christmas_Carol/Bedchamber/Bedchamber.blend --python-exit-code 1 -P scripts/bedchamber_bake.py -- --ghost
python scripts/ghost.py stills
& $blender -b --factory-startup .local/ghost/Cold.blend --python-exit-code 1 -P scripts/ghost_house.py
python scripts/ghost.py loops
python scripts/ghost.py house
python scripts/ghost.py web
& $blender -b --factory-startup .local/ghost/Cold.blend --python-exit-code 1 -P scripts/bedchamber_playback.py -- --ghost
python scripts/check_ghost.py
```
