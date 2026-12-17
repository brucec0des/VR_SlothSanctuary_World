# Environmental audio

The [SideQuest BS Audio Source docs](https://altvr.app/docs/components/audio) distinguish a 2D bed from a positional source. For an isolated test, set spatial blend to 1 on a waterfall loop at the emitter and verify level and falloff across the approach and far boundary. Keep a distinct ambience bed rather than duplicating the same stereo loop at every emitter. Compare with and without the layer on Quest; confirm loops join cleanly and import settings, active voice count and memory are measured before scaling. No extra audio plugin needed for the native path. Supported in current public docs; locked SDK/export and Quest behavior not yet tested.

- [Nox_Sound 637082](https://freesound.org/people/Nox_Sound/sounds/637082/): ~30 s stereo WAV, 24-bit, listed 8.2 MB; page description and technical sample-rate metadata disagree. Determine actual sample rate from the original header. Creator page marks CC0. Primary loop candidate; retain stereo original and qualify any spatialized derivative separately.
- [Nox_Sound 511078](https://freesound.org/people/Nox_Sound/sounds/511078/): ~29.25 s, listed 8.0 MB, creator page marks CC0. Alternate candidate; original header and seam not inspected.
- [bruce965 404010](https://freesound.org/people/bruce965/sounds/404010/): 10 s, listed 1.3 MB, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); if acquired/distributed, retain source, artist, license and indicate modifications. Prefer the CC0 options first.

All three are no-cost candidates; source/license verified on creator pages, original bytes not yet acquired. Next: retrieve the authorized original download (not the hosted preview) and verify file metadata, then keep originals and provenance together in Environmental Audio. Texture/geometry metrics do not apply.

## Original mono waterfall WAVs available for import

| Recording | Author / license | Verified WAV header | Original size |
| --- | --- | --- | --- |
| [Small Cascade](https://bigsoundbank.com/small-cascade-s0507.html) ([WAV](https://bigsoundbank.com/UPLOAD/bwf-en/0507.wav)) | Joseph Sardin; CC0, $0 | 28.491 s, mono PCM, 48 kHz, 16-bit | 2,736,234 bytes |
| [Small waterfall #2](https://bigsoundbank.com/small-waterfall-2-s0219.html) ([WAV](https://bigsoundbank.com/UPLOAD/bwf-en/0219.wav)) | gamin; CC0, $0 | 45.012 s, mono PCM, 44.1 kHz, 16-bit | 3,971,130 bytes |

Sources explicitly permit redistribution and adaptation without required attribution. Unmodified WAVs archived in Asset Library / 04 — Environmental Audio; the Drive hashes match the downloaded originals. For the scratch world, place one native spatial emitter at the impact point. Audition the candidates at the pool edge and lounge, set a falloff that leaves conversation intelligible, and verify seamless looping with a separately trimmed derivative. Compare Decompress on Load versus compressed playback on Android to balance memory and decode cost; the original-file sizes are not Unity runtime memory. Geometry/texture requirements: none. Pinned SDK import, Quest spatial playback and listening fit are not tested. Earlier Freesound candidates remain source/license verified only.

**Pinned SDK scope:** the installed 4.0.46 component has spatial blend and looping fields. Its inventory-object policy lists Unity AudioSource at Balanced and BS Audio Source at Full Trust; the avatar policy does too. That does not establish the permissions of a scene-native Audio Source inside a world. Start with a scene-native emitter, then verify it as an ordinary visitor. Do not package the loop as an inventory item or elevate permissions just to make it play.

## Day/night bed candidates

- Day: [Selva Amazonas Insectos y Aves 12m](https://freesound.org/people/missteik/sounds/259510/), missteik; source licenses CC0 ($0). Listed MP3: 4:48.036, stereo, 48 kHz, 128 kbps, 4.4 MB. Midday birds, insects and wind per the recordist. Start with a quiet, non-positional bed.
- Night: [Tropical Ambience Night Ecuador](https://freesound.org/people/pmoss2/sounds/516157/), pmoss2; source licenses CC0 ($0). Listed WAV: 76.9 s, mono, 48 kHz, 24-bit, 10.6 MB. Recordist describes a farm near jungle and a river, not pristine forest. Check the existing waterfall mix for masking before using it.

The original bytes, loop points, fit, and runtime memory are unverified; no archive or import. CC0 permits redistribution and adaptation; attribution optional. Neither has geometry or textures or needs a third-party Unity package. Prefer one audible bed at a time plus the separate spatial waterfall. Compare short crossfades and a single-bed switch on the target client, including a visitor joining mid-cycle.
