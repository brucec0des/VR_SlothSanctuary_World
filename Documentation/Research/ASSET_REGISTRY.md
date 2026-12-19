# Asset registry

## Quaternius Palm Tree — technical candidate only

[Creator-posted download](https://poly.pizza/m/A6cKJYFsIb), $0, FBX/glTF. The source labels it CC0 under the [CC0 1.0 dedication](https://creativecommons.org/publicdomain/zero/1.0/); copying, modification and redistribution generally permitted under the dedication without attribution. Keep artist, source and license with the archive. Not a visual selection or replacement for existing foliage. Actual file, triangles, LODs, materials and texture resolution not inspected; memory and performance unknown. No Drive copy or link yet.

Prefer the built-in Unity FBX importer (no additional package). First check the existing vegetation assets and archive for duplicates; evaluate only if no reusable equivalent. In a scratch scene inspect mesh triangles/materials per LOD, remap any material to a host-supported one, validate with the Builder, and compare a repeatable density sweep on Quest 3 with shadows off/on. No native SDK dependency for the mesh; Altspace Builder acceptance and device performance untested.

## Owner-selected daytime HDRIs — original 2K variants archived

| Source | Exact original archived | Source size | Verified SHA-256 |
| --- | --- | ---: | --- |
| [Rainforest Trail](https://polyhaven.com/a/rainforest_trail) | `rainforest_trail_2k.hdr` | 7,671,316 bytes | `2e90cae8db4d85d50040d4e57bd1448d7ddc29d2f795c902896763fd4011cee0` |
| [Nature Reserve Forest](https://polyhaven.com/a/nature_reserve_forest) | `nature_reserve_forest_2k.hdr` | 7,457,457 bytes | `82f0bc12d7e5b8c2bc76652dd0275f9bb45f1c1962ddb4343cdf5abd7777e1bd` |

Free, [Poly Haven asset license](https://polyhaven.com/license): CC0, redistribution/modification permitted for the assets themselves; this does not cover site imagery or branding. Both are unmodified publisher variants, Radiance 2048×1024. Publisher MD5s matched; no third-party binaries in Git. Private project Asset Library → **03 — Skyboxes** contains both originals and `Poly_Haven_Forest_HDRI_Provenance.txt`; verified private links are in the project research Activity, not this public repo. No polygon count or additional Unity package for the textures. Import a scratch copy as a cubemap or through the host-supported skybox path; check output after Builder export. A 2048×1024 equirectangular texture with mips would be ~21.3 MiB at RGBAHalf before generated cubemap/probe copies, not the disk cost or measured Quest memory. Use one trial panorama at a time and verify actual imported face resolution/format, sky selection behavior and device cost.

### First-pass spatial waterfall candidates

- [Small Cascade #0507](https://bigsoundbank.com/small-cascade-s0507.html) and [Small waterfall #0219](https://bigsoundbank.com/small-waterfall-2-s0219.html), CC0, $0. Mono WAV originals plus provenance in Asset Library / 04 — Environmental Audio; upload SHA-256 confirmed. [Audio notes](ENVIRONMENTAL_AUDIO.md) give exact PCM specs, import steps and test gate. For this audio-only pair, triangle count and textures are not applicable. No required plugin dependency beyond the existing native audio setup; pinned SDK and Quest playback pending.

### Day and night rainforest beds (source-verified candidates)

[Orinoco noon](https://freesound.org/people/missteik/sounds/259510/) and [Ecuador at night](https://freesound.org/people/pmoss2/sounds/516157/), both $0 and CC0 as listed individually. [Audio findings](ENVIRONMENTAL_AUDIO.md) record author, format, import and test notes. Originals not archived; compatibility and memory unmeasured.

- [Blue Nebulae 1](https://www.spacespheremaps.com/blue-nebulae-spheremaps/) (Space Spheremaps, $0, publisher CC0 with separate no-AI-training/no-scraping site terms): 10,000×5,000 RGB PNG master; 11,873,998 bytes. Original and provenance archived in Asset Library / 03 — Skyboxes, checksum read back. [Day/night notes](DAY_NIGHT_CYCLE.md) specify the 2K derivative test; not used in production and Quest behavior unverified.

- **Blue Nebulae 1 Quest test derivative**: 2048×1024 RGB PNG, 921,840 bytes; source and rights as above, resized with horizontal wrapping. Verified in Asset Library / 03 — Skyboxes with separate provenance. Candidate for the world sky API, not deployed; [test and estimated runtime cost](DAY_NIGHT_CYCLE.md).

- [Walk in the rainforest](https://commons.wikimedia.org/wiki/File:Walk_in_the_rainforest.ogg) by ezwa, public-domain dedication recorded by source; $0. Verified Commons upload: 460,110-byte mono Vorbis Ogg, 44.1 kHz, 30.511 s. Archived with provenance in 04 — Environmental Audio. [Import caveats and test](ENVIRONMENTAL_AUDIO.md).

- **Not acquired:** [ChiliMilk URP_Water](https://github.com/ChiliMilk/URP_Water) (MIT; verified depth/opaque graph dependency) and [PolyOne Free Pack](https://assetstore.unity.com/packages/vfx/shaders/free-pack-water-shader-urp-352382) (Asset Store EULA; no verified Creator SDK import). [Water decision notes](WATER_AND_PARTICLES.md) favor retaining the native terrace setup.

- [Quaternius Soda](https://poly.pizza/m/IqXSdKUMnY), $0, CC0, verified GLB 2.0: 472 triangles, two materials, no texture images. Archived in 06 — Interactive Props with provenance. [Native spawner pairing](INTERACTIVE_PREFABS.md); Unity and Quest tests remain.
- [Quaternius Palm](https://poly.pizza/m/A6cKJYFsIb), $0, CC0: verified 3,134 triangles, one 1024×1024 texture, no authored LOD in the download. [Not for repeat planting](VEGETATION.md); no archive.
- [Big Branching Fire #3](https://bigsoundbank.com/big-branching-fire-3-s0989.html), Joseph Sardin, $0 CC0. 12,291,362-byte original mono WAV with source provenance archived in 04 — Environmental Audio; WAV SHA-256 `a4c0b318fba2547ec794b9798b7962a4d72fa40bcf94eac5e1f24cf853b68c44`. [Spatial emitter audition](ENVIRONMENTAL_AUDIO.md); no Quest test.
- [Kenney Coconut Half](https://poly.pizza/m/ufT2tXnLFc) and [Kenney Cocktail](https://poly.pizza/m/u8dPcdMXta), free CC0 GLB originals archived and checksum-verified in 06 — Interactive Props. 98/144 triangles, 2/6 source materials, no texture images. The Cocktail straw is a separate 12-triangle node. [Coconut assembly and spawner test](INTERACTIVE_PREFABS.md); neither a complete coconut umbrella drink nor Quest-tested.
- [Box of popcorn](https://poly.pizza/m/3wfnERy7Ylh), Andrew McHugh, $0 [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Verified 1,662,760-byte GLB, 19,548 triangles and 102 mesh nodes, three materials, no textures. Original and attribution provenance archived in 06 — Interactive Props. [Use the container and test a reduced topping](INTERACTIVE_PREFABS.md#cinema-popcorn-reuse-the-container-not-100-individual-kernels); no derivative or Quest result.
- [Beach ball](https://poly.pizza/m/4IwPTeOmq6c), the_ normalgamer, $0 CC BY 3.0. Checksum-verified 19,388-byte original and license context in 06 — Interactive Props; 192 triangles, four source material primitives, no textures. [Native Ball preset trial](INTERACTIVE_PREFABS.md#beach-ball-verified-lightweight-art-for-the-native-ball-preset); no buoyancy or Quest validation.
- [Crickets](https://opengameart.org/content/crickets), dklon, $0 CC BY 3.0. Verified 445,797-byte original stereo MP3, 44.1 kHz, 18.547 s; archived with credits in 04 — Environmental Audio. [Temporary night layer only](ENVIRONMENTAL_AUDIO.md); no confirmed location/species, export or headset playback.
- [Butterfly](https://poly.pizza/m/eZBvUobx7mb), Poly by Google, $0 CC BY 3.0. Archived verified 36,620-byte GLB and credit in 05 — Vegetation. 528 triangles, one material, 32×32 RGB, no supplied clips. [Decorative perch trial](VEGETATION.md#one-perched-butterfly-before-an-animated-cloud); no device validation.
- [Kenney Mushroom](https://poly.pizza/m/A2rwQyfqYG), $0 CC0. 7,536-byte verified original plus provenance archived in 05 — Vegetation; 80 triangles, two materials, no images. [Bioluminescent cluster trial](VEGETATION.md#cave-accent-80-triangle-mushrooms-with-a-selectively-lit-cap) remains untested on Quest.

- [Dartboard Set](https://opengameart.org/content/dartboard-set), RayB2, $0 [CC0](https://creativecommons.org/publicdomain/zero/1.0/). Unmodified Blender source and provenance archived in 06 — Interactive Props and checksum-verified. Board candidate 124 triangles; six dart meshes 502 triangles each; packed 1024² board image. [Native one-board trial](INTERACTIVE_PREFABS.md#playable-darts-qualify-one-native-board-before-committing-to-301); art only, no SDK or Quest result.

- [Night Chorus of Frogs and Toads in Niger Delta](https://commons.wikimedia.org/wiki/File:Night_Chorus_of_Frogs_and_Toads_in_Niger_Delta.ogg), ElemePodcast, $0 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Original stereo Ogg (398,482 bytes, 48 kHz, 26.389 s) and attribution provenance archived/verified in 04 — Environmental Audio. [Single-source night audition](ENVIRONMENTAL_AUDIO.md#night-wildlife-a-real-wetland-chorus-for-the-first-nighttime-audition); regional fit, seam and Quest playback unverified.

- [Water Bubble #2](https://bigsoundbank.com/water-bubble-2-s0183.html), Joseph Sardin, $0 CC0. Verified original mono WAV (1,617,510 bytes, 18.327 s, 44.1 kHz, 16-bit) and provenance in 04 — Environmental Audio. [Short-range hot tub audition](ENVIRONMENTAL_AUDIO.md#hot-tub-one-short-range-bubble-emitter-independent-of-the-waterfall); studio foley, no headset or seamless-loop validation.

- [Caustic textures](https://opengameart.org/content/caustic-textures), Calinou (submitter), $0 CC0. Checksum-verified 770,889-byte ZIP with 32 grayscale PNGs (256²) and provenance in 02 — Materials & Textures. [One shallow-basin patch first](WATER_AND_PARTICLES.md#pool-caustics-one-texture-only-patch-before-a-flipbook); no atlas, export or device result.

### Screaming Piha (daytime accent)

- **Source:** [Félix Blume, Gran Sabana](https://commons.wikimedia.org/wiki/File:Lipaugus_vociferans_singing_and_whistling.ogg); CC0 1.0, $0; retain provenance.
- **Archive:** Asset Library / 04 — Environmental Audio, `Felix-Blume-Screaming-Piha-Commons.ogg`, plus adjacent provenance. Drive checksum matched `25418aa2b0ec6da83c7b14216186f9cc066fe712f4cfa42c34338f7f08713564`. No binary in Git.
- **Specs and next step:** stereo Vorbis 44.1 kHz, 120.000726 s, 1,266,157 bytes; choose one short mono spatial accent. [Implementation and verification limits](ENVIRONMENTAL_AUDIO.md#daytime-accent-screaming-piha-from-gran-sabana).

- **Static cinema car:** [Kay Lousberg hatchback](https://github.com/KayKit-Game-Assets/KayKit-City-Builder-Bits-1.0/tree/63976910ca04d16f0fc531b9c614244be8128713), $0 [CC0](https://creativecommons.org/publicdomain/zero/1.0/). Preserved publisher Unity FBX, original glTF/BIN/1024² atlas and license in a contents-verified 68,166-byte ZIP under `06 — Interactive Props` plus separate provenance. Archive SHA-256 `4c0fb520bd53fea90858a8ff17b5649ac7ca9ae04cfaa5146153b4e0d430157b`; Drive checksum and authorized owner-only folder verified. Keep the private Drive links out of Git; the pinned publisher URL is the public fallback. [Static use and metrics](INTERACTIVE_PREFABS.md#one-static-drive-in-silhouette-if-needed).

### Panama night canopy — candidate only, no archive

[Symes et al. canopy soundscapes](https://doi.org/10.5061/dryad.zw3r2288b), [CC0 repository record](https://zenodo.org/api/records/7591959), $0. Start with one 115.2 MB mono WAV, not the entire dataset; [source and audition gate](ENVIRONMENTAL_AUDIO.md#panama-canopy-a-license-verified-original-route-without-an-account). Provenance and publisher file metadata verified; bytes, listening fit, Builder and Quest not verified. No Drive file or new dependency.
