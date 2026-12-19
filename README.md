# A Christmas Carol

**Scenic review · Six projections in the round**

The audience previews show the artwork on the six separate screens in the
mock theater. The set views show the modeled scenery around the stage with
the seats and projection equipment hidden. Screen size, placement and corner
cuts are provisional. Click any image for the full-size render.

[London square](#london-square) · [The mausoleum](#the-mausoleum) · [Theater model](#theater-model)

## London square

Follow the wet road uphill from the gas lamps to the clock tower. On the
other screens the road narrows into an alley, passes under a coach arch,
or bends past a striped market stall. A single street plan drives both
lighting cues. There are no signs or lettering on the buildings.

Open [the comparison viewer](Christmas_Carol/London/review.html) from a
local checkout to slide between daylight and dusk or inspect scene depth.
For review on GitHub, use the images and links below.

### Winter daylight

![Winter daylight on the high street, section E](Christmas_Carol/London/Day/full/E.png)

[Across the square](Christmas_Carol/London/Day/Set_inside.png) · [Street view](Christmas_Carol/London/Day/Set_street.png) · [All six screens](Christmas_Carol/London/Day/Six_projections.png) · [Blender file](Christmas_Carol/London/Day/London_Day.blend)

### Gaslit dusk

![Amber windows and chimney smoke, section E](Christmas_Carol/London/full/E.png)

[Across the square](Christmas_Carol/London/Set_inside.png) · [Street view](Christmas_Carol/London/Set_street.png) · [All six screens](Christmas_Carol/London/Six_projections.png) · [Blender file](Christmas_Carol/London/London_Square.blend)

| Day from the audience | Dusk from the same seat |
| --- | --- |
| [![Day](Christmas_Carol/London/Day/Audience.png)](Christmas_Carol/London/Day/Audience.png) | [![Dusk](Christmas_Carol/London/Audience.png)](Christmas_Carol/London/Audience.png) |

[London exports and scene notes](Christmas_Carol/London/README.md) · [Compare the layouts and lighting](Christmas_Carol/Lighting/README.md)

## The mausoleum

![A view across the balcony to Marley's monument](Christmas_Carol/full/E.png)

Chalk-grey stone, bare branches and a single candle frame Marley's name.
The three views below use the same audience seat. Compare how much of the
balcony and the iron gates you want above the actors.

| Original gallery | 4 ft lower | 8.5 ft lower |
| --- | --- | --- |
| [![Gallery](Christmas_Carol/Audience.png)](Christmas_Carol/Audience.png) | [![Both levels](Christmas_Carol/Lower_4ft/Audience.png)](Christmas_Carol/Lower_4ft/Audience.png) | [![Iron gates](Christmas_Carol/Lower_8.5ft/Audience.png)](Christmas_Carol/Lower_8.5ft/Audience.png) |
| Tall windows and urns | Arches and inscription | Gates with added light |

[Inside the set](Christmas_Carol/Set_inside.png) · [All six screens](Christmas_Carol/Six_projections.png) · [Close-up at 4 ft](Christmas_Carol/Lower_4ft/Detail.png) · [Close-up at 8.5 ft](Christmas_Carol/Lower_8.5ft/Detail.png) · [Blender file](Christmas_Carol/Mausoleum.blend) · [Scene notes and exports](Christmas_Carol/README.md)

## Theater model

Open [Mock_Stage.blend](Mock_Stage.blend) in Blender 5.3 to inspect the stage,
seating, test cards and cameras. It works without MCP.

![Overview with the pit toward sections A and B](preview/house.png)

## Try the rig

1. Start in the House scene. Press Numpad 0 to leave the camera and orbit.
   The black faces nearest the overview camera are the backs of the screens.
2. Use the Scene selector to choose Panel A through Panel F. F12 renders a
   registration card. Each panel has its own aspect ratio and camera.
3. In the Outliner select **EYE | move to reframe all panels** under **03 Shared viewpoint**.
   Move it inside the ring. Lens and shift drivers keep the cameras aligned
   with the physical surfaces. Alt-G resets the height too, so use the Item
   panel to return to X 0, Y 0, Z 5 ft. Move only the eye, not the cameras.
4. Save your experiments under another filename. Rebuilding replaces the generated master.

![Audience study looking toward E](preview/audience.png)

## Working dimensions

Edit [theater.json](theater.json), then rebuild. Lengths use feet. Stage center
at deck level is the origin. +Y points toward E, +X toward the A/F aisle.
Azimuth is counterclockwise from +X. Blender stores the geometry in meters.

| Input | Current interpretation |
| --- | --- |
| Stage | 38 ft assumed diameter, including the apron, based on the supplied depth. Stage height above the house floor is a provisional 1.5 ft. |
| House | Section locations and gaps follow the overall plan. Seat blocks approximate the six detail drawings. The assumed rise is 0.45 ft per row. Individual seat counts, accessible spaces and aisle geometry are schematic. |
| Pit | The plan supplies an arc near A/B. Its lift top can use `pit`, `auditorium` or `stage`. Pit level is 4.5 ft below auditorium level. |
| Panels | Vertical, 45 ft from center to the plane, bottom 11 ft above the deck and 11 ft tall. Each spans 70% of the tangent width of a 60° sector, about 36.4 ft. These are trial values. |
| Shape | A six-point approximation from an angled photo. B/D/F have a clipped right edge as seen from center. A/C/E have the reflected outline. The starting orientation is unconfirmed. |

The 52 ft width, 25 ft height, 10.5/14.5 ft wings, apron steps and two pit descriptions
(40 ft wide by 3–9 ft deep and 46.5 ft wide by 8–14 ft deep) need reconciliation
with the circular plan. They are not modeled as surveyed geometry. The model
is for projection studies only. It omits railings, access routes and rigging.

Each section overrides any screen default. An explicit `width` takes precedence
over `section_width_fraction`. Use a convex `outline_uv` in counterclockwise order,
with (0,0) at lower left and (1,1) at upper right. Only the outline mirrors.
Measure a screen's full width and height, both corner cuts, bottom height,
distance from center and tilt before using the rig for show media. A straight-on
photo or existing playback mask helps separate the outline from camera perspective.

## Build and render

Run PowerShell in the project folder. Blender's bundled Python is sufficient.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
& $blender --background --factory-startup --python-exit-code 1 --python scripts/build.py -- --preview
& $blender --background --factory-startup Mock_Stage.blend --python-exit-code 1 --python scripts/render_cards.py
```

Omit `-- --preview` for a faster build. The generator checks each outline vertex
against Blender's camera projection at the configured eye, at a displaced eye
and again after restoring it. The second command writes six PNGs to `renders/`.
These are screen-space tests. Confirm projector resolution, output assignment,
masking and playback warping separately.

For a future set, use a copy of the project. Add objects to **06 Scenery** and
exclude **04 Screen test cards** in the panel view layers. Panel scenes omit the
auditorium and studio lights. Add the environment lighting and world, increase
Cycles bounces and samples from the test settings, and apply a matching outline
mask at compositing or playback. The solid cards themselves do not mask scenery.

## Optional live connection

Use the [Blender Lab add-on](https://www.blender.org/lab/mcp-server/) and
[Codex MCP settings](https://developers.openai.com/codex/mcp/). The local setup
uses add-on and server v1.0.3, a Python virtual environment, and a project-only
Codex configuration. These machine-specific files are excluded from Git.
The server can execute Python with Blender's permissions. Keep the add-on on
localhost, use it only in a trusted environment and stop it when finished.

```powershell
python -m venv .venv-blender
.\.venv-blender\Scripts\python.exe -m pip install "git+https://projects.blender.org/lab/blender_mcp.git@2cea8d566dde07fbac28a61d698909d69724e853#subdirectory=mcp"
.\.venv-blender\Scripts\python.exe scripts/check_mcp.py
```

The last command reads the running scene's object summary. Register the absolute
path to `.venv-blender\Scripts\blender-mcp.exe` as the stdio command under
`[mcp_servers.blender]` in the trusted project's `.codex/config.toml`.
Verify with `codex mcp get blender`. No local language model is required.
