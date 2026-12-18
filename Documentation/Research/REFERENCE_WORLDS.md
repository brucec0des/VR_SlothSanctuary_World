# Reference worlds

## Archive review | 2026-12-17

Visually reviewed all 50 images across the supplied archive and its parent gallery (24 and 26, respectively). Reference images are not redistributable project assets. Images show appearance only, not shader, physics, licensing, world scale or Quest performance. World names below describe reference groups; where the image does not show the title, the grouping is provisional.

| Reference | Visible detail | First test in the three-area pilot |
| --- | --- | --- |
| Euphoria group (provisional) | Soft warm halos sit on the torch flames and overhead bulbs; cyan water turbulence and a bright rim read clearly against purple stone; the lawn game's dark surface stays legible under restrained lighting. | In the pool zone, author a blue-green base surface and a single localized turbulence layer first; test torch and string-light halos individually before enabling a bank of them. |
| Spirit Cave group (provisional) | Small blue/green clusters sit against near-black walls while a few large violet and orange shapes stand out. Cave walkways remain legible without uniformly bright surfaces. | In the garden, make cyan/green plants read with opaque or cutout bright texture accents first; reserve a small number of additive halos for focal plants. Keep the path edge visible with a non-glowing fallback. |
| Fairy Forest Quest | Loading-image title is visible inside a triangular legacy layout. Adjacent forest frames show a dense hanging canopy, oversized mushrooms and small luminous points; their exact world attribution is not independently verified. | In the lounge/garden, use the silhouette of dense hanging foliage at a distance, but test simplified canopy cards and near-player leaf detail separately. Don't infer current artwork dimensions or transition logic from the old screenshot. |
| Campfire group (provisional) | Stones and log seating frame a readable, warm pool around the fire. Still frames cannot show roasting or food state. | Test grab, heating and consumption with native components in a scratch world before adding the campfire to production. Use a bright local ground patch as the visual baseline; measure any dynamic spill separately. |

Broader retreat references favor framed ridge views, warm timber structures tucked under the canopy, and narrow turquoise waterfalls. Keep tall occluding foliage between rooms and preserve one clear ridge view at the chosen reveal; check occlusion remains enabled and measure it on device rather than assuming a dense silhouette is cheap.
 
## Euphoria follow-up and benchmark provenance

[Project reference report](https://github.com/brucec0des/VR_SlothSanctuary_World/issues/2) records directory values supplied by the owner: **Spirit Cave 70 FPS, Euphoria 53 FPS, Fairy Forest Quest 63 FPS, Cyberpunk Atmosphere 42 FPS**. The owner describes Euphoria as feeling smooth and recorded a roughly **93-second** normal-speed route from conversation pit to central hub to Grotto hot tub. These numbers are reported directory screenshots, not currently reproduced, not independent frame-time captures, and not comparable under a controlled player count, temperature, or refresh rate. Don't translate “smooth” into native FPS or relax Sloth Sanctuary's 72 FPS target. Use the route as a pacing and encounter-density reference, not evidence of loading/culling mechanics.

The same report describes luminous tree veins, looped framed pictures, translucent speaker rings, stage color changes, darts, and a drive-in with selectable seating. Treat these as observed/reported presentation cues. No source evidence establishes audio reactivity, independent floor animation, the tree shader, media activation logic, or exact multiplayer rules. [Living tree trial](SHADERS_AND_LIGHTING.md#living-tree-add-motion-on-a-thin-native-overlay-before-sourcing-a-new-tree) preserves existing bark and qualifies a narrow effect first.
