# Firelight · Scrooge’s bedchamber

[Across the stage](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/Motion/Audience.mp4) · [Hearth](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/Motion/D.mp4) · [Play the loops](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/Motion/index.html) · [Blender playback](Bedchamber_Loop.blend)

![The mantel candles and the fire behind the iron grate](Hearth.webp)

**10 seconds · 24 fps · 240 frames · silent**

Open [the motion viewer](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/Motion/index.html) in a browser.
Select **Ghost cue** to compare [the room after the lights go out](../Ghost/).
The hearth detail opens first. Select **Full** for the whole projection, **Masked** for
the provisional outline, or **Audience** for D, E and F across the stage.
Pause and use **−1** or **+1** to step through the join in either direction.
The viewer uses WebM on browsers without H.264 support.

| A | B | C | D | E | F |
| --- | --- | --- | --- | --- | --- |
| [Sash](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/Motion/A.mp4) | [Door](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/Motion/B.mp4) | [Linen press](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/Motion/C.mp4) | [Hearth](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/Motion/D.mp4) | [Recess](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/Motion/E.mp4) | [Velvet](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/Motion/F.mp4) |

## Playback and projection

Keep the six lettered MP4s beside **Bedchamber_Loop.blend**. Open the
House scene, press Space to play, or render a frame to inspect the screens.
The movie textures loop on frames 1–240. The other scenes retain the
original still set. The fire and candles are baked into these camera views.
Changing the scenery or camera requires a new bake.

The web previews use a bottom row of padding for 4:2:0 encoding. The
viewer and Blender exclude that row. For synchronized projection, use
the six matching files from the local **renders/Bedchamber-Loops/masked**
folder on one shared playback clock, with looping on and no extra hold or
crossfade. Use **full** if your media server supplies the masks. Both sets
are 1920 × 581 lossless RGB H.264. Check for RGB decoding support before
rehearsal. The screen profiles remain provisional.

## How the test works

Blender projects each of the sixteen flame meshes through its scenic lens
and renders two lighting passes. Their difference controls local changes
on the walnut, polished brass and firebrick. Each candle has its own
flicker. Neighbors share a little drift. Two layers of rising turbulent
flames sit behind the grate using the Cycles depth pass. The audience
preview reprojects changes onto the still House render through the actual
screen planes. The loop uses periodic motion sampled from 0 through 239.
The unencoded image at 240 matches 0 exactly and is omitted.

To regenerate from the project root, use Blender 5.3, Python with NumPy
and OpenCV, and FFmpeg with ffprobe, libx264, libx264rgb, libwebp and
libvpx. Keep the approved still renders, depth maps and blend together.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
$scene = 'Christmas_Carol/Bedchamber/Bedchamber.blend'
& $blender -b --factory-startup $scene --python-exit-code 1 -P scripts/bedchamber_bake.py
python scripts/bedchamber_motion.py
python scripts/bedchamber_web.py
& $blender -b --factory-startup $scene --python-exit-code 1 -P scripts/bedchamber_playback.py
python scripts/check_bedchamber_motion.py
```

The check verifies the phase endpoints, frame count, timestamps, first
RGB frame of each master and the size of the last-to-first step against
other steps in each MP4. The larger lossless files are generated locally.
