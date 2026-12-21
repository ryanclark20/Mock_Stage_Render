# Layout and lighting comparison

[Scene directory](../README.md) · [Live demos](https://ryanclark20.github.io/Mock_Stage_Render/)

## London square

| Earlier layout | New high street |
| --- | --- |
| [![Cottage row](London_cottages.png)](London_cottages.png) | [![Town square](../London/full/E.png)](../London/full/E.png) |

The camera still faces E. The new crop includes the uphill road. The
elevated clock tower and lit windows behind the first row carry the eye
into the distance. [Inspect the 16-bit depth map](../London/depth/E.png).

## The mausoleum

| Original gallery | Close vault |
| --- | --- |
| [![Wide gallery](../full/E.png)](../full/E.png) | [![The memorial in scattered light](../Vault/full/E.png)](../Vault/full/E.png) |

The two versions share the chalk limestone shader. The new room has a
projecting balcony, a steeper sightline and stronger contact shadows.
The shaft of light is visible in the dust. Compare the illuminated lip
of the parapet to the dark recess beneath it. [Inspect the vault](../Vault/README.md).

## Scrooge’s bedchamber

| Evening | Ghost cue |
| --- | --- |
| [![Evening at the mantel](../Bedchamber/full/D.png)](../Bedchamber/full/D.png) | [![Cold light at the mantel](../Bedchamber/Ghost/full/D.png)](../Bedchamber/Ghost/full/D.png) |

[Compare the stills](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/review.html#compare/D/full) or [play the two cues](https://ryanclark20.github.io/Mock_Stage_Render/Christmas_Carol/Bedchamber/Motion/index.html#ghost).

## Earlier lighting studies

These pairs hold the geometry and framing fixed within each row.
Click through for the full-resolution 1920 × 581 frames.

| Original | Directional light and contact shadows |
| --- | --- |
| [![London at dusk before](London_before.png)](London_before.png) | [![London at dusk after](London_cottages.png)](London_cottages.png) |
| [![Mausoleum before](Mausoleum_before.png)](Mausoleum_before.png) | [![Mausoleum after](../full/E.png)](../full/E.png) |

In London, look at the shadow along the central gable and the light on the
brick around the door. In the crypt, compare the profiles of the columns,
the shadow inside each arch and the depth of the lettering on the monument.

## Winter daylight

![London in daylight](../London/Day/full/E.png)

[Day and dusk in the theater](../London/README.md) · [Mausoleum framing studies](../Original_gallery.md)

The Blender scenes use Cycles. The **Contact shadow** nodes sample nearby
geometry on the masonry and trim. Adjust the **Occlusion strength** factor
in the material to ease the shadows if the projected image loses detail.
The theater camera, screen shapes and stage lighting stay fixed between cues.
