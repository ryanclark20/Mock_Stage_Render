# Layout and lighting comparison

## London square

| Earlier layout | New high street |
| --- | --- |
| [![Cottage row](London_cottages.png)](London_cottages.png) | [![Town square](../London/full/E.png)](../London/full/E.png) |

The camera still faces E. The new crop includes the uphill road. The
elevated clock tower and lit windows behind the first row carry the eye
into the distance. [Inspect the 16-bit depth map](../London/depth/E.png).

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

[Day and dusk in the theater](../London/README.md) · [Mausoleum framing studies](../README.md)

The Blender scenes use Cycles. The **Contact shadow** nodes sample nearby
geometry on the masonry and trim. Adjust the **Occlusion strength** factor
in the material to ease the shadows if the projected image loses detail.
The theater camera, screen shapes and stage lighting stay fixed between cues.
